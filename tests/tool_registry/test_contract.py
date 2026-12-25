"""Task 140 — the v1 catalog loads nine entries with closed effects."""

from __future__ import annotations

from pathlib import Path

from config.tool_registry.contract import ToolRegistryContract
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = resolve_contract("tool-registry.yaml")

EXPECTED_EFFECTS = {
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

_FORBIDDEN_FIELD_NAMES = frozenset(
    {"dsn", "uri", "password", "host", "connection_string", "connectionstring"}
)


def test_catalog_v1_effects() -> None:
    contract = ToolRegistryContract.load(CONTRACT_PATH)
    assert set(contract.tools) == set(EXPECTED_EFFECTS)
    for name, effect in EXPECTED_EFFECTS.items():
        entry = contract.tools[name]
        assert entry.effect == effect
        assert _field_names(entry.schema).isdisjoint(_FORBIDDEN_FIELD_NAMES)


def _field_names(schema: object) -> set[str]:
    names: set[str] = set()
    fields = getattr(schema, "fields", {})
    for name, child in fields.items():
        names.add(name.lower())
        names.update(_field_names(child))
    return names
