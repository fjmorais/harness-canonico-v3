"""Núcleo do método harness no stack_map (sempre instalado — não confundir com stacks opcionais)."""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
STACK_MAP_PATHS = (
    REPO_ROOT / ".claude" / "skills" / "install-harness" / "scripts" / "stack_map.json",
    REPO_ROOT / ".cursor" / "skills" / "install-harness" / "scripts" / "stack_map.json",
)

CORE_CATEGORY_NAMES = frozenset(
    {"foundation", "dev_workflow", "git_hygiene", "code_quality"},
)

# Método harness (HARNESS-GUIDE + fluxo SDD). install-harness fica só no canônico.
FROZEN_HARNESS_CORE_AGENTS = frozenset(
    {
        ".claude/agents/architect/agent-creator.md",
        ".claude/agents/architect/kb-architect.md",
        ".claude/agents/workflow/harness-brainstorm.md",
        ".claude/agents/workflow/harness-define.md",
        ".claude/agents/workflow/harness-design.md",
        ".claude/agents/workflow/harness-build.md",
        ".claude/agents/workflow/harness-iterate.md",
        ".claude/agents/workflow/harness-ship.md",
        ".claude/agents/workflow/eval-judge.md",
        ".claude/agents/dev/codebase-explorer.md",
        ".claude/agents/dev/revisor-codigo.md",
        ".claude/agents/dev/meeting-analyst.md",
        ".claude/agents/dev/prompt-crafter.md",
        ".claude/agents/dev/dev-loop-executor.md",
    }
)

FROZEN_HARNESS_CORE_SKILLS = frozenset(
    {
        ".claude/skills/adversarial-judge",
        ".claude/skills/create-rag-pipeline",
        ".claude/skills/search-strategy-check",
        ".claude/skills/excalidraw-diagram",
        ".claude/skills/harness-architect",
        ".claude/skills/grill-me",
        ".claude/skills/grill-with-docs",
        ".claude/skills/context-handoff",
        ".claude/skills/pii-scan",
    }
)

FROZEN_HARNESS_CORE_RULES = frozenset(
    {
        ".claude/rules/agente.md",
        ".claude/rules/seguranca.md",
        ".claude/rules/definicao-de-pronto.md",
        ".claude/rules/git-hygiene.md",
        ".claude/rules/estilo-codigo.md",
        ".claude/rules/testes.md",
    }
)

INSTALL_ALLOWLIST_NOT_IN_CHILD = frozenset(
    {
        ".claude/skills/install-harness",
    }
)


def _core_artifact_paths(stack_map: dict) -> set[str]:
    paths: set[str] = set()
    for category in stack_map["categories"]:
        if category["name"] not in CORE_CATEGORY_NAMES:
            continue
        for item in category["artifacts"]:
            paths.add(str(item["path"]))
    return paths


def _load_stack_map(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_stack_map_espelho_identico() -> None:
    a = _load_stack_map(STACK_MAP_PATHS[0])
    b = _load_stack_map(STACK_MAP_PATHS[1])
    assert a == b


def test_frozen_harness_core_agents_in_core_categories() -> None:
    for stack_map_path in STACK_MAP_PATHS:
        core_paths = _core_artifact_paths(_load_stack_map(stack_map_path))
        missing = sorted(FROZEN_HARNESS_CORE_AGENTS - core_paths)
        assert not missing, f"{stack_map_path}: agents core ausentes: {missing}"


def test_frozen_harness_core_skills_in_core_categories() -> None:
    for stack_map_path in STACK_MAP_PATHS:
        core_paths = _core_artifact_paths(_load_stack_map(stack_map_path))
        missing = sorted(FROZEN_HARNESS_CORE_SKILLS - core_paths)
        assert not missing, f"{stack_map_path}: skills core ausentes: {missing}"


def test_frozen_harness_core_rules_in_core_categories() -> None:
    for stack_map_path in STACK_MAP_PATHS:
        core_paths = _core_artifact_paths(_load_stack_map(stack_map_path))
        missing = sorted(FROZEN_HARNESS_CORE_RULES - core_paths)
        assert not missing, f"{stack_map_path}: rules core ausentes: {missing}"


def test_core_only_install_includes_agent_creator_and_adversarial_judge(tmp_path: Path) -> None:
    import subprocess
    import sys

    script = REPO_ROOT / ".claude/skills/install-harness/scripts/install_harness.py"
    target = tmp_path / "filho"
    target.mkdir()
    proc = subprocess.run(
        [
            sys.executable,
            str(script),
            str(target),
            "--canonical",
            str(REPO_ROOT),
            "--yes",
            "--category-preset",
            "core_only",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert (target / ".claude/agents/architect/agent-creator.md").is_file()
    assert (target / ".claude/skills/adversarial-judge/SKILL.md").is_file()
    assert (target / ".claude/rules/agente.md").is_file()
    assert not (target / ".claude/skills/install-harness").exists()


def test_allowlist_install_harness_not_required_in_core() -> None:
    for stack_map_path in STACK_MAP_PATHS:
        core_paths = _core_artifact_paths(_load_stack_map(stack_map_path))
        for path in INSTALL_ALLOWLIST_NOT_IN_CHILD:
            assert path not in core_paths
