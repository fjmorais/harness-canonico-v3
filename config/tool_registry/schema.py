"""Subconjunto de schema: required, type e additionalProperties false."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

SCHEMA_TYPES = frozenset({"string", "number", "boolean", "object", "array"})
_ALLOWED_KEYS = frozenset({"type", "required", "additionalProperties"})
_FORBIDDEN_KEYS = frozenset(
    {
        "$anchor",
        "$comment",
        "$defs",
        "$dynamicAnchor",
        "$dynamicRef",
        "$id",
        "$ref",
        "$schema",
        "$vocabulary",
        "additionalItems",
        "allOf",
        "anyOf",
        "const",
        "contains",
        "contentEncoding",
        "contentMediaType",
        "contentSchema",
        "definitions",
        "dependentRequired",
        "dependentSchemas",
        "else",
        "enum",
        "exclusiveMaximum",
        "exclusiveMinimum",
        "format",
        "if",
        "items",
        "maxContains",
        "maxItems",
        "maxLength",
        "maxProperties",
        "maximum",
        "minContains",
        "minItems",
        "minLength",
        "minProperties",
        "minimum",
        "multipleOf",
        "not",
        "oneOf",
        "pattern",
        "patternProperties",
        "prefixItems",
        "properties",
        "propertyNames",
        "then",
        "unevaluatedItems",
        "unevaluatedProperties",
        "uniqueItems",
    }
)
_SENSITIVE_FIELDS = frozenset(
    {
        "connection_string",
        "connectionstring",
        "dsn",
        "host",
        "password",
        "passwd",
        "pwd",
        "secret",
        "token",
        "uri",
    }
)


class SchemaRejected(Exception):
    """Contrato com keyword ou campo fora do subconjunto."""

    def __init__(self, field: str) -> None:
        self.field = field
        super().__init__(field)


@dataclass(frozen=True, slots=True)
class ArgumentSchema:
    """Objeto de argumentos ou um escalar aninhado."""

    type_name: str
    required: tuple[str, ...]
    fields: Mapping[str, ArgumentSchema]


def parse_schema(raw: object) -> ArgumentSchema:
    """Valida um nó de schema. Keyword fora do subconjunto recusa o contrato."""
    return _parse_node(_as_mapping(raw))


def first_schema_issue(schema: ArgumentSchema, value: object) -> str | None:
    """Campo que quebra o schema. None quando o valor cabe."""
    return _issue(schema, value, at_root=True)


def _parse_node(raw: Mapping[str, object]) -> ArgumentSchema:
    for key in raw:
        if key in _FORBIDDEN_KEYS:
            raise SchemaRejected(key)
    type_name = raw.get("type")
    if not isinstance(type_name, str) or type_name not in SCHEMA_TYPES:
        raise SchemaRejected("type")
    if type_name != "object":
        if set(raw) != {"type"}:
            raise SchemaRejected("type")
        return ArgumentSchema(type_name=type_name, required=(), fields={})
    if raw.get("additionalProperties") is not False:
        raise SchemaRejected("additionalProperties")
    required = _required_names(raw.get("required"))
    fields: dict[str, ArgumentSchema] = {}
    for key, child in raw.items():
        if key in _ALLOWED_KEYS:
            continue
        if key.lower() in _SENSITIVE_FIELDS:
            raise SchemaRejected(key)
        fields[key] = _parse_node(_as_mapping(child))
    missing = [name for name in required if name not in fields]
    if missing:
        raise SchemaRejected(missing[0])
    if not required:
        raise SchemaRejected("required")
    return ArgumentSchema(type_name="object", required=required, fields=fields)


def _required_names(raw: object) -> tuple[str, ...]:
    if not isinstance(raw, list) or not raw:
        raise SchemaRejected("required")
    names: list[str] = []
    for item in raw:
        if not isinstance(item, str) or not item.strip():
            raise SchemaRejected("required")
        names.append(item)
    return tuple(names)


def _as_mapping(raw: object) -> Mapping[str, object]:
    if not isinstance(raw, dict):
        raise SchemaRejected("schema")
    mapping: dict[str, object] = {}
    for key, value in raw.items():
        if not isinstance(key, str):
            raise SchemaRejected("schema")
        mapping[key] = value
    return mapping


def _issue(schema: ArgumentSchema, value: object, *, at_root: bool) -> str | None:
    if schema.type_name != "object":
        if _matches(schema.type_name, value):
            return None
        return "args" if at_root else ""
    if not isinstance(value, dict):
        return "args" if at_root else ""
    for name in schema.required:
        if name not in value:
            return name
    for name, child in schema.fields.items():
        if name not in value:
            continue
        child_issue = _issue(child, value[name], at_root=False)
        if child_issue == "":
            return name
        if child_issue is not None:
            return child_issue
    extra = sorted(
        key for key in value if isinstance(key, str) and key not in schema.fields
    )
    if extra:
        return extra[0]
    if any(not isinstance(key, str) for key in value):
        return "args"
    return None


def _matches(type_name: str, value: object) -> bool:
    if type_name == "string":
        return isinstance(value, str)
    if type_name == "number":
        return isinstance(value, int | float) and not isinstance(value, bool)
    if type_name == "boolean":
        return isinstance(value, bool)
    if type_name == "array":
        return isinstance(value, list)
    return False
