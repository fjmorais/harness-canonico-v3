"""Task 149 — committed pula, pending pergunta, rerun e skip humano."""

from __future__ import annotations

from pathlib import Path

from tests.reliability_gate.support import (
    RAW_COMMAND,
    effect_args,
    json_stdout,
    ledger_lines,
    run_cli,
)


def test_committed_returns_skip(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    opened = run_cli("check", *effect_args(ledger))
    assert opened.returncode == 0
    recorded = run_cli(
        "record",
        "--status",
        "committed",
        *effect_args(ledger),
    )
    assert recorded.returncode == 0
    proc = run_cli("check", *effect_args(ledger))
    assert proc.returncode == 0
    assert json_stdout(proc.stdout) == {"ok": True, "action": "skip"}
    assert RAW_COMMAND not in proc.stdout
    assert RAW_COMMAND not in proc.stderr


def test_pending_returns_ask(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    opened = run_cli("check", *effect_args(ledger))
    assert opened.returncode == 0
    proc = run_cli("check", *effect_args(ledger))
    assert proc.returncode == 2
    assert json_stdout(proc.stdout) == {
        "ok": False,
        "action": "ask",
        "reason": "pending",
    }
    assert RAW_COMMAND not in proc.stdout
    assert RAW_COMMAND not in proc.stderr


def test_rerun_clears_then_run(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    assert run_cli("check", *effect_args(ledger)).returncode == 0
    before = ledger.read_text(encoding="utf-8")
    proc = run_cli("rerun", *effect_args(ledger))
    assert proc.returncode == 0
    after = ledger.read_text(encoding="utf-8")
    assert before in after
    assert len(after) > len(before)
    assert ledger_lines(ledger)[-1]["status"] == "cleared"
    assert RAW_COMMAND not in after
    nxt = run_cli("check", *effect_args(ledger))
    assert nxt.returncode == 0
    assert json_stdout(nxt.stdout) == {"ok": True, "action": "run"}


def test_skip_marks_committed(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    proc = run_cli("skip", *effect_args(ledger))
    assert proc.returncode == 0
    assert json_stdout(proc.stdout) == {"ok": True, "action": "skip"}
    text = ledger.read_text(encoding="utf-8")
    assert RAW_COMMAND not in text
    assert ledger_lines(ledger)[-1]["status"] == "committed"
    nxt = run_cli("check", *effect_args(ledger))
    assert nxt.returncode == 0
    assert json_stdout(nxt.stdout) == {"ok": True, "action": "skip"}


def test_nonzero_stays_pending(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    assert run_cli("check", *effect_args(ledger)).returncode == 0
    assert ledger_lines(ledger)[-1]["status"] == "pending"
    proc = run_cli("check", *effect_args(ledger))
    assert proc.returncode == 2
    assert json_stdout(proc.stdout)["reason"] == "pending"
    assert ledger_lines(ledger)[-1]["status"] == "pending"
    assert RAW_COMMAND not in ledger.read_text(encoding="utf-8")
