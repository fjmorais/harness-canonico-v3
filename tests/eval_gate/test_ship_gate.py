"""Ship-gate: last-run temporário ou stdin. Sem suíte golden real."""

from __future__ import annotations

import json
import subprocess
import sys
from io import StringIO
from pathlib import Path

import pytest

from config.eval_gate.cli import (
    DEFAULT_LAST_RUN,
    main,
    ship_gate_command,
)
from config.eval_gate.close import append_eval_ship_continue
from config.eval_gate.ship_gate import decision_for_run

REPO_ROOT = Path(__file__).resolve().parents[2]
SHIP_AGENTS = (
    REPO_ROOT / ".claude" / "agents" / "workflow" / "harness-ship.md",
    REPO_ROOT / ".cursor" / "agents" / "workflow" / "harness-ship.md",
)
LOOP3_DOCS = (
    REPO_ROOT / "docs" / "eval-gate-cheatsheet.md",
    REPO_ROOT / "sketch" / "harness-evolution" / "plan.md",
    REPO_ROOT / "sketch" / "harness-evolution" / "passo-a-passo.md",
    REPO_ROOT / "sketch" / "harness-evolution" / "INVENTARIO-E-EVOLUCAO-HARNESS.md",
)


def _record() -> dict[str, object]:
    return {
        "issue": 14,
        "evidencias_ref": "evidencias/tasks/014.yaml",
    }


def _ship(last_run: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "config.eval_gate", "ship-gate", "--last-run", last_run],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_decision_for_run_proceeds_or_asks() -> None:
    assert decision_for_run(None) == "proceed"
    assert decision_for_run(0) == "proceed"
    assert decision_for_run(1) == "ask"
    with pytest.raises(ValueError):
        decision_for_run(2)
    with pytest.raises(ValueError):
        decision_for_run(True)


def test_ship_gate_module_does_not_read_judge_or_network() -> None:
    source = (REPO_ROOT / "config" / "eval_gate" / "ship_gate.py").read_text(
        encoding="utf-8"
    )
    assert "import socket" not in source
    assert "eval-judge" not in source
    assert "eval_judge" not in source
    assert "open(" not in source


def test_default_last_run_is_gitignored() -> None:
    assert DEFAULT_LAST_RUN == REPO_ROOT / ".harness" / "eval-gate" / "last-run.json"
    gitignore = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    assert ".harness/eval-gate/" in gitignore
    stack = (
        REPO_ROOT / ".claude/skills/install-harness/scripts/stack_map.json"
    ).read_text(encoding="utf-8")
    assert ".harness/eval-gate" not in stack


def test_ship_gate_cli_three_results(tmp_path: Path) -> None:
    missing = _ship(str(tmp_path / "ausente.json"))
    assert missing.returncode == 2
    assert json.loads(missing.stdout) == {"action": "block", "reason": "not_run"}

    stale_path = tmp_path / "stale.json"
    stale_path.write_text('{"exit": 0}\n', encoding="utf-8")
    stale = _ship(str(stale_path))
    assert stale.returncode == 2
    assert json.loads(stale.stdout) == {"action": "block", "reason": "stale"}

    red_path = tmp_path / "red.json"
    red_path.write_text('{"exit": 1}\n', encoding="utf-8")
    red = _ship(str(red_path))
    assert red.returncode == 2
    assert json.loads(red.stdout) == {"action": "block", "reason": "stale"}
    assert "diff" not in red.stderr
    assert "veredito" not in red.stderr


def test_ship_gate_reads_stdin_without_golden(
    capsys: pytest.CaptureFixture[str],
) -> None:
    code = ship_gate_command("-", StringIO('{"exit": 1}\n'))
    assert code == 2
    assert json.loads(capsys.readouterr().out) == {
        "action": "block",
        "reason": "stale",
    }


def test_ship_gate_stdin_via_main(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(sys, "stdin", StringIO(""))
    code = main(["ship-gate", "--last-run", "-"])
    assert code == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "last-run" in captured.err


def test_continue_appends_and_stop_does_not(tmp_path: Path) -> None:
    path = tmp_path / "entregas.jsonl"
    append_eval_ship_continue(path, _record(), asked=True, decision="stop")
    assert not path.exists()

    append_eval_ship_continue(path, _record(), asked=True, decision="continue")
    line = json.loads(path.read_text(encoding="utf-8").strip())
    assert line["eval_ship"] == {"decision": "continue"}

    with pytest.raises(ValueError):
        append_eval_ship_continue(
            path,
            _record(),
            asked=False,
            decision="continue",
        )
    assert path.read_text(encoding="utf-8").count("\n") == 1


def test_evidence_check_source_ignores_eval_ship() -> None:
    source = (REPO_ROOT / "config" / "evidence_gate" / "check.py").read_text(
        encoding="utf-8"
    )
    assert "eval_ship" not in source
    judge = (REPO_ROOT / ".claude/agents/workflow/eval-judge.md").read_text(
        encoding="utf-8"
    )
    assert "não bloqueia o ship" in judge.lower()


def test_adr_014_and_harness_ship_options() -> None:
    adr08 = (REPO_ROOT / "docs/adr/008-kernel-eval-gate.md").read_text(encoding="utf-8")
    adr14 = (REPO_ROOT / "docs/adr/014-eval-ship-ask.md").read_text(encoding="utf-8")
    index = (REPO_ROOT / "docs/adr/README.md").read_text(encoding="utf-8")
    assert "run exit 1 no ship pede humano" in adr08
    assert "014-eval-ship-ask.md" in adr08
    assert "014-eval-ship-ask.md" in index
    assert "not_run" in adr14
    assert "fail-soft" in adr14.lower()

    claude = SHIP_AGENTS[0].read_text(encoding="utf-8")
    cursor = SHIP_AGENTS[1].read_text(encoding="utf-8")
    assert claude == cursor
    start = claude.index("**Eval no ship**")
    end = claude.index("- Leia `docs/adr/`", start)
    step = claude[start:end]
    assert "Seguir" in step
    assert "Encerrar" in step
    assert "git merge" not in step
    assert "eval-judge" in step


def test_loop3_docs_keep_judge_and_make_caveat() -> None:
    for path in LOOP3_DOCS:
        text = path.read_text(encoding="utf-8").lower()
        assert "exit 1" in text
        assert "make test" in text
        assert "fail-soft" in text or "veredito" in text
