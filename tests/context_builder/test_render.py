"""Tasks 108–110 — render do manifesto por fase, override e recusa."""

from __future__ import annotations

import contextlib
from io import StringIO
from pathlib import Path

from config.context_builder.cli import main
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = resolve_contract("context-builder.yaml")
KB_SENTINEL = "SENTINELA_CORPO_KB_NAO_INLINE"
PREFETCH = "python -m config.memory_gate prefetch --slug {slug}"


def _stage_root(tmp_path: Path) -> Path:
    """Árvore mínima com os paths do contrato, sem espelho Cursor."""
    root = tmp_path / "repo"
    files = [
        ".claude/skills/grill-me/SKILL.md",
        ".claude/skills/to-prd/SKILL.md",
        ".claude/skills/harness-architect/SKILL.md",
        ".claude/skills/new-adr/SKILL.md",
        ".claude/skills/gen-tests/SKILL.md",
        ".claude/skills/sync-context/SKILL.md",
        ".claude/kb/testing/index.md",
    ]
    for rel in files:
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        body = f"{KB_SENTINEL}\n" if rel.endswith("testing/index.md") else f"# {rel}\n"
        path.write_text(body, encoding="utf-8")
    (root / ".claude" / "projetos").mkdir(parents=True)
    return root


def _render(
    root: Path,
    phase: str,
    slug: str,
    *,
    task: Path | None = None,
) -> tuple[int, str, str]:
    argv = [
        "render",
        "--slug",
        slug,
        "--phase",
        phase,
        "--root",
        str(root),
        "--contract",
        str(CONTRACT),
    ]
    if task is not None:
        argv.extend(["--task", str(task)])
    if phase.isdigit() and phase in {"1", "2", "3", "4"}:
        from config.context_builder.handoff import write_handoff

        write_handoff(
            root=root,
            slug=slug,
            phase=int(phase) - 1,
            decisoes="anterior",
            pendencias="nenhuma",
            arquivos="a.py",
            proximo="seguir",
        )
    stdout, stderr = StringIO(), StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = main(argv)
    return code, stdout.getvalue(), stderr.getvalue()


def _manifest(root: Path, slug: str) -> Path:
    return root / ".claude" / "projetos" / slug / "context-manifest.yaml"


