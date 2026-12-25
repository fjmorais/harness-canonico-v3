"""Evento de orçamento não reposiciona a fase ativa do live."""

from __future__ import annotations

from config.fluxo_events.render import derive_active_state


def test_budget_event_keeps_previous_phase() -> None:
    events = [
        {
            "event_type": "agent_enter",
            "phase": 3,
            "agent": "harness-build",
            "slug": "alpha",
        },
        {
            "event_type": "budget_warning",
            "phase": 0,
            "agent": "budget-gate",
            "slug": "alpha",
            "ledger": "session",
            "metric": "turns",
            "value": 12,
            "limit": 12,
        },
    ]
    active = derive_active_state(events)
    assert active.phase == 3
    assert active.agent == "harness-build"


def test_budget_exhausted_does_not_invent_phase_zero() -> None:
    events = [
        {
            "event_type": "budget_exhausted",
            "phase": 0,
            "agent": "budget-gate",
            "ledger": "session",
            "metric": "minutes",
            "value": 90,
            "limit": 90,
        }
    ]
    active = derive_active_state(events)
    assert active.phase is None
    assert active.agent is None
