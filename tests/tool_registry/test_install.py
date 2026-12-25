"""Task 147 — foundation copies the contract, without seed or a new test item."""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
STACK_MAPS = (
    ".claude/skills/install-harness/scripts/stack_map.json",
    ".cursor/skills/install-harness/scripts/stack_map.json",
)


def _foundation(rel: str) -> dict[str, dict[str, object]]:
    stack = json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
    foundation = next(
        item for item in stack["categories"] if item["name"] == "foundation"
    )
    return {item["path"]: item for item in foundation["artifacts"]}


def test_foundation_copies_contract_without_seed() -> None:
    assert (REPO_ROOT / "config" / "tool_registry" / "cli.py").is_file()
    for rel in STACK_MAPS:
        paths = _foundation(rel)
        assert "tool-registry.yaml" not in paths
        assert paths["config"]["kind"] == "copy"
        assert ".harness/tool-registry" not in paths
        assert all(
            "tests/tool_registry" not in path and path != "tests" for path in paths
        )


def test_mcp_starts_off() -> None:
    payload = json.loads((REPO_ROOT / ".mcp.json").read_text(encoding="utf-8"))
    assert payload["mcpServers"] == {}
    catalog = json.loads(
        (REPO_ROOT / "config" / "tool_registry" / "mcp_catalog.json").read_text(
            encoding="utf-8"
        )
    )
    assert set(catalog) == {"context7", "postgres"}


def test_package_does_not_call_policies_or_mcp() -> None:
    package = REPO_ROOT / "config" / "tool_registry"
    text = "\n".join(path.read_text(encoding="utf-8") for path in package.glob("*.py"))
    lowered = text.lower()
    for token in (
        "agent_policies",
        "agent-policies",
        "subprocess",
        "popen",
        "urllib",
        "socket",
        "requests",
        "httpx",
    ):
        assert token not in lowered
