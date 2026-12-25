"""Task 114 — render no enter de define/build e write no exit das cinco fases."""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
AGENTS = REPO_ROOT / ".claude" / "agents" / "workflow"
CURSOR_AGENTS = REPO_ROOT / ".cursor" / "agents" / "workflow"
HANDOFF = ".claude/projetos/{slug}/HANDOFF.md"
RENDER = "python -m config.context_builder render"
WRITE = "python -m config.context_builder write"

PHASE_AGENTS = {
    "harness-brainstorm.md": 0,
    "harness-define.md": 1,
    "harness-design.md": 2,
    "harness-build.md": 3,
    "harness-ship.md": 4,
}


def _text(root: Path, name: str) -> str:
    return (root / name).read_text(encoding="utf-8")


def _context_lines(text: str) -> list[str]:
    return [line for line in text.splitlines() if "config.context_builder" in line]


def _window(text: str, needle: str, before: int) -> str:
    index = text.index(needle)
    return text[max(0, index - before) : index].lower()


def test_define_cites_render_and_write() -> None:
    text = _text(AGENTS, "harness-define.md")
    render = f"{RENDER} --slug {{slug}} --phase 1"
    write = f"{WRITE} --slug {{slug}} --phase 1"
    assert render in text
    assert "enter" in _window(text, render, 500)
    assert write in text
    assert "exit" in _window(text, write, 500)
    assert HANDOFF in text


def test_build_cites_render_and_write() -> None:
    text = _text(AGENTS, "harness-build.md")
    render = f"{RENDER} --slug {{slug}} --phase 3 --task"
    write = f"{WRITE} --slug {{slug}} --phase 3"
    assert render in text
    assert "enter" in _window(text, render, 500)
    assert write in text
    assert "exit" in _window(text, write, 500)
    assert HANDOFF in text
    assert "python -m config.memory_gate prefetch --slug {slug} || true" in text


def test_other_phase_exits_cite_write() -> None:
    for name, phase in (
        ("harness-brainstorm.md", 0),
        ("harness-design.md", 2),
        ("harness-ship.md", 4),
    ):
        text = _text(AGENTS, name)
        write = f"{WRITE} --slug {{slug}} --phase {phase}"
        assert write in text, name
        assert "exit" in _window(text, write, 500), name
        assert HANDOFF in text, name


def test_cursor_agents_mirror_context_calls() -> None:
    for name in PHASE_AGENTS:
        claude = _text(AGENTS, name)
        cursor = _text(CURSOR_AGENTS, name)
        lines = _context_lines(claude)
        assert lines, name
        for line in lines:
            assert line in cursor, name
        assert HANDOFF in cursor


def test_no_forced_success_and_no_ide_hook() -> None:
    for root in (AGENTS, CURSOR_AGENTS):
        for name in PHASE_AGENTS:
            lines = _context_lines(_text(root, name))
            assert lines, f"{root}/{name}"
            for line in lines:
                assert "|| true" not in line, line

    hooks = json.loads((REPO_ROOT / ".cursor" / "hooks.json").read_text(encoding="utf-8"))
    pre = hooks["hooks"]["preToolUse"][0]
    assert pre["failClosed"] is True
    assert "matcher" not in pre
    assert "context_tools_pretooluse.py" in pre["command"]
    shell = hooks["hooks"]["beforeShellExecution"][0]["command"]
    assert "agent_policies_before_shell.sh" in shell
    settings = json.loads((REPO_ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    commands: list[str] = []
    bash_kept = False
    for block in settings["hooks"]["PreToolUse"]:
        for hook in block["hooks"]:
            commands.append(hook["command"])
        if block.get("matcher") == "Bash":
            bash_kept = "agent_policies_pretooluse.sh" in block["hooks"][0]["command"]
    assert bash_kept
    assert ".claude/hooks/context_tools_pretooluse.sh" in commands
    for rel in (
        ".claude/agents/dev/dev-loop-executor.md",
        ".cursor/agents/dev/dev-loop-executor.md",
    ):
        dev = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert "config.context_builder" not in dev
        assert "context-builder" not in dev
