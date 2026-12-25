"""Task 125 — cheatsheet, ADR 008 e guia do canônico."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CHEATSHEET = REPO_ROOT / "docs" / "eval-gate-cheatsheet.md"
ADR = REPO_ROOT / "docs" / "adr" / "008-kernel-eval-gate.md"
ADR_INDEX = REPO_ROOT / "docs" / "adr" / "README.md"
CLAUDE = REPO_ROOT / "CLAUDE.md"
AGENTS = REPO_ROOT / "AGENTS.md"


def test_cheatsheet_orthogonality_pin_and_judge() -> None:
    lowered = CHEATSHEET.read_text(encoding="utf-8").lower()
    assert "evidence-gate" in lowered
    assert "expect" in lowered
    assert "fail-soft" in lowered


def test_adr_008_scope_and_wonts() -> None:
    lowered = ADR.read_text(encoding="utf-8").lower()
    assert "um kernel" in lowered
    assert "won't" in lowered
    assert "eval online" in lowered
    index = ADR_INDEX.read_text(encoding="utf-8")
    assert "008-kernel-eval-gate.md" in index


def test_guides_mention_eval_gate() -> None:
    for path in (CLAUDE, AGENTS):
        text = path.read_text(encoding="utf-8")
        assert "eval-gate.yaml" in text
        assert "config/eval_gate/" in text
        assert "python -m config.eval_gate run|report" in text
