"""Task 130 — ponteiro no enter do SDD e fechamento no ship."""

from __future__ import annotations

from pathlib import Path

import pytest

from config.budget_gate.slug import close_active_slice, read_slug, write_active_slug

REPO_ROOT = Path(__file__).resolve().parents[2]
RUNTIMES = (".claude", ".cursor")
SDD_RELATIVE = (
    "agents/workflow/harness-brainstorm.md",
    "skills/grill-me/SKILL.md",
    "agents/workflow/harness-define.md",
    "agents/workflow/harness-design.md",
    "skills/to-prd/SKILL.md",
    "skills/harness-architect/SKILL.md",
    "skills/to-tasks/SKILL.md",
    "agents/workflow/harness-build.md",
    "agents/dev/revisor-codigo.md",
    "agents/workflow/harness-ship.md",
    "commands/scorecard.md",
)
DEV_LOOP_RELATIVE = (
    "agents/dev/prompt-crafter.md",
    "agents/dev/dev-loop-executor.md",
)


def test_default_root_follows_cwd(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    write_active_slug("alpha")
    pointer = tmp_path / ".harness" / "budget" / "active-slug"
    assert pointer.read_text(encoding="utf-8").strip() == "alpha"
    close_active_slice()
    payload = read_slug(tmp_path / ".harness" / "budget", "alpha")
    assert payload is not None
    assert payload["slice_started_at"] is None


def test_sdd_agents_write_active_slug() -> None:
    for runtime in RUNTIMES:
        for relative in SDD_RELATIVE:
            text = (REPO_ROOT / runtime / relative).read_text(encoding="utf-8")
            assert "write_active_slug" in text, relative
            assert ".harness/budget/active-slug" in text, relative


def test_dev_loop_does_not_write_active_slug() -> None:
    for runtime in RUNTIMES:
        for relative in DEV_LOOP_RELATIVE:
            text = (REPO_ROOT / runtime / relative).read_text(encoding="utf-8")
            assert "write_active_slug" not in text, relative
            assert ".harness/budget/active-slug" not in text, relative


def test_ship_clears_pointer_and_closes_slice() -> None:
    for runtime in RUNTIMES:
        text = (
            REPO_ROOT / runtime / "agents/workflow/harness-ship.md"
        ).read_text(encoding="utf-8")
        lowered = text.lower()
        assert "close_active_slice" in text
        assert "rm -f .harness/budget/active-slug" in text
        assert "sem zerar" in lowered
        assert "slugs/{slug}.json" in text
