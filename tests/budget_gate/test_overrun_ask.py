"""Estouro pergunta. Carimbo deixa passar uma vez e não muda o teto."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from config.budget_gate.allow_once import stamp_present, write_stamp
from config.budget_gate.contract import BudgetGateContract
from config.budget_gate.decision import on_prompt
from config.budget_gate.overrun import decide_overrun
from config.budget_gate.session import read_session, start_session
from config.budget_gate.slug import read_slug, write_active_slug
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
T0 = datetime(2026, 10, 14, 12, 0, tzinfo=timezone.utc)
YAML = resolve_contract("budget-gate.yaml")


def test_pure_overrun_asks_without_stamp_and_allows_once_with_stamp() -> None:
    assert decide_overrun(over=False, stamp_present=False, stop=False) == "allow"
    assert decide_overrun(over=False, stamp_present=True, stop=True) == "allow"
    assert decide_overrun(over=True, stamp_present=False, stop=False) == "ask"
    assert decide_overrun(over=True, stamp_present=True, stop=False) == "allow"
    assert decide_overrun(over=True, stamp_present=True, stop=True) == "stop"


def test_below_ceiling_increments(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    start_session(root, T0)
    decision = on_prompt(root, now=T0)
    assert decision.allow is True
    assert decision.action == "allow"
    session = read_session(root)
    assert session is not None
    assert session["turns"] == 1


def test_at_ceiling_without_stamp_asks_and_does_not_increment(tmp_path: Path) -> None:
    root = _session_at_turns(tmp_path, 320)
    before = YAML.read_text(encoding="utf-8")
    decision = on_prompt(root, now=T0)
    assert decision.action == "ask"
    assert decision.allow is False
    session = read_session(root)
    assert session is not None
    assert session["turns"] == 320
    assert stamp_present(root) is False
    assert YAML.read_text(encoding="utf-8") == before
    loaded = BudgetGateContract.load(YAML)
    assert loaded.session.max_turns == 320
    assert loaded.session.max_minutes == 480
    assert loaded.slug.max_turns == 560
    assert loaded.slug.max_minutes == 960


def test_stamp_allows_once_then_next_overrun_asks(tmp_path: Path) -> None:
    root = _session_at_turns(tmp_path, 320)
    write_stamp(root, granted_at=T0)
    granted = on_prompt(root, now=T0)
    assert granted.allow is True
    assert granted.action == "allow"
    assert stamp_present(root) is False
    session = read_session(root)
    assert session is not None
    assert session["turns"] == 321
    again = on_prompt(root, now=T0)
    assert again.action == "ask"
    assert again.allow is False
    session = read_session(root)
    assert session is not None
    assert session["turns"] == 321
    loaded = BudgetGateContract.load(YAML)
    assert loaded.session.max_turns == 320
    assert loaded.slug.max_minutes == 960


def test_minutes_at_ceiling_follow_the_same_rule(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    start_session(root, T0 - timedelta(minutes=480))
    asked = on_prompt(root, now=T0)
    assert asked.action == "ask"
    session = read_session(root)
    assert session is not None
    assert session["turns"] == 0
    write_stamp(root, granted_at=T0)
    granted = on_prompt(root, now=T0)
    assert granted.allow is True
    assert stamp_present(root) is False
    session = read_session(root)
    assert session is not None
    assert session["turns"] == 1
    follow = on_prompt(root, now=T0)
    assert follow.action == "ask"
    session = read_session(root)
    assert session is not None
    assert session["turns"] == 1


def test_slug_minutes_at_ceiling_ask_without_stamp(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    start_session(root, T0)
    write_active_slug("alpha", root=root, now=T0 - timedelta(minutes=960))
    decision = on_prompt(root, now=T0, projetos_root=tmp_path / "projetos")
    assert decision.action == "ask"
    session = read_session(root)
    assert session is not None
    assert session["turns"] == 0
    slug = read_slug(root, "alpha")
    assert slug is not None
    assert slug["turns"] == 0


def test_second_allow_once_replaces_stamp(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    first = T0
    second = T0 + timedelta(minutes=5)
    write_stamp(root, granted_at=first)
    write_stamp(root, granted_at=second)
    raw = json.loads((root / "allow-once").read_text(encoding="utf-8"))
    assert set(raw) == {"granted_at"}
    assert raw["granted_at"] == second.isoformat()
    cli_root = tmp_path / "cli"
    code = _allow_once(cli_root)
    assert code == 0
    again = _allow_once(cli_root)
    assert again == 0
    body = json.loads((cli_root / "allow-once").read_text(encoding="utf-8"))
    assert set(body) == {"granted_at"}
    assert isinstance(body["granted_at"], str)


def test_stop_keeps_stamp_and_ledger(tmp_path: Path) -> None:
    root = _session_at_turns(tmp_path, 320)
    write_stamp(root, granted_at=T0)
    decision = on_prompt(root, now=T0, stop=True)
    assert decision.action == "stop"
    assert decision.allow is False
    assert stamp_present(root) is True
    session = read_session(root)
    assert session is not None
    assert session["turns"] == 320


def test_new_overrun_files_do_not_name_a_token_ceiling() -> None:
    paths = (
        REPO_ROOT / "docs" / "adr" / "015-budget-overrun-ask.md",
        REPO_ROOT / "config" / "budget_gate" / "overrun.py",
        REPO_ROOT / "config" / "budget_gate" / "allow_once.py",
    )
    for path in paths:
        text = path.read_text(encoding="utf-8").lower()
        assert "teto de token" not in text
        assert "token" not in text
    assert not (REPO_ROOT / "Makefile").exists()


def _session_at_turns(tmp_path: Path, turns: int) -> Path:
    root = tmp_path / "budget"
    start_session(root, T0)
    payload = read_session(root)
    assert payload is not None
    payload["turns"] = turns
    (root / "session.json").write_text(json.dumps(payload), encoding="utf-8")
    return root


def _allow_once(root: Path) -> int:
    result = subprocess.run(
        [sys.executable, "-m", "config.budget_gate", "allow-once", "--root", str(root)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode
