"""Ledger da sessão. O minuto é o relógio cheio desde ``started_at``."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from config.budget_gate.clock import elapsed_minutes, parse_instant
from config.budget_gate.paths import session_path
from config.budget_gate.store import read_object, write_object


def fresh_marks() -> dict[str, dict[str, bool]]:
    return {
        "warning": {"turns": False, "minutes": False},
        "exhausted": {"turns": False, "minutes": False},
    }


def start_session(root: Path, now: datetime) -> None:
    """Substitui ``session.json`` por uma sessão zerada."""
    payload = {
        "started_at": now.isoformat(),
        "turns": 0,
        "emitted": fresh_marks(),
    }
    write_object(session_path(root), payload)


def read_session(root: Path) -> dict[str, Any] | None:
    """Lê a sessão. Arquivo ausente devolve ``None`` e não cria diretório."""
    return read_object(session_path(root))


def write_session(root: Path, payload: dict[str, Any]) -> None:
    write_object(session_path(root), payload)


def session_minutes(payload: dict[str, Any], now: datetime) -> int:
    return elapsed_minutes(parse_instant(payload.get("started_at")), now)
