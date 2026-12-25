"""Eventos de orçamento. Uma vez por ledger e por métrica. Sem texto de prompt."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from config.budget_gate.contract import LedgerLimits
from config.budget_gate.session import fresh_marks

_KIND = {"warning": "budget_warning", "exhausted": "budget_exhausted"}


@dataclass(frozen=True, slots=True)
class BudgetEvent:
    """Payload observável: ledger, métrica, valor e limite."""

    kind: str
    ledger: str
    metric: str
    value: int
    limit: int


def mark_crossings(
    payload: dict[str, Any],
    *,
    ledger: str,
    turns: int,
    minutes: int,
    limits: LedgerLimits,
    hard: bool,
) -> list[BudgetEvent]:
    """Marca o cruzamento no ledger e devolve os eventos ainda não emitidos."""
    marks = _marks(payload)
    if hard:
        found: list[BudgetEvent] = []
        if turns >= limits.max_turns:
            found.extend(
                _once(marks, "exhausted", ledger, "turns", turns, limits.max_turns)
            )
        if minutes >= limits.max_minutes:
            found.extend(
                _once(
                    marks,
                    "exhausted",
                    ledger,
                    "minutes",
                    minutes,
                    limits.max_minutes,
                )
            )
        return found
    found = []
    if turns >= limits.soft_turns:
        found.extend(_once(marks, "warning", ledger, "turns", turns, limits.soft_turns))
    if minutes >= limits.soft_minutes:
        found.extend(
            _once(marks, "warning", ledger, "minutes", minutes, limits.soft_minutes)
        )
    return found


def publish_events(
    events: list[BudgetEvent],
    *,
    slug: str | None,
    projetos_root: Path | None,
) -> tuple[BudgetEvent, ...]:
    """Grava no fluxo do slug ativo. Sem ponteiro, o emit fica de fora."""
    if not events:
        return ()
    if not slug:
        print("budget-gate: sem active-slug; emit omitido", file=sys.stderr)
        return ()
    from config.fluxo_events.emit import emit_event

    for event in events:
        emit_event(
            slug=slug,
            event_type=event.kind,
            agent="budget-gate",
            phase=0,
            extra={
                "ledger": event.ledger,
                "metric": event.metric,
                "value": event.value,
                "limit": event.limit,
            },
            projetos_root=projetos_root,
            auto_render=False,
        )
    return tuple(events)


def _marks(payload: dict[str, Any]) -> dict[str, Any]:
    raw = payload.get("emitted")
    if not isinstance(raw, dict):
        raw = fresh_marks()
        payload["emitted"] = raw
    for bucket in ("warning", "exhausted"):
        current = raw.get(bucket)
        if not isinstance(current, dict):
            raw[bucket] = {"turns": False, "minutes": False}
    return raw


def _once(
    marks: dict[str, Any],
    bucket: str,
    ledger: str,
    metric: str,
    value: int,
    limit: int,
) -> list[BudgetEvent]:
    flags = marks[bucket]
    if flags.get(metric) is True:
        return []
    flags[metric] = True
    return [
        BudgetEvent(
            kind=_KIND[bucket],
            ledger=ledger,
            metric=metric,
            value=value,
            limit=limit,
        )
    ]
