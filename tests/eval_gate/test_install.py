"""Task 124 — foundation copia contrato e judge, sem seed e sem golden."""

from __future__ import annotations

import json
from pathlib import Path
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
STACK_MAPS = (
    ".claude/skills/install-harness/scripts/stack_map.json",
    ".cursor/skills/install-harness/scripts/stack_map.json",
)


def _foundation(rel: str) -> dict[str, dict[str, object]]:
    stack = json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
    foundation = next(item for item in stack["categories"] if item["name"] == "foundation")
    return {item["path"]: item for item in foundation["artifacts"]}


def test_foundation_copies_contract_and_judge() -> None:
    assert (resolve_contract("eval-gate.yaml")).is_file()
    assert (REPO_ROOT / ".claude/agents/workflow/eval-judge.md").is_file()
    assert (REPO_ROOT / "config/eval_gate/cli.py").is_file()
    for rel in STACK_MAPS:
        paths = _foundation(rel)
        assert "eval-gate.yaml" not in paths
        assert paths[".claude/agents/workflow/eval-judge.md"]["kind"] == "copy"
        assert paths["config"]["kind"] == "copy"


def test_eval_gate_has_no_seed() -> None:
    contract = (resolve_contract("eval-gate.yaml")).read_text(encoding="utf-8")
    assert "seed: true" not in contract
    for rel in STACK_MAPS:
        paths = _foundation(rel)
        assert ".harness/eval-gate" not in paths
        for path, item in paths.items():
            if "eval-gate" in path or path.endswith("eval-judge.md"):
                assert item.get("seed") is not True


def test_golden_cases_stay_on_canonical() -> None:
    assert (REPO_ROOT / "tests/eval_golden/de/pass-clean/case.yaml").is_file()
    for rel in STACK_MAPS:
        text = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert "tests/eval_golden" not in text
        assert "eval_golden" not in text
