"""Decisão allow/deny do gate de tools. Não conhece o Cursor."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from config.context_builder.active_phase import read_active_phase, resolve_for_hook
from config.context_builder.contract import ContextBuilderContract

# Mapa mínimo Cursor → nome do contrato. O restante casa pelo mesmo nome.
CURSOR_TO_CONTRACT: dict[str, str] = {
    "Shell": "Bash",
    "Read": "Read",
    "Write": "Write",
}

Permission = Literal["allow", "deny"]


@dataclass(frozen=True, slots=True)
class GateDecision:
    """Resultado curto. A mensagem cita no máximo o nome da tool e a fase."""

    permission: Permission
    user_message: str
    agent_message: str


def contract_tool_name(tool_name: str) -> str:
    """Aplica o mapa. Nome ausente do mapa permanece igual."""
    return CURSOR_TO_CONTRACT.get(tool_name, tool_name)


def decide(
    *,
    tool_name: str,
    root: Path,
    contract: ContextBuilderContract,
    conversation_id: str = "",
) -> GateDecision:
    """Sem fase ativa, permite. Com fase, nega o que não está na lista efetiva."""
    if conversation_id:
        active = resolve_for_hook(root, conversation_id)
    else:
        active = read_active_phase(root)
    if active is None:
        return GateDecision(permission="allow", user_message="", agent_message="")
    if active.tools is not None:
        allowed = active.tools
    else:
        allowed = contract.phase(active.phase).tools
    name = contract_tool_name(tool_name.strip()) if tool_name.strip() else ""
    if name and name in allowed:
        return GateDecision(permission="allow", user_message="", agent_message="")
    shown = name or "tool"
    message = f"fase {active.phase} não lista {shown}"
    return GateDecision(
        permission="deny",
        user_message=message,
        agent_message=message,
    )


def permission_payload(decision: GateDecision) -> dict[str, str]:
    """JSON do hook: permission e, na negação, mensagens curtas."""
    payload: dict[str, str] = {"permission": decision.permission}
    if decision.user_message:
        payload["user_message"] = decision.user_message
        payload["agent_message"] = decision.agent_message
    return payload


__all__ = [
    "CURSOR_TO_CONTRACT",
    "GateDecision",
    "contract_tool_name",
    "decide",
    "permission_payload",
]
