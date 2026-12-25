"""Leitura do contrato e do manifesto. OSError só quando o caminho existe."""

from __future__ import annotations

from pathlib import Path

from config.tool_registry.contract import ContractInvalid, ToolRegistryContract
from config.tool_registry.refusal import Refusal
from config.tool_registry.yaml_io import MinimalYamlError, load_mapping_text


def read_contract(path: Path) -> ToolRegistryContract | Refusal:
    """Lê o contrato default. Ausente ou inválido é fatal; I/O do arquivo é retomável."""
    loaded = _read_text(path, "contract")
    if isinstance(loaded, Refusal):
        return loaded
    try:
        return ToolRegistryContract.from_text(loaded)
    except ContractInvalid as exc:
        return Refusal("schema_violation", exc.field)


def read_mounted_tools(path: Path) -> tuple[str, ...] | Refusal:
    """Lê a chave ``tools`` já resolvida. Não recalcula fase."""
    loaded = _read_text(path, "manifest")
    if isinstance(loaded, Refusal):
        return loaded
    try:
        data = load_mapping_text(loaded)
    except MinimalYamlError:
        return Refusal("schema_violation", "manifest")
    if "tools" not in data:
        return Refusal("schema_violation", "tools")
    return _tool_names(data["tools"])


def _read_text(path: Path, field: str) -> str | Refusal:
    if not path.exists():
        return Refusal("schema_violation", field)
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return Refusal("schema_violation", field)
    except OSError:
        return Refusal("retryable", field)


def _tool_names(raw: object) -> tuple[str, ...] | Refusal:
    items = _coerce_list(raw)
    if items is None:
        return Refusal("schema_violation", "tools")
    names: list[str] = []
    for item in items:
        if not isinstance(item, str) or not item.strip():
            return Refusal("schema_violation", "tools")
        names.append(item.strip())
    return tuple(names)


def _coerce_list(raw: object) -> list[object] | None:
    if raw == "[]":
        return []
    if isinstance(raw, list):
        return list(raw)
    return None
