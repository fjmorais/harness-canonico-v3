"""Adapter Claude PreToolUse do gate de tools. Não é o evento do Cursor."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from config.contract_path import resolve_contract
from config.context_builder.active_phase import ActivePhaseError
from config.context_builder.contract import ContextBuilderContract
from config.context_builder.tool_gate import decide

DEFAULT_CONTRACT = resolve_contract("context-builder.yaml")


def claude_response(permission: str, reason: str) -> dict[str, Any]:
    """Formato PreToolUse do Claude. O nome do evento não é o do Cursor."""
    output: dict[str, Any] = {
        "hookEventName": "PreToolUse",
        "permissionDecision": permission,
    }
    if reason:
        output["permissionDecisionReason"] = reason
    return {"hookSpecificOutput": output}


def handle_payload(
    payload: dict[str, Any],
    *,
    root: Path,
    contract: ContextBuilderContract,
) -> tuple[int, dict[str, Any]]:
    """Exit 0 permite. Exit 2 nega. Não lê o corpo de tool_input."""
    tool_name = payload.get("tool_name")
    if not isinstance(tool_name, str):
        tool_name = ""
    raw_id = payload.get("conversation_id")
    conversation_id = raw_id if isinstance(raw_id, str) else ""
    decision = decide(
        tool_name=tool_name,
        root=root,
        contract=contract,
        conversation_id=conversation_id,
    )
    if decision.permission == "deny":
        return 2, claude_response("deny", decision.agent_message)
    return 0, claude_response("allow", "")


def main(argv: list[str] | None = None) -> int:
    """stdin JSON → stdout do Claude. Falha de leitura sai 2."""
    del argv
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        print(json.dumps(claude_response("deny", "json inválido"), ensure_ascii=False))
        return 2
    if not isinstance(payload, dict):
        print(json.dumps(claude_response("deny", "json inválido"), ensure_ascii=False))
        return 2
    try:
        contract = ContextBuilderContract.load(DEFAULT_CONTRACT)
        code, body = handle_payload(
            payload, root=Path(".").resolve(), contract=contract
        )
    except (ActivePhaseError, OSError, ValueError):
        print(
            json.dumps(claude_response("deny", "gate indisponível"), ensure_ascii=False)
        )
        return 2
    print(json.dumps(body, ensure_ascii=False))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
