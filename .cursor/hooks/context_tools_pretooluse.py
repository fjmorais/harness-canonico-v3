#!/usr/bin/env python3
"""preToolUse do Cursor: allow ou deny pela fase ativa. Não loga tool_input."""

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


def _emit(payload: dict[str, str], code: int) -> int:
    print(json.dumps(payload, ensure_ascii=False))
    return code


def main() -> int:
    """Lê stdin, decide e imprime só permission e mensagens curtas."""
    root = _root()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from config.contract_path import resolve_contract
    from config.context_builder.active_phase import ActivePhaseError
    from config.context_builder.contract import ContextBuilderContract
    from config.context_builder.tool_gate import decide, permission_payload

    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        return _emit(
            {
                "permission": "deny",
                "user_message": "json inválido",
                "agent_message": "json inválido",
            },
            1,
        )
    if not isinstance(payload, dict):
        return _emit(
            {
                "permission": "deny",
                "user_message": "json inválido",
                "agent_message": "json inválido",
            },
            1,
        )
    tool_name = payload.get("tool_name")
    if not isinstance(tool_name, str):
        tool_name = ""
    try:
        contract_path = resolve_contract("context-builder.yaml", root)
        contract = ContextBuilderContract.load(contract_path)
        raw_id = payload.get("conversation_id")
        conversation_id = raw_id if isinstance(raw_id, str) else ""
        decision = decide(
            tool_name=tool_name,
            root=root,
            contract=contract,
            conversation_id=conversation_id,
        )
    except (ActivePhaseError, OSError, ValueError):
        return _emit(
            {
                "permission": "deny",
                "user_message": "gate indisponível",
                "agent_message": "gate indisponível",
            },
            1,
        )
    return _emit(permission_payload(decision), 0)


if __name__ == "__main__":
    raise SystemExit(main())