def test_render_phase_1_default(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    code, _stdout, stderr = _render(root, "1", "fase-1")
    manifest = _manifest(root, "fase-1")
    assert code == 0, stderr
    assert manifest.is_file()
    text = manifest.read_text(encoding="utf-8")
    assert ".claude/skills/grill-me/SKILL.md" in text
    assert ".claude/kb/" not in text
    assert "AskUserQuestion" in text


def test_render_phase_3_default(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    code, _stdout, stderr = _render(root, "3", "fase-3")
    assert code == 0, stderr
    text = _manifest(root, "fase-3").read_text(encoding="utf-8")
    assert ".claude/kb/testing/index.md" in text
    assert ".claude/skills/gen-tests/SKILL.md" in text
    assert "TodoWrite" in text
    assert PREFETCH in text


def test_render_phases_0_and_2_default(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    code_0, _out0, err0 = _render(root, "0", "fase-0")
    code_2, _out2, err2 = _render(root, "2", "fase-2")
    assert code_0 == 0, err0
    assert code_2 == 0, err2
    phase_0 = _manifest(root, "fase-0").read_text(encoding="utf-8")
    phase_2 = _manifest(root, "fase-2").read_text(encoding="utf-8")
    assert "Task" in phase_0
    assert "AskUserQuestion" in phase_0
    assert ".claude/kb/" not in phase_0
    assert ".claude/skills/to-prd/SKILL.md" in phase_2
    assert ".claude/skills/harness-architect/SKILL.md" in phase_2
    assert ".claude/skills/new-adr/SKILL.md" in phase_2
    assert "Bash" in phase_2
    assert "AskUserQuestion" in phase_2
    assert ".claude/kb/" not in phase_2


def test_render_does_not_inline_kb_body(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    code, _stdout, stderr = _render(root, "3", "sem-corpo")
    assert code == 0, stderr
    text = _manifest(root, "sem-corpo").read_text(encoding="utf-8")
    assert ".claude/kb/testing/index.md" in text
    assert KB_SENTINEL not in text


def test_context_section_replaces_only_present_keys(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    for rel in (
        ".claude/kb/databricks/index.md",
        ".claude/kb/pipeline/index.md",
    ):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("corpo-de-dominio\n", encoding="utf-8")
    task = root / "task.md"
    task.write_text(
        "# Task\n\n"
        "## Context\n\n"
        "kb:\n"
        "  - .claude/kb/databricks/index.md\n"
        "  - .claude/kb/pipeline/index.md\n",
        encoding="utf-8",
    )
    code, _stdout, stderr = _render(root, "3", "override", task=task)
    assert code == 0, stderr
    text = _manifest(root, "override").read_text(encoding="utf-8")
    assert ".claude/kb/databricks/index.md" in text
    assert ".claude/kb/pipeline/index.md" in text
    assert "testing/index.md" not in text
    assert ".claude/skills/gen-tests/SKILL.md" in text
    assert "TodoWrite" in text
    assert PREFETCH in text
    assert "corpo-de-dominio" not in text


def test_missing_context_section_keeps_phase_default(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    task = root / "task-antiga.md"
    task.write_text("# Task antiga\n\nSem bloco de contexto.\n", encoding="utf-8")
    code, _stdout, stderr = _render(root, "3", "sem-secao", task=task)
    assert code == 0, stderr
    text = _manifest(root, "sem-secao").read_text(encoding="utf-8")
    assert ".claude/kb/testing/index.md" in text
    assert ".claude/skills/gen-tests/SKILL.md" in text
    assert "TodoWrite" in text
    assert PREFETCH in text


def test_missing_path_exits_1_without_writing(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    missing = ".claude/kb/nao-existe/index.md"
    task = root / "task-ausente.md"
    task.write_text(
        "# Task\n\n## Context\n\nkb:\n  - " + missing + "\n",
        encoding="utf-8",
    )
    code, _stdout, stderr = _render(root, "3", "ausente", task=task)
    assert code == 1
    assert not _manifest(root, "ausente").exists()
    assert missing in stderr


def test_unknown_phase_exits_1(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    code, _stdout, stderr = _render(root, "9", "fase-ruim")
    assert code == 1
    assert not _manifest(root, "fase-ruim").exists()
    assert "9" in stderr


def test_reject_stderr_names_the_cause(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    missing = ".claude/skills/fantasma/SKILL.md"
    task = root / "task-causa.md"
    task.write_text(
        "# Task\n\n## Context\n\nskills:\n  - " + missing + "\n",
        encoding="utf-8",
    )
    code_path, _out_path, err_path = _render(root, "1", "causa-path", task=task)
    assert code_path == 1
    assert missing in err_path
    code_phase, _out_phase, err_phase = _render(root, "9", "causa-fase")
    assert code_phase == 1
    assert "9" in err_phase


def test_render_phase_4_after_skill_exists(tmp_path: Path) -> None:
    claude_skill = REPO_ROOT / ".claude" / "skills" / "context-handoff" / "SKILL.md"
    cursor_skill = REPO_ROOT / ".cursor" / "skills" / "context-handoff" / "SKILL.md"
    assert claude_skill.is_file()
    assert cursor_skill.is_file()
    root = _stage_root(tmp_path)
    staged = root / ".claude" / "skills" / "context-handoff" / "SKILL.md"
    staged.parent.mkdir(parents=True, exist_ok=True)
    staged.write_text(claude_skill.read_text(encoding="utf-8"), encoding="utf-8")
    code, _stdout, stderr = _render(root, "4", "fase-4")
    assert code == 0, stderr
    text = _manifest(root, "fase-4").read_text(encoding="utf-8")
    assert ".claude/skills/sync-context/SKILL.md" in text
    assert ".claude/skills/context-handoff/SKILL.md" in text
    assert ".claude/kb/" not in text


def test_relative_task_resolves_against_root(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    (root / "rel.md").write_text("# Task\n\nSem bloco de contexto.\n", encoding="utf-8")
    code, _stdout, stderr = _render(root, "1", "rel-task", task=Path("rel.md"))
    assert code == 0, stderr
    text = _manifest(root, "rel-task").read_text(encoding="utf-8")
    assert ".claude/skills/grill-me/SKILL.md" in text
