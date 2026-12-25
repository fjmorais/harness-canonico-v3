"""Fase SDD ativa do gate de tools. O arquivo fica fora do git."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from config.context_builder.contract import string_list
from config.context_builder.render import RenderRejected, require_slug
from config.context_builder.yaml_io import MinimalYamlError, load_mapping

ACTIVE_RELATIVE = Path(".harness") / "context" / "active-phase"
SESSIONS_RELATIVE = Path(".harness") / "context" / "sessions"
LOCAL_SESSION = "local"
PHASE_IDS = frozenset(range(5))
_SESSION_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$")


class ActivePhaseError(ValueError):
    """Arquivo de fase ativa ilegível. O hook trata como fail closed."""


@dataclass(frozen=True, slots=True)
class ActivePhase:
    """Fase e slug gravados pelo render ou pelo write."""

    phase: int
    slug: str
    tools: tuple[str, ...] | None = None


def active_phase_path(root: Path) -> Path:
    """Path da sessão local sob a raiz do repositório."""
    return root / ACTIVE_RELATIVE


def session_phase_path(root: Path, session_id: str) -> Path:
    """Sessão local fica no arquivo antigo. As demais ficam isoladas."""
    if session_id == LOCAL_SESSION:
        return active_phase_path(root)
    _require_session_id(session_id)
    return root / SESSIONS_RELATIVE / f"{session_id}.yaml"


def write_active_phase(
    *,
    root: Path,
    phase: int,
    slug: str,
    session_id: str = LOCAL_SESSION,
    tools: tuple[str, ...] | None = None,
    claimed_by: str | None = None,
) -> Path:
    """Grava phase e slug. Fase fora de 0–4 ou slug inválido não grava."""
    if isinstance(phase, bool) or phase not in PHASE_IDS:
        raise ActivePhaseError("fase ativa inválida")
    try:
        require_slug(slug)
    except RenderRejected as exc:
        raise ActivePhaseError("fase ativa inválida") from exc
    path = session_phase_path(root, session_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        _format(phase=phase, slug=slug, tools=tools, claimed_by=claimed_by),
        encoding="utf-8",
    )
    return path


def clear_active_phase(*, root: Path, session_id: str = LOCAL_SESSION) -> bool:
    """Remove a fase da sessão. A sessão local também remove a cópia que ela reivindicou."""
    claimed = _read_claim(root) if session_id == LOCAL_SESSION else ""
    removed = _unlink(session_phase_path(root, session_id))
    if claimed:
        removed = _unlink(session_phase_path(root, claimed)) or removed
    return removed


def read_active_phase(
    root: Path, session_id: str = LOCAL_SESSION
) -> ActivePhase | None:
    """Lê a fase da sessão. Arquivo ausente devolve None (sem gate)."""
    path = session_phase_path(root, session_id)
    return _read_path(path)


def resolve_for_hook(root: Path, conversation_id: str) -> ActivePhase | None:
    """Usa a sessão do chat. Não lê a fase de outro chat."""
    if not conversation_id or not _SESSION_ID.fullmatch(conversation_id):
        return read_active_phase(root)
    own = read_active_phase(root, conversation_id)
    if own is not None:
        return own
    local = read_active_phase(root)
    if local is None:
        return None
    owner = _read_claim(root)
    if owner and owner != conversation_id:
        return None
    write_active_phase(
        root=root,
        phase=local.phase,
        slug=local.slug,
        session_id=conversation_id,
        tools=local.tools,
    )
    write_active_phase(
        root=root,
        phase=local.phase,
        slug=local.slug,
        tools=local.tools,
        claimed_by=conversation_id,
    )
    return read_active_phase(root, conversation_id)


def _parse(data: object) -> ActivePhase:
    if not isinstance(data, dict):
        raise ActivePhaseError("fase ativa inválida")
    phase = _phase(data.get("phase"))
    slug = data.get("slug")
    if not isinstance(slug, str):
        raise ActivePhaseError("fase ativa inválida")
    try:
        require_slug(slug)
    except RenderRejected as exc:
        raise ActivePhaseError("fase ativa inválida") from exc
    return ActivePhase(phase=phase, slug=slug, tools=_tools(data))


def _phase(value: object) -> int:
    if isinstance(value, bool):
        raise ActivePhaseError("fase ativa inválida")
    if isinstance(value, int) and value in PHASE_IDS:
        return value
    if isinstance(value, str) and value.strip().isdigit():
        phase = int(value.strip())
        if phase in PHASE_IDS:
            return phase
    raise ActivePhaseError("fase ativa inválida")


def _format(
    *,
    phase: int,
    slug: str,
    tools: tuple[str, ...] | None,
    claimed_by: str | None,
) -> str:
    lines = [f"phase: {phase}", f"slug: {slug}"]
    if tools is not None:
        if tools:
            lines.append("tools:")
            lines.extend(f"  - {name}" for name in tools)
        else:
            lines.append("tools: []")
    if claimed_by:
        lines.append(f"claimed_by: {claimed_by}")
    return "\n".join(lines) + "\n"


def _tools(data: dict[str, object]) -> tuple[str, ...] | None:
    if "tools" not in data:
        return None
    try:
        return string_list(data["tools"], "tools", allow_empty=True)
    except ValueError as exc:
        raise ActivePhaseError("fase ativa inválida") from exc


def _read_path(path: Path) -> ActivePhase | None:
    if not path.exists():
        return None
    if not path.is_file():
        raise ActivePhaseError("fase ativa inválida")
    try:
        data = load_mapping(path)
    except (OSError, MinimalYamlError) as exc:
        raise ActivePhaseError("fase ativa inválida") from exc
    return _parse(data)


def _read_claim(root: Path) -> str:
    path = active_phase_path(root)
    if not path.is_file():
        return ""
    try:
        data = load_mapping(path)
    except (OSError, MinimalYamlError):
        return ""
    if not isinstance(data, dict):
        return ""
    claimed = data.get("claimed_by")
    if isinstance(claimed, str) and _SESSION_ID.fullmatch(claimed):
        return claimed
    return ""


def _unlink(path: Path) -> bool:
    if not path.exists():
        return False
    if not path.is_file():
        raise ActivePhaseError("fase ativa inválida")
    path.unlink()
    return True


def _require_session_id(session_id: str) -> None:
    if not _SESSION_ID.fullmatch(session_id):
        raise ActivePhaseError("sessão inválida")
