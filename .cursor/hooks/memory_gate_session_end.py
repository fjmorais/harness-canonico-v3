#!/usr/bin/env python3
"""sessionEnd do Cursor: audita a ausência do carimbo. Não chama extract."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

_REASONS = frozenset(
    {"completed", "aborted", "error", "window_close", "user_close", "user_cancelled"}
)


def _root() -> Path:
    override = os.environ.get("HARNESS_HOOK_ROOT")
    if override:
        return Path(override)
    return Path(__file__).resolve().parents[2]


def _slug(root: Path) -> str | None:
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from config.context_builder.active_phase import ActivePhaseError, read_active_phase

    try:
        active = read_active_phase(root)
    except (ActivePhaseError, OSError):
        return None
    if active is None:
        return None
    return active.slug


def _conversation_id(payload: dict[str, object]) -> str:
    for key in ("conversation_id", "session_id"):
        value = payload.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def _reason(payload: dict[str, object]) -> str:
    value = payload.get("reason")
    if isinstance(value, str) and value.strip() in _REASONS:
        return value.strip()
    return ""


def main() -> int:
    """Fire-and-forget. Qualquer falha sai 0 e não chama extract."""
    try:
        root = _root()
        if str(root) not in sys.path:
            sys.path.insert(0, str(root))
        from config.memory_gate.session_hook import on_session_end

        raw = sys.stdin.read()
        try:
            payload = json.loads(raw) if raw.strip() else {}
        except json.JSONDecodeError:
            return 0
        if not isinstance(payload, dict):
            return 0
        on_session_end(
            root=root,
            conversation_id=_conversation_id(payload),
            slug=_slug(root),
            reason=_reason(payload),
        )
    except Exception:  # noqa: BLE001 — sessionEnd é fail-open e não bloqueia o encerramento
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
