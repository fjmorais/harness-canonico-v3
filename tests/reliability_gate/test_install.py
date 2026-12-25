"""Task 154 — foundation copia o contrato, sem seed e sem a suíte."""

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
    assert (REPO_ROOT / "config" / "reliability_gate" / "cli.py").is_file()
    for rel in STACK_MAPS:
        paths = _foundation(rel)
        assert "reliability-gate.yaml" not in paths
        assert paths["config"]["kind"] == "copy"
        assert ".harness/reliability-gate" not in paths
        assert all(
            "tests/reliability_gate" not in path and path != "tests" for path in paths
        )


def test_gitignore_ledger_both_runtimes() -> None:
    text = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    assert ".claude/dev/progress/LEDGER_*.jsonl" in text
    assert ".cursor/dev/progress/LEDGER_*.jsonl" in text


def test_package_does_not_call_policies() -> None:
    package = REPO_ROOT / "config" / "reliability_gate"
    text = "\n".join(path.read_text(encoding="utf-8") for path in package.glob("*.py"))
    lowered = text.lower()
    for token in (
        "agent_policies",
        "agent-policies",
        "urllib",
        "socket",
        "requests",
        "httpx",
    ):
        assert token not in lowered
