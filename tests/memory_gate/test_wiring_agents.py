"""Task 105 — wiring por instrução em build e ship, com hook Cursor que não chama extract."""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
BUILD_CLAUDE = REPO_ROOT / ".claude" / "agents" / "workflow" / "harness-build.md"
BUILD_CURSOR = REPO_ROOT / ".cursor" / "agents" / "workflow" / "harness-build.md"
SHIP_CLAUDE = REPO_ROOT / ".claude" / "agents" / "workflow" / "harness-ship.md"
SHIP_CURSOR = REPO_ROOT / ".cursor" / "agents" / "workflow" / "harness-ship.md"

PREFETCH_CMD = "python -m config.memory_gate prefetch --slug {slug} || true"
EXTRACT_CMD = "python -m config.memory_gate extract"


def test_harness_build_cites_prefetch() -> None:
    text = BUILD_CLAUDE.read_text(encoding="utf-8")
    assert PREFETCH_CMD in text
    window = text[
        text.index("memory-gate") : text.index(PREFETCH_CMD) + len(PREFETCH_CMD)
    ]
    lowered = window.lower()
    assert "enter" in lowered
    assert "fail-soft" in lowered


def test_harness_ship_cites_extract() -> None:
    text = SHIP_CLAUDE.read_text(encoding="utf-8")
    assert EXTRACT_CMD in text
    assert "--funcionou" in text
    assert "--falhou" in text
    assert "--nao-repetir" in text
    assert "|| true" in text
    window = text[text.index("memory-gate") : text.index(EXTRACT_CMD) + 80]
    assert "fechamento" in window.lower()
    assert "fail-soft" in window.lower()


def test_dev_loop_cites_memory_close() -> None:
    for path in (
        REPO_ROOT / ".claude" / "agents" / "dev" / "dev-loop-executor.md",
        REPO_ROOT / ".cursor" / "agents" / "dev" / "dev-loop-executor.md",
    ):
        text = path.read_text(encoding="utf-8")
        assert "python -m config.memory_gate extract" in text
        assert "--run-id" in text
        assert "python -m config.memory_gate aprovar" in text
        assert "python -m config.memory_gate dispensar" in text
        assert "EXIT_COMPLETE" in text


def test_cursor_agents_mirror_memory_calls() -> None:
    claude_build = BUILD_CLAUDE.read_text(encoding="utf-8")
    cursor_build = BUILD_CURSOR.read_text(encoding="utf-8")
    claude_ship = SHIP_CLAUDE.read_text(encoding="utf-8")
    cursor_ship = SHIP_CURSOR.read_text(encoding="utf-8")
    assert PREFETCH_CMD in claude_build
    assert PREFETCH_CMD in cursor_build
    assert EXTRACT_CMD in claude_ship
    assert EXTRACT_CMD in cursor_ship
    assert "--nao-repetir" in cursor_ship
    assert "|| true" in cursor_ship


def test_cursor_memory_hook_does_not_call_extract() -> None:
    hooks = json.loads(
        (REPO_ROOT / ".cursor" / "hooks.json").read_text(encoding="utf-8")
    )
    stop = hooks["hooks"]["stop"][0]
    assert stop["loop_limit"] == 1
    assert stop["failClosed"] is False
    assert "memory_gate_stop.py" in stop["command"]
    session_end = hooks["hooks"]["sessionEnd"]
    assert any("budget_gate_session_end.sh" in item["command"] for item in session_end)
    memory_end = [
        item for item in session_end if "memory_gate_session_end.py" in item["command"]
    ]
    assert memory_end
    assert memory_end[0]["failClosed"] is False
    script = (REPO_ROOT / ".cursor" / "hooks" / "memory_gate_session_end.py").read_text(
        encoding="utf-8"
    )
    assert "extract_lesson" not in script
    assert "subprocess" not in script
    settings = (REPO_ROOT / ".claude" / "settings.json").read_text(encoding="utf-8")
    assert "agent_policies_pretooluse.sh" in settings
    assert "memory_gate_stop.py" not in settings
    assert "memory_gate_session_end.py" not in settings
