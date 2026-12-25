"""Relógio UTC do ledger. Sem rede."""

from __future__ import annotations

from datetime import datetime, timezone


def utc_now() -> str:
    """Timestamp ISO-8601 em UTC."""
    return datetime.now(timezone.utc).isoformat()
