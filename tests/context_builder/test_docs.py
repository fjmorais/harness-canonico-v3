"""Task 116 — spec, cheatsheet, ADR 007 e guia do canônico."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SPEC = REPO_ROOT / "docs" / "context-builder.md"
CHEATSHEET = REPO_ROOT / "docs" / "context-builder-cheatsheet.md"
ADR = REPO_ROOT / "docs" / "adr" / "007-kernel-context-builder.md"
ADR_INDEX = REPO_ROOT / "docs" / "adr" / "README.md"
CLAUDE = REPO_ROOT / "CLAUDE.md"
AGENTS = REPO_ROOT / "AGENTS.md"


def test_spec_names_four_strategies() -> None:
    lowered = SPEC.read_text(encoding="utf-8").lower()
    for name in ("write", "select", "compress", "isolate"):
        assert name in lowered, name


def test_cheatsheet_orthogonality_and_tool_limit() -> None:
    lowered = CHEATSHEET.read_text(encoding="utf-8").lower()
    assert "memory-gate" in lowered
    assert "evidence-gate" in lowered
    assert "fluxo-events" in lowered
    assert "agent-policies" in lowered
    assert "orienta" in lowered
    assert "catálogo" in lowered
    assert "fase ativa" in lowered
    assert "nega" in lowered
    assert "cursor" in lowered


def test_adr_007_references_memory_gate() -> None:
    text = ADR.read_text(encoding="utf-8")
    lowered = text.lower()
    assert "memory-gate" in lowered
    assert "supersedida em parte por adr 013" in lowered
    assert "não bloqueia" in lowered
    assert "ide" in lowered
    index = ADR_INDEX.read_text(encoding="utf-8")
    assert "007-kernel-context-builder.md" in index
    assert "013-hooks-ide-memory-context.md" in index


def test_context_guides_mention_context_builder() -> None:
    for path in (CLAUDE, AGENTS):
        text = path.read_text(encoding="utf-8")
        assert "context-builder.yaml" in text
        assert "config/context_builder/" in text
        assert "python -m config.context_builder render|write" in text
