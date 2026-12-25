"""Carimbo de uma passagem no teto. Só ``granted_at``. Sem texto de prompt."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from config.budget_gate.clock import as_utc
from config.budget_gate.paths import allow_once_path
from config.budget_gate.store import IllegibleStore, read_object, write_object


def stamp_present(root: Path) -> bool:
    """``True`` se o carimbo existe e só traz ``granted_at``."""
    path = allow_once_path(root)
    payload = read_object(path)
    if payload is None:
        return False
    granted_at = payload.get("granted_at")
    if not isinstance(granted_at, str) or not granted_at.strip():
        raise IllegibleStore(str(path))
    if set(payload) != {"granted_at"}:
        raise IllegibleStore(str(path))
    return True


def write_stamp(root: Path, *, granted_at: datetime) -> None:
    """Substitui o carimbo. Uma segunda escrita não acumula passagem."""
    write_object(
        allow_once_path(root),
        {"granted_at": as_utc(granted_at).isoformat()},
    )


def consume_stamp(root: Path) -> None:
    """Apaga o carimbo depois que a passagem foi concedida."""
    allow_once_path(root).unlink()
