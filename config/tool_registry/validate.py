"""Decisão pura: catálogo, mount, texto de args e flag. Sem arquivo e sem rede."""

from __future__ import annotations

import json

from config.tool_registry.contract import ToolRegistryContract
from config.tool_registry.refusal import ARGS_BYTE_CAP, Refusal
from config.tool_registry.schema import first_schema_issue


def decide(
    contract: ToolRegistryContract,
    mounted: tuple[str, ...],
    tool_name: str,
    args_text: str,
    *,
    escalated: bool,
) -> Refusal | None:
    """Primeiro defeito vence. None significa chamada válida."""
    if len(args_text.encode("utf-8")) > ARGS_BYTE_CAP:
        return Refusal("schema_violation", "args", size_limited=True)
    try:
        parsed = json.loads(args_text)
    except json.JSONDecodeError:
        return Refusal("schema_violation", "args")
    entry = contract.tools.get(tool_name)
    if entry is None:
        return Refusal("schema_violation", "tool")
    if tool_name not in mounted:
        return Refusal("schema_violation", "tools")
    field = first_schema_issue(entry.schema, parsed)
    if field is not None:
        return Refusal("schema_violation", field)
    if entry.effect == "write" and not escalated:
        return Refusal("permission", "escalated")
    return None
