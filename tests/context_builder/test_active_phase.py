"""Fase ativa gravada pelo render/write e removida pelo clear-phase."""

from __future__ import annotations

import contextlib
from io import StringIO
from pathlib import Path

from config.context_builder.cli import main
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = resolve_contract("context-builder.yaml")


def _stage_root(tmp_path: Path) -> Path:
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
        path.write_text(f"# {rel}\n", encoding="utf-8")
    (root / ".claude" / "projetos").mkdir(parents=True)
    return root


def _run(argv: list[str]) -> tuple[int, str, str]:
    stdout = StringIO()
    stderr = StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = main(argv)
    return code, stdout.getvalue(), stderr.getvalue()


def test_render_writes_active_phase(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    from config.context_builder.handoff import write_handoff

    write_handoff(
        root=root,
        slug="fase-demo",
        phase=0,
        decisoes="anterior",
        pendencias="nenhuma",
        arquivos="a.py",
        proximo="seguir",
    )
    code, _out, err = _run(
        [
            "render",
            "--slug",
            "fase-demo",
            "--phase",
            "1",
            "--root",
            str(root),
            "--contract",
            str(CONTRACT),
        ]
    )
    assert code == 0, err
    text = (root / ".harness" / "context" / "active-phase").read_text(encoding="utf-8")
    assert "phase: 1\n" in text
    assert "slug: fase-demo\n" in text


def test_write_writes_active_phase(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    code, _out, err = _run(
        [
            "write",
            "--slug",
            "fase-write",
            "--phase",
            "2",
            "--root",
            str(root),
            "--contract",
            str(CONTRACT),
            "--decisoes",
            "uma",
            "--pendencias",
            "nenhuma",
            "--arquivos",
            "a.py",
            "--proximo",
            "seguir",
        ]
    )
    assert code == 0, err
    text = (root / ".harness" / "context" / "active-phase").read_text(encoding="utf-8")
    assert "phase: 2\n" in text
    assert "slug: fase-write\n" in text


def test_clear_phase_removes_file_and_is_idempotent(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    from config.context_builder.handoff import write_handoff

    write_handoff(
        root=root,
        slug="fase-demo",
        phase=0,
        decisoes="anterior",
        pendencias="nenhuma",
        arquivos="a.py",
        proximo="seguir",
    )
    assert (
        _run(
            [
                "render",
                "--slug",
                "fase-demo",
                "--phase",
                "1",
                "--root",
                str(root),
                "--contract",
                str(CONTRACT),
            ]
        )[0]
        == 0
    )
    active = root / ".harness" / "context" / "active-phase"
    assert active.is_file()
    code, out, err = _run(["clear-phase", "--root", str(root)])
    assert code == 0, err
    assert "clear-phase" in out
    assert not active.exists()
    again, _out, err_again = _run(["clear-phase", "--root", str(root)])
    assert again == 0, err_again
