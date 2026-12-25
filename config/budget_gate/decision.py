"""Decisão do prompt. Soma só quando o prompt vai passar."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from config.contract_path import resolve_contract
from config.budget_gate.allow_once import consume_stamp, stamp_present
from config.budget_gate.contract import BudgetGateContract, LedgerLimits
from config.budget_gate.events import BudgetEvent, mark_crossings, publish_events
from config.budget_gate.overrun import ACTION_ALLOW, decide_overrun
from config.budget_gate.session import read_session, session_minutes, write_session
from config.budget_gate.slug import read_pointer, read_slug, slug_minutes, write_slug
from config.budget_gate.store import IllegibleStore

DEFAULT_CONTRACT = resolve_contract("budget-gate.yaml")


@dataclass(frozen=True, slots=True)
class PromptDecision:
    """Resultado observável de um prompt. Sem ponteiro, ``events`` fica vazio."""

    allow: bool
    events: tuple[BudgetEvent, ...] = ()
    action: str = ACTION_ALLOW


def on_prompt(
    root: Path,
    *,
    now: datetime,
    prompt: str | None = None,
    contract: BudgetGateContract | None = None,
    projetos_root: Path | None = None,
    stop: bool = False,
) -> PromptDecision:
    """Abaixo do teto soma. No teto, sem carimbo pergunta e não soma.

    Com carimbo, consome, soma uma vez e não altera o teto do contrato.
    ``prompt`` não é gravado. ``stop`` no teto recusa sem somar e sem
    consumir o carimbo. Store ilegível deixa passar e não soma.
    """
    del prompt
    try:
        loaded = contract or BudgetGateContract.load(DEFAULT_CONTRACT)
        payload = read_session(root)
    except (IllegibleStore, OSError, UnicodeError, ValueError):
        print(
            "budget-gate: store ilegível; prompt permitido sem somar",
            file=sys.stderr,
        )
        return PromptDecision(allow=True)
    if payload is None:
        print(
            "budget-gate: sessão ausente; prompt permitido sem somar",
            file=sys.stderr,
        )
        return PromptDecision(allow=True)
    try:
        pointer = read_pointer(root)
        slug_payload = read_slug(root, pointer) if pointer else None
        return _decide(
            payload,
            slug_payload,
            root,
            now=now,
            pointer=pointer,
            session_limits=loaded.session,
            slug_limits=loaded.slug,
            projetos_root=projetos_root,
            stamp_present=stamp_present(root),
            stop=stop,
        )
    except (IllegibleStore, OSError, UnicodeError, ValueError):
        print(
            "budget-gate: store ilegível; prompt permitido sem somar",
            file=sys.stderr,
        )
        return PromptDecision(allow=True)


def _decide(
    session: dict[str, Any],
    slug_payload: dict[str, Any] | None,
    root: Path,
    *,
    now: datetime,
    pointer: str | None,
    session_limits: LedgerLimits,
    slug_limits: LedgerLimits,
    projetos_root: Path | None,
    stamp_present: bool,
    stop: bool,
) -> PromptDecision:
    session_turns = _turns(session)
    session_clock = session_minutes(session, now)
    session_over = _over(session_turns, session_clock, session_limits)
    slug_turns = _turns(slug_payload) if slug_payload is not None else 0
    slug_clock = (
        slug_minutes(slug_payload, now) if slug_payload is not None else 0
    )
    slug_over = False
    if pointer is not None and slug_payload is not None:
        slug_over = _over(slug_turns, slug_clock, slug_limits)
    pending: list[BudgetEvent] = []
    over = session_over or slug_over
    action = decide_overrun(over=over, stamp_present=stamp_present, stop=stop)
    if action != ACTION_ALLOW:
        if session_over:
            pending.extend(
                mark_crossings(
                    session,
                    ledger="session",
                    turns=session_turns,
                    minutes=session_clock,
                    limits=session_limits,
                    hard=True,
                )
            )
        session["last_activity_at"] = now.isoformat()
        write_session(root, session)
        if slug_over and pointer is not None and slug_payload is not None:
            pending.extend(
                mark_crossings(
                    slug_payload,
                    ledger="slug",
                    turns=slug_turns,
                    minutes=slug_clock,
                    limits=slug_limits,
                    hard=True,
                )
            )
            write_slug(root, pointer, slug_payload)
        return PromptDecision(
            allow=False,
            action=action,
            events=publish_events(
                pending, slug=pointer, projetos_root=projetos_root
            ),
        )
    if over:
        consume_stamp(root)
    session["turns"] = session_turns + 1
    pending.extend(
        mark_crossings(
            session,
            ledger="session",
            turns=session_turns + 1,
            minutes=session_clock,
            limits=session_limits,
            hard=False,
        )
    )
    session["last_activity_at"] = now.isoformat()
    write_session(root, session)
    if pointer is not None and slug_payload is not None:
        slug_payload["turns"] = slug_turns + 1
        pending.extend(
            mark_crossings(
                slug_payload,
                ledger="slug",
                turns=slug_turns + 1,
                minutes=slug_clock,
                limits=slug_limits,
                hard=False,
            )
        )
        write_slug(root, pointer, slug_payload)
    return PromptDecision(
        allow=True,
        events=publish_events(pending, slug=pointer, projetos_root=projetos_root),
    )


def _over(turns: int, minutes: int, limits: LedgerLimits) -> bool:
    return turns >= limits.max_turns or minutes >= limits.max_minutes


def _turns(payload: dict[str, Any]) -> int:
    value = payload.get("turns")
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError("turns inválido")
    return value
