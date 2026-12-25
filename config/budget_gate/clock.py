"""Minutos inteiros a partir de instantes com fuso."""

from __future__ import annotations

from datetime import datetime, timezone


def as_utc(moment: datetime) -> datetime:
    if moment.tzinfo is None:
        return moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc)


def parse_instant(value: object) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("instante ausente")
    parsed = datetime.fromisoformat(value)
    return as_utc(parsed)


def elapsed_minutes(start: datetime, now: datetime) -> int:
    """Minutos completos entre os dois instantes. Relógio negativo conta 0."""
    delta = as_utc(now) - as_utc(start)
    seconds = delta.total_seconds()
    if seconds <= 0:
        return 0
    return int(seconds // 60)
