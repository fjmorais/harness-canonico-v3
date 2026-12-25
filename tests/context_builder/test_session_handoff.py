"""Sessão isolada, handoff obrigatório e histórico."""

from __future__ import annotations

import contextlib
from io import StringIO
from pathlib import Path

from config.context_builder.active_phase import (
    read_active_phase,
    resolve_for_hook,
    write_active_phase,
)
from config.context_builder.cli import main
from config.context_builder.contract import ContextBuilderContract
from config.context_builder.tool_gate import decide
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = ContextBuilderContract.load(resolve_contract("context-builder.yaml"))
CONTRACT_PATH = resolve_contract("context-builder.yaml")


def _stage_root(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    for rel in (
        ".claude/skills/grill-me/SKILL.md",
        ".claude/skills/to-prd/SKILL.md",
        ".claude/skills/harness-architect/SKILL.md",
        ".claude/skills/new-adr/SKILL.md",
    ):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# {rel}\n", encoding="utf-8")
    (root / ".claude" / "projetos").mkdir(parents=True)
    return root


def _run(argv: list[str]) -> tuple[int, str, str]:
    stdout, stderr = StringIO(), StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = main(argv)
    return code, stdout.getvalue(), stderr.getvalue()


def _write(
    root: Path, slug: str, phase: str, decisoes: str = "uma"
) -> tuple[int, str, str]:
    return _run(
        [
            "write",
            "--slug",
            slug,
            "--phase",
            phase,
            "--root",
            str(root),
            "--contract",
            str(CONTRACT_PATH),
            "--decisoes",
            decisoes,
            "--pendencias",
            "nenhuma",
            "--arquivos",
            "a.py",
            "--proximo",
            "seguir",
        ]
    )


def test_phase_two_without_handoff_exits_1(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    code, _out, err = _run(
        [
            "render",
            "--slug",
            "sem-handoff",
            "--phase",
            "2",
            "--root",
            str(root),
            "--contract",
            str(CONTRACT_PATH),
        ]
    )
    assert code == 1
    assert "handoff ausente" in err
    assert not (
        root / ".claude" / "projetos" / "sem-handoff" / "context-manifest.yaml"
    ).exists()


def test_stale_handoff_names_expected_phase(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    assert _write(root, "atrasado", "0")[0] == 0
    code, _out, err = _run(
        [
            "render",
            "--slug",
            "atrasado",
            "--phase",
            "2",
            "--root",
            str(root),
            "--contract",
            str(CONTRACT_PATH),
        ]
    )
    assert code == 1
    assert "handoff desatualizado" in err
    assert "esperada 1" in err


def test_render_confirms_previous_handoff(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    assert _write(root, "seguinte", "0")[0] == 0
    code, out, err = _run(
        [
            "render",
            "--slug",
            "seguinte",
            "--phase",
            "1",
            "--root",
            str(root),
            "--contract",
            str(CONTRACT_PATH),
        ]
    )
    assert code == 0, err
    assert "handoff lido fase 0" in out


def test_history_keeps_both_writes(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    assert _write(root, "hist", "1", "primeira")[0] == 0
    assert _write(root, "hist", "1", "segunda")[0] == 0
    current = (root / ".claude" / "projetos" / "hist" / "HANDOFF.md").read_text(
        encoding="utf-8"
    )
    history = (
        root / ".claude" / "projetos" / "hist" / "HANDOFF-HISTORICO.md"
    ).read_text(encoding="utf-8")
    assert "segunda" in current
    assert "primeira" not in current
    assert "primeira" in history
    assert "segunda" in history


def test_task_cannot_add_tool_outside_phase(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    assert _write(root, "estreito", "0")[0] == 0
    task = root / "task.md"
    task.write_text("# T\n\n## Context\n\ntools:\n  - Grep\n", encoding="utf-8")
    code, _out, err = _run(
        [
            "render",
            "--slug",
            "estreito",
            "--phase",
            "1",
            "--task",
            str(task),
            "--root",
            str(root),
            "--contract",
            str(CONTRACT_PATH),
        ]
    )
    assert code == 1
    assert "não permite" in err


def test_task_narrows_tools_used_by_gate(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    assert _write(root, "so-read", "0")[0] == 0
    task = root / "task.md"
    task.write_text("# T\n\n## Context\n\ntools:\n  - Read\n", encoding="utf-8")
    code, _out, err = _run(
        [
            "render",
            "--slug",
            "so-read",
            "--phase",
            "1",
            "--task",
            str(task),
            "--root",
            str(root),
            "--contract",
            str(CONTRACT_PATH),
        ]
    )
    assert code == 0, err
    allowed = decide(tool_name="Read", root=root, contract=CONTRACT)
    denied = decide(tool_name="Write", root=root, contract=CONTRACT)
    assert allowed.permission == "allow"
    assert denied.permission == "deny"


def test_two_sessions_do_not_share_phase(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    write_active_phase(
        root=root, phase=1, slug="demo", session_id="chat-a", tools=("Read",)
    )
    write_active_phase(
        root=root, phase=2, slug="demo", session_id="chat-b", tools=("Bash",)
    )
    first = read_active_phase(root, "chat-a")
    second = read_active_phase(root, "chat-b")
    assert first is not None and first.phase == 1
    assert second is not None and second.phase == 2
    assert (
        decide(
            tool_name="Read", root=root, contract=CONTRACT, conversation_id="chat-a"
        ).permission
        == "allow"
    )
    assert (
        decide(
            tool_name="Read", root=root, contract=CONTRACT, conversation_id="chat-b"
        ).permission
        == "deny"
    )


def test_second_chat_does_not_read_claimed_local_phase(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    write_active_phase(root=root, phase=1, slug="demo", tools=("Read",))
    assert resolve_for_hook(root, "chat-a") is not None
    assert resolve_for_hook(root, "chat-b") is None
