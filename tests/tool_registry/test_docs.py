"""Task 147 — cheatsheet, ADR 011 and the canonical guide."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_adr_007_list_does_not_block_ide() -> None:
    text = (REPO_ROOT / "docs" / "adr" / "007-kernel-context-builder.md").read_text(
        encoding="utf-8"
    )
    assert "não bloqueia" in text
    assert "IDE" in text


def test_cheatsheet_extras_off_and_no_process() -> None:
    text = (REPO_ROOT / "docs" / "tool-registry-cheatsheet.md").read_text(
        encoding="utf-8"
    )
    assert "extras-apply" in text
    assert "extras-clear" in text
    assert "não sobe processo" in text
    assert ".mcp.json" in text


def test_adr_011_scope_and_wonts() -> None:
    text = (REPO_ROOT / "docs" / "adr" / "011-kernel-tool-registry.md").read_text(
        encoding="utf-8"
    )
    lowered = text.lower()
    assert "dispatcher local" in lowered
    assert "won't" in lowered
    for item in ("mcp", "seed", "tool officer", "hook", "agent-policies"):
        assert item in lowered


def test_guides_mention_tool_registry() -> None:
    for name in ("CLAUDE.md", "AGENTS.md"):
        text = (REPO_ROOT / name).read_text(encoding="utf-8")
        assert "tool-registry" in text
        assert "config.tool_registry" in text
