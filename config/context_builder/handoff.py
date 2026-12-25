"""Persistência do handoff do slug. O agent redige; a CLI só grava."""

from __future__ import annotations

import re
from pathlib import Path

from config.context_builder.render import (
    RenderRejected,
    claude_project_file,
    require_slug,
    write_project_file,
)

SECTIONS: tuple[tuple[str, str], ...] = (
    ("decisoes", "Decisões tomadas"),
    ("pendencias", "Pendências"),
    ("arquivos", "Arquivos alterados"),
    ("proximo", "Próximo passo"),
)


class WriteRejected(ValueError):
    """Write recusado antes de gravar o handoff."""


def write_handoff(
    *,
    root: Path,
    slug: str,
    phase: int,
    decisoes: str,
    pendencias: str,
    arquivos: str,
    proximo: str,
) -> Path:
    """Grava as quatro seções e acrescenta o mesmo bloco ao histórico."""
    require_slug(slug)
    fields = {
        "decisoes": decisoes,
        "pendencias": pendencias,
        "arquivos": arquivos,
        "proximo": proximo,
    }
    cleaned = _require_sections(fields)
    text = format_handoff(slug=slug, phase=phase, sections=cleaned)
    destination = write_project_file(root, slug, "HANDOFF.md", text)
    _append_history(root, slug, text)
    return destination


def require_previous_handoff(*, root: Path, slug: str, phase: int) -> None:
    """Fase 0 entra sem handoff. As demais exigem o handoff da fase anterior."""
    if phase == 0:
        return
    require_slug(slug)
    path = claude_project_file(root, slug, "HANDOFF.md")
    if not path.is_file():
        raise RenderRejected("handoff ausente")
    text = path.read_text(encoding="utf-8")
    found = _phase_in_text(text)
    expected = phase - 1
    if found != expected:
        raise RenderRejected(
            f"handoff desatualizado: fase {found}, esperada {expected}"
        )
    for _key, title in SECTIONS:
        if f"## {title}" not in text:
            raise RenderRejected("handoff inválido")


_PHASE_LINE = re.compile(r"^Fase:\s*(\d+)\s*$", re.MULTILINE)
_HISTORY = "HANDOFF-HISTORICO.md"


def _phase_in_text(text: str) -> int:
    match = _PHASE_LINE.search(text)
    if match is None:
        raise RenderRejected("handoff inválido")
    return int(match.group(1))


def _append_history(root: Path, slug: str, text: str) -> None:
    destinations = [claude_project_file(root, slug, _HISTORY)]
    cursor_root = root / ".cursor" / "projetos"
    if cursor_root.is_dir():
        destinations.append(cursor_root / slug / _HISTORY)
    for destination in destinations:
        destination.parent.mkdir(parents=True, exist_ok=True)
        existing = (
            destination.read_text(encoding="utf-8") if destination.is_file() else ""
        )
        body = text if not existing else existing.rstrip() + "\n\n---\n\n" + text
        destination.write_text(body, encoding="utf-8")


def format_handoff(
    *,
    slug: str,
    phase: int,
    sections: dict[str, str],
) -> str:
    """Monta o markdown das quatro seções, substituindo o arquivo inteiro."""
    blocks = [f"# Handoff — {slug}", "", f"Fase: {phase}", ""]
    for key, title in SECTIONS:
        blocks.append(f"## {title}")
        blocks.append("")
        blocks.append(sections[key])
        blocks.append("")
    return "\n".join(blocks).rstrip() + "\n"


def _require_sections(fields: dict[str, str]) -> dict[str, str]:
    cleaned: dict[str, str] = {}
    for key, title in SECTIONS:
        value = fields[key]
        if not value.strip():
            raise WriteRejected(f"seção vazia: {title}")
        cleaned[key] = value.strip()
    return cleaned
