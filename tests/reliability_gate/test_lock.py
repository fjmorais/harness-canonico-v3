"""Task 152 — duas CLI da mesma chave: uma pending e a outra ask."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from tests.reliability_gate.support import (
    RAW_COMMAND,
    REPO_ROOT,
    effect_args,
    json_stdout,
    ledger_lines,
)


def _spawn(ledger: Path) -> subprocess.Popen[str]:
    return subprocess.Popen(
        [sys.executable, "-m", "config.reliability_gate", "check", *effect_args(ledger)],
        cwd=REPO_ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )


def test_second_session_sees_pending(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_RACE.jsonl"
    first = _spawn(ledger)
    second = _spawn(ledger)
    out_first, err_first = first.communicate(timeout=30)
    out_second, err_second = second.communicate(timeout=30)
    codes = sorted((first.returncode, second.returncode))
    assert codes == [0, 2]
    bodies = (json_stdout(out_first), json_stdout(out_second))
    runs = [body for body in bodies if body.get("action") == "run" and body.get("ok") is True]
    asks = [body for body in bodies if body.get("reason") == "pending"]
    assert len(runs) == 1
    assert len(asks) == 1
    assert RAW_COMMAND not in out_first + out_second + err_first + err_second
    assert ledger_lines(ledger)[-1]["status"] == "pending"


def test_race_omits_raw_command(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_RACE.jsonl"
    first = _spawn(ledger)
    second = _spawn(ledger)
    out_first, err_first = first.communicate(timeout=30)
    out_second, err_second = second.communicate(timeout=30)
    text = ledger.read_text(encoding="utf-8")
    assert RAW_COMMAND not in text
    assert RAW_COMMAND not in out_first + out_second + err_first + err_second
    for line in ledger_lines(ledger):
        assert "command" not in line
