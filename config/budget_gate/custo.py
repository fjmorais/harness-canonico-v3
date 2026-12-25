"""Delta do slug na entrega. Inteiros, sem moeda."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from config.budget_gate.slug import (
    read_pointer,
    read_slug,
    slug_minutes,
    validate_slug,
    write_slug,
)


def apply_custo_estimado(
    record: dict[str, Any],
    *,
    root: Path,
    now: datetime,
    slug: str | None = None,
) -> dict[str, Any]:
    """Grava o delta desde a entrega anterior. Sem slug, omite o campo."""
    updated = dict(record)
    updated.pop("custo_estimado", None)
    name = _selected_slug(root, slug)
    if name is None:
        return updated
    payload = read_slug(root, name)
    if payload is None:
        return updated
    current_turns = _count(payload.get("turns"), "turns")
    current_minutes = slug_minutes(payload, now)
    base_turns = _count(payload.get("last_entrega_turns", 0), "last_entrega_turns")
    base_minutes = _count(
        payload.get("last_entrega_minutes", 0),
        "last_entrega_minutes",
    )
    delta_turns = current_turns - base_turns
    delta_minutes = current_minutes - base_minutes
    if delta_turns < 0 or delta_minutes < 0:
        raise ValueError("delta de custo negativo")
    payload["last_entrega_turns"] = current_turns
    payload["last_entrega_minutes"] = current_minutes
    write_slug(root, name, payload)
    updated["custo_estimado"] = {"turns": delta_turns, "minutes": delta_minutes}
    return updated


def _selected_slug(root: Path, slug: str | None) -> str | None:
    if slug is not None:
        return validate_slug(slug)
    return read_pointer(root)


def _count(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{label} inválido")
    return value
