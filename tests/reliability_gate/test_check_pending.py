"""Task 148 — ledger ausente executa; pending não guarda o comando."""

from __future__ import annotations

from pathlib import Path

from tests.reliability_gate.support import (
    RAW_COMMAND,
    effect_args,
    json_stdout,
    ledger_lines,
    run_cli,
)


def test_absent_key_returns_run(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    proc = run_cli("check", *effect_args(ledger))
    assert proc.returncode == 0
    assert json_stdout(proc.stdout) == {"ok": True, "action": "run"}
    assert RAW_COMMAND not in proc.stdout
    assert RAW_COMMAND not in proc.stderr


def test_pending_omits_raw_command(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    proc = run_cli("check", *effect_args(ledger))
    assert proc.returncode == 0
    assert RAW_COMMAND not in proc.stdout
    assert RAW_COMMAND not in proc.stderr
    text = ledger.read_text(encoding="utf-8")
    assert RAW_COMMAND not in text
    line = ledger_lines(ledger)[-1]
    assert line["status"] == "pending"
    assert line["pattern_id"] == "ask.shell.rm"
    assert "command" not in line
    for field in ("prompt_hash", "task_line_hash", "command_hash", "recorded_at"):
        value = line[field]
        assert isinstance(value, str) and value
        assert RAW_COMMAND not in value


def test_collapsed_whitespace_is_same_key(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    opened = run_cli("check", *effect_args(ledger))
    assert opened.returncode == 0
    widened = "rm  -rf   /var/sentinel-reliability-do-not-store"
    proc = run_cli("check", *effect_args(ledger, command=widened))
    assert proc.returncode == 2
    assert json_stdout(proc.stdout)["reason"] == "pending"
    assert widened not in ledger.read_text(encoding="utf-8")
