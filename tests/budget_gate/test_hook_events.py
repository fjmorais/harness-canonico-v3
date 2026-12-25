"""Task 128 — aviso, esgotado, payload e fail open."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from config.budget_gate.decision import on_prompt
from config.budget_gate.events import BudgetEvent
from config.budget_gate.session import read_session, start_session
from config.budget_gate.slug import write_active_slug
from config.fluxo_events.contract import FluxoEventsContract
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
T0 = datetime(2026, 10, 11, 12, 0, tzinfo=timezone.utc)
MARKER = "marker-nao-gravar"


def _session_turns(root: Path) -> int:
    payload = read_session(root)
    assert payload is not None
    turns = payload["turns"]
    assert isinstance(turns, int)
    return turns


def _kinds(decision: object, *, kind: str, ledger: str, metric: str) -> list[BudgetEvent]:
    events = getattr(decision, "events")
    found: list[BudgetEvent] = []
    for event in events:
        if not isinstance(event, BudgetEvent):
            continue
        if event.kind == kind and event.ledger == ledger and event.metric == metric:
            found.append(event)
    return found


def test_soft_warning_emitted_once(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    start_session(root, T0)
    write_active_slug("alpha", root=root, now=T0)
    for _ in range(255):
        step = on_prompt(root, now=T0, projetos_root=tmp_path / "projetos")
        assert step.allow is True
        assert _kinds(step, kind="budget_warning", ledger="session", metric="turns") == []
    crossed = on_prompt(root, now=T0, projetos_root=tmp_path / "projetos")
    warnings = _kinds(crossed, kind="budget_warning", ledger="session", metric="turns")
    assert len(warnings) == 1
    assert warnings[0].value == 256
    assert warnings[0].limit == 256
    again = on_prompt(root, now=T0, projetos_root=tmp_path / "projetos")
    assert again.allow is True
    assert _kinds(again, kind="budget_warning", ledger="session", metric="turns") == []


def test_exhausted_emitted_once_per_metric(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    start_session(root, T0 - timedelta(minutes=480))
    payload = read_session(root)
    assert payload is not None
    payload["turns"] = 320
    (root / "session.json").write_text(json.dumps(payload), encoding="utf-8")
    write_active_slug("alpha", root=root, now=T0)
    first = on_prompt(root, now=T0, projetos_root=tmp_path / "projetos")
    assert first.allow is False
    assert first.action == "ask"
    assert len(_kinds(first, kind="budget_exhausted", ledger="session", metric="turns")) == 1
    assert len(_kinds(first, kind="budget_exhausted", ledger="session", metric="minutes")) == 1
    second = on_prompt(root, now=T0, projetos_root=tmp_path / "projetos")
    assert second.allow is False
    assert second.events == ()
    assert _session_turns(root) == 320


def test_event_payload_has_no_prompt(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    projetos = tmp_path / "projetos"
    start_session(root, T0)
    write_active_slug("alpha", root=root, now=T0)
    for _ in range(256):
        on_prompt(root, now=T0, prompt=MARKER, projetos_root=projetos)
    blob = _tree_text(root) + _tree_text(projetos)
    assert MARKER not in blob
    assert "prompt" not in blob
    events = list(projetos.rglob("events.jsonl"))
    assert events
    for line in events[0].read_text(encoding="utf-8").splitlines():
        payload = json.loads(line)
        assert "prompt" not in payload
        if payload["event_type"] != "budget_warning":
            continue
        assert payload["ledger"] in {"session", "slug"}
        assert payload["metric"] in {"turns", "minutes"}
        assert isinstance(payload["value"], int)
        assert isinstance(payload["limit"], int)


def test_illegible_store_fail_open(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    root.mkdir()
    target = root / "session.json"
    target.write_text("{nao-json", encoding="utf-8")
    decision = on_prompt(root, now=T0)
    assert decision.allow is True
    assert target.read_text(encoding="utf-8") == "{nao-json"


def test_session_deny_without_slug_skips_emit(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    projetos = tmp_path / "projetos"
    start_session(root, T0)
    payload = read_session(root)
    assert payload is not None
    payload["turns"] = 320
    (root / "session.json").write_text(json.dumps(payload), encoding="utf-8")
    decision = on_prompt(root, now=T0, projetos_root=projetos)
    assert decision.allow is False
    assert decision.events == ()
    assert list(projetos.rglob("events.jsonl")) == []
    assert _session_turns(root) == 320


def test_fluxo_contract_lists_budget_events() -> None:
    contract = FluxoEventsContract.load(resolve_contract("fluxo-events.yaml"))
    assert "budget_warning" in contract.event_types
    assert "budget_exhausted" in contract.event_types


def _tree_text(root: Path) -> str:
    if not root.exists():
        return ""
    chunks: list[str] = []
    for path in root.rglob("*"):
        if path.is_file():
            chunks.append(path.read_text(encoding="utf-8"))
    return "\n".join(chunks)
