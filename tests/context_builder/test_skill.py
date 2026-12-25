"""Task 113 — skill context-handoff só roteia o write. A skill handoff antiga fica."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

WRITE_FLAGS = ("--decisoes", "--pendencias", "--arquivos", "--proximo")
SECTION_TITLES = (
    "Decisões tomadas",
    "Pendências",
    "Arquivos alterados",
    "Próximo passo",
)


def test_context_handoff_skill_routes_write_only() -> None:
    for rel in (
        ".claude/skills/context-handoff/SKILL.md",
        ".cursor/skills/context-handoff/SKILL.md",
    ):
        path = REPO_ROOT / rel
        assert path.is_file(), path
        text = path.read_text(encoding="utf-8")
        assert "python -m config.context_builder write" in text
        assert ".claude/projetos/{slug}/HANDOFF.md" in text
        for flag in WRITE_FLAGS:
            assert flag in text
        for title in SECTION_TITLES:
            assert title in text
        assert "render" not in text.lower()


def test_legacy_handoff_skill_still_targets_temp() -> None:
    for rel in (
        ".claude/skills/handoff/SKILL.md",
        ".cursor/skills/handoff/SKILL.md",
    ):
        text = (REPO_ROOT / rel).read_text(encoding="utf-8").lower()
        assert "temporary directory" in text
        assert "not the current workspace" in text
