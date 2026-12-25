#!/usr/bin/env python3
"""stop do Cursor: pede o extract uma vez por conversation_id. Não chama a CLI."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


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


def main() -> int:
    """Fail-open. Sem conversation_id não pede de novo nem inventa lição."""
    root = _root()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from config.memory_gate.session_hook import on_stop

    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        print("{}")
        return 0
    if not isinstance(payload, dict):
        print("{}")
        return 0
    conversation_id = payload.get("conversation_id")
    if not isinstance(conversation_id, str):
        conversation_id = ""
    try:
        message = on_stop(
            root=root,
            conversation_id=conversation_id,
            slug=_slug(root),
        )
    except OSError:
        print("{}")
        return 0
    if not message:
        print("{}")
        return 0
    print(json.dumps({"followup_message": message}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
