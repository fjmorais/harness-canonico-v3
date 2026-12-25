"""Task 154 — cheatsheet, ADR 012 e o guia do canônico."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_cheatsheet_orthogonal_fail_closed() -> None:
    text = (REPO_ROOT / "docs" / "reliability-gate-cheatsheet.md").read_text(
        encoding="utf-8"
    )
    lowered = text.lower()
    assert "agent-policies" in lowered
    assert "ortogonal" in lowered
    assert "fail closed" in lowered
    assert "sem hook" in lowered


def test_adr_012_scope_and_wonts() -> None:
    text = (
        REPO_ROOT / "docs" / "adr" / "012-kernel-reliability-dev-session.md"
    ).read_text(encoding="utf-8")
    lowered = text.lower()
    assert "dev loop" in lowered
    assert "side effect" in lowered
    assert "won't" in lowered
    assert "hook" in lowered
    assert "reliability officer" in lowered
    index = (REPO_ROOT / "docs" / "adr" / "README.md").read_text(encoding="utf-8")
    assert "012-kernel-reliability-dev-session.md" in index


def test_guides_mention_reliability_gate() -> None:
    for name in ("CLAUDE.md", "AGENTS.md"):
        text = (REPO_ROOT / name).read_text(encoding="utf-8")
        assert "reliability-gate" in text
        assert "config.reliability_gate" in text
