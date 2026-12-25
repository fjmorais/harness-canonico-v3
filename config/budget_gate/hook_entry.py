"""Entrada dos hooks de sessão e de prompt. Não é verbo da CLI pública."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from config.budget_gate.clock import parse_instant
from config.budget_gate.decision import on_prompt
from config.budget_gate.overrun import ACTION_ASK
from config.budget_gate.session import read_session, start_session
from config.budget_gate.slug import close_active_slice, read_pointer, write_active_slug
from config.budget_gate.store import IllegibleStore

ASK_PAYLOAD = {
    "permission": "ask",
    "user_message": (
        "O teto de turns ou de minutos foi atingido. "
        "Seguir deixa este prompt passar uma vez, sem mudar o teto. "
        "Parar recusa este prompt."
    ),
    "agent_message": (
        "Orçamento no teto. Seguir: python -m config.budget_gate allow-once "
        "grava uma passagem e o próximo prompt no teto soma uma vez. "
        "Parar recusa este prompt e não soma."
    ),
}

DEFAULT_ROOT = Path(".harness/budget")


def main(argv: list[str] | None = None) -> int:
    """``session-start``, ``session-end`` ou ``prompt``. Falha do engine sai 0."""
    args = list(sys.argv[1:] if argv is None else argv)
    command = args[0] if args else ""
    try:
        if command == "session-start":
            _session_start()
            return 0
        if command == "session-end":
            close_active_slice()
            return 0
        if command == "prompt":
            _discard_stdin()
            stop = "--stop" in args[1:]
            decision = on_prompt(
                DEFAULT_ROOT,
                now=datetime.now(timezone.utc),
                stop=stop,
            )
            if decision.action == ACTION_ASK:
                print(json.dumps(ASK_PAYLOAD, ensure_ascii=False))
                return 0
            if decision.allow:
                return 0
            print("budget-gate: orçamento esgotado", file=sys.stderr)
            return 2
    except Exception:
        print("budget-gate: engine falhou; prompt permitido", file=sys.stderr)
        return 0
    print("budget-gate: comando de hook desconhecido; fail open", file=sys.stderr)
    return 0


def _session_start() -> None:
    now = datetime.now(timezone.utc)
    close_active_slice(DEFAULT_ROOT, now=_previous_activity(now))
    pointer = read_pointer(DEFAULT_ROOT)
    start_session(DEFAULT_ROOT, now)
    if pointer:
        write_active_slug(pointer, root=DEFAULT_ROOT, now=now)


def _previous_activity(now: datetime) -> datetime:
    try:
        payload = read_session(DEFAULT_ROOT)
    except IllegibleStore:
        return now
    if payload is None:
        return now
    raw = payload.get("last_activity_at")
    if not isinstance(raw, str):
        return now
    try:
        return parse_instant(raw)
    except ValueError:
        return now


def _discard_stdin() -> None:
    """Consome o JSON do hook e não guarda o texto."""
    stream = sys.stdin
    if stream is None:
        return
    isatty = getattr(stream, "isatty", None)
    if callable(isatty) and isatty():
        return
    try:
        stream.read()
    except OSError:
        return


if __name__ == "__main__":
    raise SystemExit(main())
