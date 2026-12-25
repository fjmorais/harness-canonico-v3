"""Task 106 — ADR 006, cheatsheet e guia do canônico."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ADR = REPO_ROOT / "docs" / "adr" / "006-kernel-memory-gate.md"
ADR_INDEX = REPO_ROOT / "docs" / "adr" / "README.md"
CHEATSHEET = REPO_ROOT / "docs" / "memory-gate-cheatsheet.md"
CLAUDE = REPO_ROOT / "CLAUDE.md"
AGENTS = REPO_ROOT / "AGENTS.md"


def test_adr_006_records_scope_and_wonts() -> None:
    text = ADR.read_text(encoding="utf-8")
    lowered = text.lower()
    assert "um kernel" in lowered
    assert "evidence-gate" in lowered
    assert "fluxo-events" in lowered
    assert "agent-policies" in lowered
    for token in (
        "embedding",
        "llm",
        "hook",
        "dev loop",
        "idempot",
        "memory officer",
        "scanner",
    ):
        assert token in lowered, token
    index = ADR_INDEX.read_text(encoding="utf-8")
    assert "006-kernel-memory-gate.md" in index
    assert "supersedida em parte por adr 013" in lowered


def test_cheatsheet_orthogonality_and_procedural_rule() -> None:
    lowered = CHEATSHEET.read_text(encoding="utf-8").lower()
    assert "não é aceite" in lowered
    assert "não é telemetria" in lowered
    assert "não é deny" in lowered
    assert "não é scorecard" in lowered
    assert "promoção humana" in lowered
    assert "skill" in lowered
    assert "kb" in lowered


def test_context_guides_mention_memory_gate() -> None:
    claude = CLAUDE.read_text(encoding="utf-8")
    agents = AGENTS.read_text(encoding="utf-8")
    assert "memory-gate.yaml" in claude
    assert "config/memory_gate/" in claude
    assert "python -m config.memory_gate prefetch|append|extract" in claude
    assert "memory-gate.yaml" in agents
    assert "config/memory_gate/" in agents
    assert "python -m config.memory_gate prefetch|append|extract" in agents
