"""Task 131 — foundation, gitignore e hooks fail open."""

from __future__ import annotations

import json
from pathlib import Path
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
STACK_MAPS = (
    ".claude/skills/install-harness/scripts/stack_map.json",
    ".cursor/skills/install-harness/scripts/stack_map.json",
)


def _foundation(relative: str) -> dict[str, dict[str, object]]:
    stack = json.loads((REPO_ROOT / relative).read_text(encoding="utf-8"))
    foundation = next(item for item in stack["categories"] if item["name"] == "foundation")
    return {item["path"]: item for item in foundation["artifacts"]}


def test_foundation_copies_contract_and_hooks() -> None:
    assert (resolve_contract("budget-gate.yaml")).is_file()
    for relative in STACK_MAPS:
        paths = _foundation(relative)
        assert "budget-gate.yaml" not in paths
        assert paths[".claude/hooks"]["kind"] == "copy"
        assert paths[".cursor/hooks"]["kind"] == "copy"
        assert paths["config"]["kind"] == "copy"
    for relative in (
        ".claude/hooks/budget_gate_session_start.sh",
        ".claude/hooks/budget_gate_session_end.sh",
        ".claude/hooks/budget_gate_user_prompt.sh",
        ".cursor/hooks/budget_gate_session_start.sh",
        ".cursor/hooks/budget_gate_session_end.sh",
        ".cursor/hooks/budget_gate_before_submit.sh",
    ):
        assert (REPO_ROOT / relative).is_file(), relative


def test_budget_state_has_no_seed() -> None:
    for relative in STACK_MAPS:
        paths = _foundation(relative)
        assert ".harness/budget" not in paths
        for path, item in paths.items():
            if "budget" in path:
                assert item.get("seed") is not True


def test_gitignore_covers_budget_state() -> None:
    text = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    lines = [line.strip() for line in text.splitlines()]
    assert ".harness/budget/" in lines
    assert ".harness/memory/" not in lines
    assert ".harness/memory/hook-state/" in lines


def test_policies_hook_remains_and_budget_fail_open() -> None:
    hooks = json.loads((REPO_ROOT / ".cursor" / "hooks.json").read_text(encoding="utf-8"))
    shell = hooks["hooks"]["beforeShellExecution"]
    assert any("agent_policies_before_shell.sh" in item["command"] for item in shell)
    prompt = hooks["hooks"]["beforeSubmitPrompt"][0]
    assert prompt["failClosed"] is False
    assert "budget_gate_before_submit.sh" in prompt["command"]
    start = hooks["hooks"]["sessionStart"][0]
    assert start["failClosed"] is False
    settings = json.loads((REPO_ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    blob = json.dumps(settings["hooks"])
    assert "agent_policies_pretooluse.sh" in blob
    assert "UserPromptSubmit" in settings["hooks"]
    assert "SessionStart" in settings["hooks"]
    script = (REPO_ROOT / ".cursor" / "hooks" / "budget_gate_before_submit.sh").read_text(
        encoding="utf-8"
    )
    assert "exit 2" in script
    assert "exit 0" in script


def test_generate_keeps_policies_hook_and_budget_fail_open() -> None:
    import importlib.util

    script = (
        REPO_ROOT
        / ".claude"
        / "skills"
        / "install-harness"
        / "scripts"
        / "install_harness.py"
    )
    spec = importlib.util.spec_from_file_location("install_harness_budget", script)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    hooks = json.loads(
        module.generate_content(
            ".cursor/hooks.json",
            "filho",
            "",
            canonical=REPO_ROOT,
        )
    )
    assert "agent_policies_before_shell.sh" in hooks["hooks"]["beforeShellExecution"][0]["command"]
    for name in ("sessionStart", "sessionEnd", "beforeSubmitPrompt"):
        assert hooks["hooks"][name][0]["failClosed"] is False
    settings = json.loads(
        module.generate_content(
            ".claude/settings.json",
            "filho",
            "python",
            canonical=REPO_ROOT,
        )
    )
    blob = json.dumps(settings["hooks"])
    assert "agent_policies_pretooluse.sh" in blob
    assert "UserPromptSubmit" in settings["hooks"]
