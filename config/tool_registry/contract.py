"""Contrato imutável das nove entradas do catálogo v1."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from config.tool_registry.schema import ArgumentSchema, SchemaRejected, parse_schema
from config.tool_registry.yaml_io import MinimalYamlError, load_mapping_text

CLOSED_EFFECTS: dict[str, str] = {
    "Read": "read",
    "AskUserQuestion": "read",
    "context7": "read",
    "postgres": "read",
    "Write": "write",
    "Edit": "write",
    "Bash": "write",
    "TodoWrite": "write",
    "Task": "write",
}


class ContractInvalid(Exception):
    """Conteúdo do contrato fora do catálogo fechado."""

    def __init__(self, field: str) -> None:
        self.field = field
        super().__init__(field)


@dataclass(frozen=True, slots=True)
class ToolEntry:
    """Uma tool: nome, efeito e schema de argumentos."""

    name: str
    effect: str
    schema: ArgumentSchema


@dataclass(frozen=True, slots=True)
class ToolRegistryContract:
    """Fonte normativa carregada de ``tool-registry.yaml``."""

    version: int
    tools: Mapping[str, ToolEntry]

    @classmethod
    def load(cls, path: Path | str) -> ToolRegistryContract:
        """Carrega o arquivo. Arquivo ilegível sobe a exceção da leitura."""
        text = Path(path).read_text(encoding="utf-8")
        return cls.from_text(text)

    @classmethod
    def from_text(cls, text: str) -> ToolRegistryContract:
        """Interpreta o YAML já lido. Conteúdo inválido levanta ``ContractInvalid``."""
        try:
            data = load_mapping_text(text)
        except MinimalYamlError as exc:
            raise ContractInvalid("contract") from exc
        return cls.from_mapping(data)

    @classmethod
    def from_mapping(cls, data: Mapping[str, object]) -> ToolRegistryContract:
        """Valida o mapping no boundary e cria o contrato imutável."""
        version = data.get("version")
        if not isinstance(version, int) or isinstance(version, bool) or version < 1:
            raise ContractInvalid("version")
        return cls(version=version, tools=_build_tools(data.get("tools")))


def _build_tools(raw: object) -> dict[str, ToolEntry]:
    if not isinstance(raw, dict) or not raw:
        raise ContractInvalid("tools")
    found: dict[str, ToolEntry] = {}
    for name, item in raw.items():
        if not isinstance(name, str) or not name.strip():
            raise ContractInvalid("tools")
        entry = _build_entry(name, item)
        expected = CLOSED_EFFECTS.get(entry.name)
        if expected is None or entry.effect != expected:
            raise ContractInvalid(entry.name)
        found[entry.name] = entry
    if set(found) != set(CLOSED_EFFECTS):
        raise ContractInvalid("tools")
    return found


def _build_entry(name: str, raw: object) -> ToolEntry:
    if not isinstance(raw, dict):
        raise ContractInvalid(name)
    effect = raw.get("effect")
    if not isinstance(effect, str) or effect not in {"read", "write"}:
        raise ContractInvalid("effect")
    try:
        schema = parse_schema(raw.get("schema"))
    except SchemaRejected as exc:
        raise ContractInvalid(exc.field) from exc
    return ToolEntry(name=name, effect=effect, schema=schema)
