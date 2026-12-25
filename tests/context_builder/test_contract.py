"""Task 107 — contrato das cinco fases e loader que recusa YAML inválido."""

from __future__ import annotations

from pathlib import Path

import pytest

from config.context_builder import ContextBuilderContract
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = resolve_contract("context-builder.yaml")

PHASE_1_SKILL = ".claude/skills/grill-me/SKILL.md"
PHASE_3_KB = ".claude/kb/testing/index.md"
PHASE_3_SKILL = ".claude/skills/gen-tests/SKILL.md"
PHASE_3_SOURCE = "python -m config.memory_gate prefetch --slug {slug}"
PHASE_4_SKILLS = (
    ".claude/skills/sync-context/SKILL.md",
    ".claude/skills/context-handoff/SKILL.md",
)
# Nomes do Cursor casam pelo mesmo nome no gate (tool_gate). Removê-los nega a tool com fase ativa.
CURSOR_TOOLS = (
    "read_file",
    "list_dir",
    "grep",
    "write",
    "search_replace",
    "run_terminal_command",
    "ask_user_question",
)
PHASE_0_TOOLS = (
    "Read",
    "Write",
    "Edit",
    "Bash",
    "AskUserQuestion",
    "Task",
    *CURSOR_TOOLS,
)
PHASE_3_TOOLS = (
    "Read",
    "Write",
    "Edit",
    "Bash",
    "TodoWrite",
    "Task",
    *CURSOR_TOOLS,
    "todo_write",
)


def test_contract_loads_five_phases() -> None:
    assert CONTRACT_PATH.is_file(), (
        f"Fonte única ausente: {CONTRACT_PATH}. Crie context-builder.yaml no caminho resolvido."
    )
    contract = ContextBuilderContract.load(CONTRACT_PATH)
    assert contract.version >= 1
    assert set(contract.phases) == {0, 1, 2, 3, 4}


def test_phase_1_grill_skill_and_no_kb() -> None:
    phase = ContextBuilderContract.load(CONTRACT_PATH).phase(1)
    assert phase.kb == ()
    assert phase.skills == (PHASE_1_SKILL,)
    assert phase.tools == PHASE_0_TOOLS


def test_phase_3_testing_and_prefetch_source() -> None:
    phase = ContextBuilderContract.load(CONTRACT_PATH).phase(3)
    assert phase.kb == (PHASE_3_KB,)
    assert phase.skills == (PHASE_3_SKILL,)
    assert phase.tools == PHASE_3_TOOLS
    assert phase.sources == (PHASE_3_SOURCE,)


def test_phase_4_lists_context_handoff_skill() -> None:
    phase = ContextBuilderContract.load(CONTRACT_PATH).phase(4)
    assert phase.kb == ()
    assert phase.skills == PHASE_4_SKILLS
    assert phase.sources == ()


def test_phases_0_and_2_have_no_kb() -> None:
    contract = ContextBuilderContract.load(CONTRACT_PATH)
    phase_0 = contract.phase(0)
    phase_2 = contract.phase(2)
    assert phase_0.kb == ()
    assert phase_0.skills == ()
    assert phase_0.tools == PHASE_0_TOOLS
    assert phase_2.tools == PHASE_0_TOOLS
    assert phase_2.kb == ()
    assert phase_2.skills == (
        ".claude/skills/to-prd/SKILL.md",
        ".claude/skills/harness-architect/SKILL.md",
        ".claude/skills/new-adr/SKILL.md",
    )


def test_invalid_contract_fails(tmp_path: Path) -> None:
    missing_phases = tmp_path / "missing-phases.yaml"
    missing_phases.write_text("version: 1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="phases"):
        ContextBuilderContract.load(missing_phases)

    empty_tools = tmp_path / "empty-tools.yaml"
    empty_tools.write_text(
        "version: 1\n"
        "phases:\n"
        "  0:\n"
        "    kb: []\n"
        "    skills: []\n"
        "    tools: []\n"
        "    sources: []\n"
        "  1:\n"
        "    kb: []\n"
        "    skills: []\n"
        "    tools:\n"
        "      - Read\n"
        "    sources: []\n"
        "  2:\n"
        "    kb: []\n"
        "    skills: []\n"
        "    tools:\n"
        "      - Read\n"
        "    sources: []\n"
        "  3:\n"
        "    kb: []\n"
        "    skills: []\n"
        "    tools:\n"
        "      - Read\n"
        "    sources: []\n"
        "  4:\n"
        "    kb: []\n"
        "    skills: []\n"
        "    tools:\n"
        "      - Read\n"
        "    sources: []\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="tools"):
        ContextBuilderContract.load(empty_tools)


def test_package_does_not_import_memory_gate() -> None:
    package = REPO_ROOT / "config" / "context_builder"
    assert package.is_dir()
    for path in package.rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert "memory_gate" not in text, path
        assert "config.memory_gate" not in text, path
