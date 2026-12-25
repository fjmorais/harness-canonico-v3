"""Followup e auditoria do hook de sessão. Não chama extract."""

from __future__ import annotations

import json
from pathlib import Path

from config.memory_gate.session_hook import on_session_end, on_stop


def test_second_stop_same_conversation_does_not_ask(tmp_path: Path) -> None:
    first = on_stop(root=tmp_path, conversation_id="conv-1", slug="demo")
    second = on_stop(root=tmp_path, conversation_id="conv-1", slug="demo")
    assert first is not None
    assert "--funcionou" in first
    assert "--falhou" in first
    assert "--nao-repetir" in first
    assert "<o que funcionou>" in first
    assert second is None


def test_session_end_without_stamp_writes_pending(tmp_path: Path) -> None:
    wrote = on_session_end(
        root=tmp_path,
        conversation_id="conv-2",
        slug="demo",
        reason="completed",
    )
    assert wrote is True
    path = tmp_path / ".harness" / "memory" / "hook-state" / "pending.jsonl"
    line = json.loads(path.read_text(encoding="utf-8").strip())
    assert line == {
        "slug": "demo",
        "conversation_id": "conv-2",
        "reason": "completed",
    }
    assert "funcionou" not in line


def test_session_end_with_stamp_does_not_duplicate(tmp_path: Path) -> None:
    assert on_stop(root=tmp_path, conversation_id="conv-3", slug="demo")
    wrote = on_session_end(
        root=tmp_path,
        conversation_id="conv-3",
        slug="demo",
        reason="completed",
    )
    assert wrote is False
    pending = tmp_path / ".harness" / "memory" / "hook-state" / "pending.jsonl"
    assert not pending.exists()
