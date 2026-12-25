"""Texto do stop e linha de auditoria do sessionEnd. Não chama extract."""

from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

HOOK_STATE = Path(".harness") / "memory" / "hook-state"
PENDING_NAME = "pending.jsonl"
STAMP_DIR = "asked"
_SLUG = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
_SESSION_REASONS = frozenset(
    {"completed", "aborted", "error", "window_close", "user_close", "user_cancelled"}
)


def followup_message(slug: str | None) -> str:
    """Pede o extract com os três argumentos. Não preenche a lição."""
    shown = slug if slug and _SLUG.fullmatch(slug) else "<slug>"
    return (
        "Rode o extract do memory-gate com os três argumentos. "
        "O hook não inventa o texto: "
        f"python -m config.memory_gate extract --slug {shown} "
        '--funcionou "<o que funcionou>" '
        '--falhou "<o que falhou>" '
        '--nao-repetir "<o que não repetir>"'
    )


def on_stop(*, root: Path, conversation_id: str, slug: str | None) -> str | None:
    """Devolve o followup na primeira vez deste conversation_id. Sem id, não pede."""
    if not conversation_id.strip():
        return None
    path = _stamp_path(root, conversation_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(
        {"conversation_id": conversation_id, "slug": slug or ""},
        ensure_ascii=False,
    )
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        return None
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(payload + "\n")
    return followup_message(slug)


def on_session_end(
    *,
    root: Path,
    conversation_id: str,
    slug: str | None,
    reason: str,
) -> bool:
    """Grava auditoria sem lição quando o carimbo não existe. Não chama extract."""
    if conversation_id.strip() and _stamp_path(root, conversation_id).is_file():
        return False
    line = {
        "slug": slug if slug and _SLUG.fullmatch(slug) else "",
        "conversation_id": conversation_id,
        "reason": audit_reason(reason),
    }
    path = root / HOOK_STATE / PENDING_NAME
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(line, ensure_ascii=False) + "\n")
    return True


def audit_reason(reason: str) -> str:
    """Usa o motivo curto da sessão. Texto livre vira o motivo da auditoria."""
    token = reason.strip()
    if token in _SESSION_REASONS:
        return token
    return "extract_stamp_absent"


def _stamp_path(root: Path, conversation_id: str) -> Path:
    digest = hashlib.sha256(conversation_id.encode("utf-8")).hexdigest()
    return root / HOOK_STATE / STAMP_DIR / digest
