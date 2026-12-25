"""Render do manifesto de paths. Não cola o corpo de KB nem de skill."""

from __future__ import annotations

import re
from pathlib import Path

from config.context_builder.contract import ContextBuilderContract, PhaseCatalog
from config.context_builder.selection import select_for_task

_SLUG = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")


class RenderRejected(ValueError):
    """Render recusado antes de gravar o manifesto."""


def render_manifest(
    *,
    root: Path,
    contract: ContextBuilderContract,
    slug: str,
    phase: int,
    task: Path | None = None,
) -> Path:
    """Grava o manifesto da fase no lado Claude e devolve o path."""
    catalog = rendered_catalog(
        root=root,
        contract=contract,
        slug=slug,
        phase=phase,
        task=task,
    )
    text = format_manifest(phase=phase, slug=slug, catalog=catalog)
    return write_project_file(root, slug, "context-manifest.yaml", text)


def rendered_catalog(
    *,
    root: Path,
    contract: ContextBuilderContract,
    slug: str,
    phase: int,
    task: Path | None = None,
) -> PhaseCatalog:
    """Catálogo da fase, estreito pela tarefa quando ela lista ferramentas."""
    require_slug(slug)
    catalog = contract.phase(phase)
    if task is not None:
        task_path = task if task.is_absolute() else root / task
        if not task_path.is_file():
            raise RenderRejected(f"path ausente: {task_path}")
        try:
            catalog = select_for_task(catalog, task_path.read_text(encoding="utf-8"))
        except ValueError as exc:
            raise RenderRejected(str(exc)) from exc
    _ensure_listed_files(root, catalog)
    return catalog


def format_manifest(*, phase: int, slug: str, catalog: PhaseCatalog) -> str:
    """Serializa só listas de paths, tools e fontes. Nunca o corpo dos arquivos."""
    parts = [
        f"phase: {phase}",
        f"slug: {slug}",
        _format_list("kb", catalog.kb),
        _format_list("skills", catalog.skills),
        _format_list("tools", catalog.tools),
        _format_list("sources", catalog.sources),
    ]
    return "\n".join(parts) + "\n"


def claude_project_file(root: Path, slug: str, filename: str) -> Path:
    """Path do artefato sob ``.claude/projetos/{slug}/``."""
    return root / ".claude" / "projetos" / slug / filename


def write_project_file(root: Path, slug: str, filename: str, text: str) -> Path:
    """Grava o lado Claude e, se `.cursor/projetos/` existir, a mesma cópia."""
    primary = claude_project_file(root, slug, filename)
    destinations = [primary]
    cursor_root = root / ".cursor" / "projetos"
    if cursor_root.is_dir():
        destinations.append(cursor_root / slug / filename)
    for destination in destinations:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text, encoding="utf-8")
    return primary


def _format_list(name: str, items: tuple[str, ...]) -> str:
    if not items:
        return f"{name}: []"
    lines = [f"{name}:"]
    lines.extend(f"  - {item}" for item in items)
    return "\n".join(lines)


def _ensure_listed_files(root: Path, catalog: PhaseCatalog) -> None:
    """KB e skill precisam existir. Tools e sources não são arquivo."""
    for rel in (*catalog.kb, *catalog.skills):
        candidate = Path(rel)
        if not candidate.is_absolute():
            candidate = root / rel
        if not candidate.is_file():
            raise RenderRejected(f"path ausente: {rel}")


def require_slug(slug: str) -> None:
    if not _SLUG.fullmatch(slug):
        raise RenderRejected(f"slug inválido: {slug}")
