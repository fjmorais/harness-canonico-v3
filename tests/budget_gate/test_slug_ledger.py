"""Task 127 — ledger do slug e fechamento do trecho."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from config.budget_gate.session import start_session
from config.budget_gate.slug import (
    close_active_slice,
    read_slug,
    slug_minutes,
    write_active_slug,
    write_slug,
)
from config.budget_gate.decision import on_prompt

REPO_ROOT = Path(__file__).resolve().parents[2]
T0 = datetime(2026, 10, 11, 12, 0, tzinfo=timezone.utc)


def _run(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "config.budget_gate", *args, "--root", str(root)],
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


def _turns(root: Path, slug: str) -> int:
    payload = read_slug(root, slug)
    assert payload is not None
    turns = payload["turns"]
    assert isinstance(turns, int)
    return turns


def test_slug_counts_only_when_pointer_present(tmp_path: Path) -> None:
    quiet = tmp_path / "quiet"
    start_session(quiet, T0)
    decision = on_prompt(quiet, now=T0)
    assert decision.allow is True
    assert read_slug(quiet, "alpha") is None

    active = tmp_path / "active"
    start_session(active, T0)
    write_active_slug("alpha", root=active, now=T0)
    counted = on_prompt(active, now=T0)
    assert counted.allow is True
    assert _turns(active, "alpha") == 1


def test_slug_hard_denies_prompt_without_increment(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    start_session(root, T0)
    write_active_slug("alpha", root=root, now=T0)
    payload = read_slug(root, "alpha")
    assert payload is not None
    payload["turns"] = 560
    write_slug(root, "alpha", payload)
    decision = on_prompt(root, now=T0, projetos_root=tmp_path / "projetos")
    assert decision.allow is False
    assert decision.action == "ask"
    assert _turns(root, "alpha") == 560
    session = root / "session.json"
    saved = json.loads(session.read_text(encoding="utf-8"))
    assert saved["turns"] == 0


def test_second_slice_adds_to_closed_minutes(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    write_active_slug("alpha", root=root, now=T0)
    payload = read_slug(root, "alpha")
    assert payload is not None
    payload["turns"] = 3
    payload["minutes"] = 20
    payload["slice_started_at"] = T0.isoformat()
    write_slug(root, "alpha", payload)
    close_active_slice(root, now=T0 + timedelta(minutes=10))
    closed = read_slug(root, "alpha")
    assert closed is not None
    assert closed["minutes"] == 30
    write_active_slug("alpha", root=root, now=T0 + timedelta(minutes=50))
    close_active_slice(root, now=T0 + timedelta(minutes=55))
    reopened = read_slug(root, "alpha")
    assert reopened is not None
    assert reopened["minutes"] == 35
    assert reopened["turns"] == 3


def test_close_slice_freezes_minutes(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    write_active_slug("alpha", root=root, now=T0)
    close_active_slice(root, now=T0 + timedelta(minutes=10))
    payload = read_slug(root, "alpha")
    assert payload is not None
    assert payload["minutes"] == 10
    assert payload["slice_started_at"] is None
    later = T0 + timedelta(minutes=40)
    assert slug_minutes(payload, later) == 10
    assert _turns(root, "alpha") == 0


def test_slug_flag_is_read_only(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    check = _run(root, "check", "--slug", "demo")
    status = _run(root, "status", "--slug", "demo")
    assert check.returncode == 0
    assert status.returncode == 0
    assert not (root / "slugs" / "demo.json").exists()
    assert not (root / "active-slug").exists()


def test_check_exits_1_when_slug_hard(tmp_path: Path) -> None:
    turns_root = tmp_path / "turns"
    _write_closed(turns_root, "alpha", turns=560, minutes=0)
    before = _digest(turns_root)
    result = _run(turns_root, "check", "--slug", "alpha")
    assert result.returncode == 1
    assert not (turns_root / "active-slug").exists()
    assert _digest(turns_root) == before

    minutes_root = tmp_path / "minutes"
    _write_closed(minutes_root, "alpha", turns=0, minutes=960)
    before_minutes = _digest(minutes_root)
    minutes = _run(minutes_root, "check", "--slug", "alpha")
    assert minutes.returncode == 1
    assert _digest(minutes_root) == before_minutes


def _write_closed(root: Path, slug: str, *, turns: int, minutes: int) -> None:
    path = root / "slugs" / f"{slug}.json"
    path.parent.mkdir(parents=True)
    path.write_text(
        json.dumps(
            {
                "turns": turns,
                "minutes": minutes,
                "slice_started_at": None,
                "last_entrega_turns": 0,
                "last_entrega_minutes": 0,
            }
        ),
        encoding="utf-8",
    )
