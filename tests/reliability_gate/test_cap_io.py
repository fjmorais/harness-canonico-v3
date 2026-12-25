"""Task 151 — teto sem rotação e ledger ilegível fail closed."""

from __future__ import annotations

import json
from pathlib import Path

from tests.reliability_gate.support import (
    CONTRACT_PATH,
    RAW_COMMAND,
    effect_args,
    json_stdout,
    run_cli,
)

CAP_BYTES = 2097152


def _fill_committed(path: Path) -> None:
    marker = {
        "command_hash": "cc",
        "kind": "effect",
        "pattern_id": "ask.shell.keep",
        "prompt_hash": "aa",
        "recorded_at": "2026-10-14T00:00:00+00:00",
        "status": "committed",
        "task_line_hash": "bb",
    }
    lo = 0
    hi = CAP_BYTES
    chosen = ""
    while lo <= hi:
        mid = (lo + hi) // 2
        body = dict(marker)
        body["pad"] = "x" * mid
        encoded = json.dumps(body, ensure_ascii=True, sort_keys=True) + "\n"
        size = len(encoded.encode("utf-8"))
        if size >= CAP_BYTES:
            chosen = encoded
            hi = mid - 1
        else:
            lo = mid + 1
    if not chosen:
        raise AssertionError("padding did not reach the cap")
    path.write_text(chosen, encoding="utf-8")


def test_over_cap_returns_ask(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    _fill_committed(ledger)
    proc = run_cli("check", *effect_args(ledger))
    assert proc.returncode == 2
    assert json_stdout(proc.stdout) == {
        "ok": False,
        "action": "ask",
        "reason": "cap",
    }
    assert RAW_COMMAND not in proc.stdout
    assert RAW_COMMAND not in proc.stderr


def test_over_cap_does_not_rotate(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    _fill_committed(ledger)
    before = ledger.read_bytes()
    proc = run_cli("check", *effect_args(ledger))
    assert proc.returncode == 2
    assert ledger.read_bytes() == before
    kept = json.loads(before.decode("utf-8"))
    assert kept["status"] == "committed"


def test_unreadable_ledger_fail_closed(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    ledger.write_text("{not-json\n", encoding="utf-8")
    proc = run_cli("check", *effect_args(ledger))
    assert proc.returncode == 2
    assert json_stdout(proc.stdout)["reason"] == "io"
    assert RAW_COMMAND not in proc.stdout
    assert ledger.read_text(encoding="utf-8") == "{not-json\n"


def test_undecodable_ledger_fail_closed(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    ledger.write_bytes(b"\xff\xfe not utf-8\n")
    proc = run_cli("check", *effect_args(ledger))
    assert proc.returncode == 2
    assert json_stdout(proc.stdout)["reason"] == "io"
    assert RAW_COMMAND not in proc.stdout
    assert RAW_COMMAND not in proc.stderr


def test_missing_file_is_first_run(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_DEMO.jsonl"
    assert not ledger.exists()
    proc = run_cli("check", *effect_args(ledger, command=RAW_COMMAND))
    assert proc.returncode == 0
    assert json_stdout(proc.stdout) == {"ok": True, "action": "run"}
    assert CONTRACT_PATH.is_file()
