"""Task 132 — cheatsheet, ADR 009 e guia do canônico."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CHEATSHEET = REPO_ROOT / "docs" / "budget-gate-cheatsheet.md"
ADR = REPO_ROOT / "docs" / "adr" / "009-kernel-budget-gate.md"
ADR_INDEX = REPO_ROOT / "docs" / "adr" / "README.md"
CLAUDE = REPO_ROOT / "CLAUDE.md"
AGENTS = REPO_ROOT / "AGENTS.md"


def test_cheatsheet_local_counter_and_orthogonality() -> None:
    lowered = CHEATSHEET.read_text(encoding="utf-8").lower()
    assert "contador local" in lowered
    assert "sessão" in lowered
    assert "slug" in lowered
    assert "evidence-gate" in lowered
    assert "validar" in lowered
    assert "agent-policies" in lowered


def test_adr_009_scope_and_wonts() -> None:
    lowered = ADR.read_text(encoding="utf-8").lower()
    assert "um kernel" in lowered
    assert "won't" in lowered
    assert "model routing" in lowered
    assert "mutex" in lowered
    assert "reset" in lowered
    assert "budget officer" in lowered
    index = ADR_INDEX.read_text(encoding="utf-8")
    assert "009-kernel-budget-gate.md" in index


def test_guides_mention_budget_gate() -> None:
    for path in (CLAUDE, AGENTS):
        text = path.read_text(encoding="utf-8")
        assert "budget-gate.yaml" in text
        assert "config/budget_gate/" in text
        assert "python -m config.budget_gate check|status" in text
