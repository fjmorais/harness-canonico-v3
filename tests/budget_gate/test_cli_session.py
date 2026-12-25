"""Task 126 — CLI só leitura da sessão e a decisão do prompt."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from config.budget_gate.decision import on_prompt
from config.budget_gate.session import read_session, start_session

REPO_ROOT = Path(__file__).resolve().parents[2]
T0 = datetime(2026, 10, 11, 12, 0, tzinfo=timezone.utc)


def _run(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "config.budget_gate",
            *args,
            "--root",
            str(root),
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def _digest(root: Path) -> str:
    if not root.exists():
        return "absent"
    rows: list[str] = []
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        rows.append(f"{path.relative_to(root).as_posix()}:{digest}")
    return "\n".join(rows)


def _turns(root: Path) -> int:
    session = read_session(root)
    assert session is not None
    turns = session["turns"]
    assert isinstance(turns, int)
    return turns


def test_check_missing_session_exits_0(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    result = _run(root, "check")
    assert result.returncode == 0
    assert not (root / "session.json").exists()


def test_check_exits_1_when_session_hard(tmp_path: Path) -> None:
    now = datetime.now(timezone.utc)
    turns_root = tmp_path / "turns"
    start_session(turns_root, now)
    session = read_session(turns_root)
    assert session is not None
    session["turns"] = 320
    (turns_root / "session.json").write_text(
        json.dumps(session),
        encoding="utf-8",
    )
    before = _digest(turns_root)
    result = _run(turns_root, "check")
    assert result.returncode == 1
    assert _digest(turns_root) == before

    minutes_root = tmp_path / "minutes"
    start_session(minutes_root, now - timedelta(minutes=480))
    before_minutes = _digest(minutes_root)
    minutes = _run(minutes_root, "check")
    assert minutes.returncode == 1
    assert _turns(minutes_root) == 0
    assert _digest(minutes_root) == before_minutes


def test_status_exits_0_and_does_not_write(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    start_session(root, T0)
    session = read_session(root)
    assert session is not None
    session["turns"] = 120
    (root / "session.json").write_text(json.dumps(session), encoding="utf-8")
    before = _digest(root)
    result = _run(root, "status")
    assert result.returncode == 0
    assert result.stdout.strip()
    assert _digest(root) == before


def test_turn_at_cap_allowed_next_denied(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    start_session(root, T0)
    for _ in range(319):
        decision = on_prompt(root, now=T0)
        assert decision.allow is True
    at_cap = on_prompt(root, now=T0)
    assert at_cap.allow is True
    assert _turns(root) == 320
    denied = on_prompt(root, now=T0)
    assert denied.allow is False
    assert denied.action == "ask"
    assert _turns(root) == 320


def test_minutes_at_cap_deny_before_increment(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    start_session(root, T0 - timedelta(minutes=480))
    decision = on_prompt(root, now=T0)
    assert decision.allow is False
    assert decision.action == "ask"
    assert _turns(root) == 0
