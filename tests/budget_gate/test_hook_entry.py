"""Entrada do hook: exit 2 só na recusa; falha do engine sai 0."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path

import pytest

from config.budget_gate.hook_entry import main
from config.budget_gate.session import read_session, start_session
from config.budget_gate.slug import read_slug, write_active_slug, write_slug

MARKER = "marker-nao-gravar"
NOW = datetime(2026, 10, 11, 15, 0, tzinfo=timezone.utc)


def test_exhausted_prompt_exits_2_without_storing_stdin(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(tmp_path)
    root = Path(".harness/budget")
    start_session(root, NOW)
    payload = read_session(root)
    assert payload is not None
    payload["turns"] = 320
    (root / "session.json").write_text(json.dumps(payload), encoding="utf-8")
    monkeypatch.setattr("sys.stdin", StringIO(MARKER))
    code = main(["prompt"])
    captured = capsys.readouterr()
    assert code == 0
    body = json.loads(captured.out)
    assert body["permission"] == "ask"
    assert "seguir" in body["user_message"].lower()
    assert "parar" in body["user_message"].lower()
    assert "token" not in captured.out.lower()
    assert MARKER not in captured.err
    assert MARKER not in captured.out
    saved_text = (root / "session.json").read_text(encoding="utf-8")
    assert MARKER not in saved_text
    saved = json.loads(saved_text)
    assert isinstance(saved.get("last_activity_at"), str)


def test_slug_only_deny_records_activity_and_exits_2(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(tmp_path)
    root = Path(".harness/budget")
    start_session(root, NOW)
    write_active_slug("alpha", root=root, now=NOW)
    payload = read_slug(root, "alpha")
    assert payload is not None
    payload["turns"] = 560
    payload["slice_started_at"] = None
    write_slug(root, "alpha", payload)
    monkeypatch.setattr("sys.stdin", StringIO(MARKER))
    monkeypatch.setattr(
        "config.budget_gate.decision.publish_events",
        lambda pending, **_kwargs: tuple(pending),
    )
    assert main(["prompt"]) == 0
    saved = read_session(root)
    assert saved is not None
    assert saved["turns"] == 0
    assert isinstance(saved.get("last_activity_at"), str)
    slug = read_slug(root, "alpha")
    assert slug is not None
    assert slug["turns"] == 560


def test_session_boundaries_exit_0(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    root = Path(".harness/budget")
    start_session(root, NOW)
    write_active_slug("alpha", root=root, now=NOW)
    payload = read_session(root)
    assert payload is not None
    payload["turns"] = 4
    (root / "session.json").write_text(json.dumps(payload), encoding="utf-8")
    assert main(["session-end"]) == 0
    closed = read_slug(root, "alpha")
    assert closed is not None
    assert closed["slice_started_at"] is None
    assert main(["session-start"]) == 0
    reset = read_session(root)
    assert reset is not None
    assert reset["turns"] == 0


def test_unknown_command_and_engine_error_exit_0(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(tmp_path)
    assert main(["desconhecido"]) == 0

    def _boom(*_args: object, **_kwargs: object) -> object:
        raise RuntimeError("engine")

    monkeypatch.setattr("config.budget_gate.hook_entry.on_prompt", _boom)
    monkeypatch.setattr("sys.stdin", StringIO(MARKER))
    assert main(["prompt"]) == 0


def test_simulated_stop_exits_2_without_increment(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(tmp_path)
    root = Path(".harness/budget")
    start_session(root, NOW)
    payload = read_session(root)
    assert payload is not None
    payload["turns"] = 320
    (root / "session.json").write_text(json.dumps(payload), encoding="utf-8")
    monkeypatch.setattr("sys.stdin", StringIO(MARKER))
    assert main(["prompt", "--stop"]) == 2
    saved = json.loads((root / "session.json").read_text(encoding="utf-8"))
    assert saved["turns"] == 320
    assert not (root / "allow-once").exists()
