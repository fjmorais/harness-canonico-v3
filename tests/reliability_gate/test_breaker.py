"""Task 150 — três falhas abrem o breaker; passagem e reset fecham."""

from __future__ import annotations

from pathlib import Path

from tests.reliability_gate.support import (
    CONTRACT_PATH,
    RAW_COMMAND,
    effect_args,
    json_stdout,
    run_cli,
)


def _fail(ledger: Path, times: int) -> None:
    for _ in range(times):
        proc = run_cli("record", "--breaker", "fail", *_task_args(ledger))
        assert proc.returncode == 0
        assert RAW_COMMAND not in proc.stdout
        assert RAW_COMMAND not in proc.stderr


def _task_args(ledger: Path) -> list[str]:
    return [
        "--prompt",
        "PROMPT_DEMO.md",
        "--task-line",
        "- [ ] wipe the scratch dir",
        "--ledger",
        str(ledger),
        "--contract",
        str(CONTRACT_PATH),
    ]


def test_third_failure_opens(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    _fail(ledger, 3)
    proc = run_cli("check", *effect_args(ledger))
    assert proc.returncode == 2
    assert json_stdout(proc.stdout)["reason"] == "breaker"
    text = ledger.read_text(encoding="utf-8")
    assert RAW_COMMAND not in text
    assert "pending" not in text


def test_pass_resets_counter(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    _fail(ledger, 3)
    passed = run_cli("record", "--breaker", "pass", *_task_args(ledger))
    assert passed.returncode == 0
    proc = run_cli("check", *effect_args(ledger))
    assert proc.returncode == 0
    assert json_stdout(proc.stdout) == {"ok": True, "action": "run"}


def test_reset_closes(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    _fail(ledger, 3)
    closed = run_cli("reset", *_task_args(ledger))
    assert closed.returncode == 0
    proc = run_cli("check", *effect_args(ledger))
    assert proc.returncode == 0
    assert json_stdout(proc.stdout) == {"ok": True, "action": "run"}


def test_reread_does_not_reset(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    _fail(ledger, 3)
    first = run_cli("check", *effect_args(ledger))
    second = run_cli("check", *effect_args(ledger))
    status = run_cli("status", *_task_args(ledger))
    third = run_cli("check", *effect_args(ledger))
    for proc in (first, second, third):
        assert proc.returncode == 2
        assert json_stdout(proc.stdout)["reason"] == "breaker"
    body = json_stdout(status.stdout)
    assert body["breaker_open"] is True
    assert RAW_COMMAND not in status.stdout
