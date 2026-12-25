"""CLI ``python -m config.budget_gate check|status|allow-once``."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

from config.contract_path import resolve_contract
from config.budget_gate.allow_once import write_stamp
from config.budget_gate.contract import BudgetGateContract
from config.budget_gate.paths import budget_root
from config.budget_gate.session import read_session, session_minutes
from config.budget_gate.slug import read_pointer, read_slug, slug_minutes, validate_slug
from config.budget_gate.store import IllegibleStore

DEFAULT_CONTRACT = resolve_contract("budget-gate.yaml")


def main(argv: list[str] | None = None) -> int:
    """``check`` sai 1 se já estourou. ``status`` imprime e sai 0."""
    parser = argparse.ArgumentParser(
        prog="python -m config.budget_gate",
        description=(
            "Contador local de sessão e de slug. "
            "check e status só leem. allow-once grava uma passagem. "
            "Sem reset nem activate."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("check", "Sai 1 se a sessão ou o slug lido já estourou. Sai 0 abaixo."),
        ("status", "Imprime os contadores. Sai 0 e não altera o ledger."),
    ):
        command = sub.add_parser(name, help=help_text)
        command.add_argument("--root", type=Path, default=None)
        command.add_argument("--contract", type=Path, default=DEFAULT_CONTRACT)
        command.add_argument(
            "--slug",
            default=None,
            help="Opcional. Não cria arquivo e não grava o ponteiro.",
        )
    grant = sub.add_parser(
        "allow-once",
        help="Grava o carimbo de uma passagem. Não altera os tetos.",
    )
    grant.add_argument("--root", type=Path, default=None)

    args = parser.parse_args(argv)
    now = datetime.now(timezone.utc)
    root = budget_root(args.root)
    if args.command == "allow-once":
        try:
            write_stamp(root, granted_at=now)
        except OSError as exc:
            print(f"budget-gate: carimbo não gravado ({exc})", file=sys.stderr)
            return 1
        return 0
    try:
        contract = BudgetGateContract.load(args.contract)
        view = _read_view(root, now=now, contract=contract, slug=args.slug)
    except (OSError, UnicodeError, ValueError, IllegibleStore) as exc:
        print(f"budget-gate: leitura falhou ({exc})", file=sys.stderr)
        if args.command == "status":
            print("status unread")
            return 0
        return 0
    if args.command == "status":
        print(_format_status(view))
        return 0
    if view.hard:
        return 1
    return 0


class _View:
    def __init__(
        self,
        *,
        session_turns: int,
        session_minutes: int,
        hard: bool,
        slug_name: str | None,
        slug_turns: int | None,
        slug_minutes_value: int | None,
    ) -> None:
        self.session_turns = session_turns
        self.session_minutes = session_minutes
        self.hard = hard
        self.slug_name = slug_name
        self.slug_turns = slug_turns
        self.slug_minutes_value = slug_minutes_value


def _read_view(
    root: Path,
    *,
    now: datetime,
    contract: BudgetGateContract,
    slug: str | None,
) -> _View:
    payload = read_session(root)
    if payload is None:
        session_turns = 0
        session_clock = 0
        session_hard = False
    else:
        session_turns = _count(payload.get("turns"), "turns")
        session_clock = session_minutes(payload, now)
        session_hard = (
            session_turns >= contract.session.max_turns
            or session_clock >= contract.session.max_minutes
        )
    selected = validate_slug(slug) if slug else read_pointer(root)
    slug_turns: int | None = None
    slug_clock: int | None = None
    slug_hard = False
    if selected is not None:
        ledger = read_slug(root, selected)
        if ledger is not None:
            slug_turns = _count(ledger.get("turns"), "turns")
            slug_clock = slug_minutes(ledger, now)
            slug_hard = (
                slug_turns >= contract.slug.max_turns
                or slug_clock >= contract.slug.max_minutes
            )
    return _View(
        session_turns=session_turns,
        session_minutes=session_clock,
        hard=session_hard or slug_hard,
        slug_name=selected,
        slug_turns=slug_turns,
        slug_minutes_value=slug_clock,
    )


def _count(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{label} inválido")
    return value


def _format_status(view: _View) -> str:
    lines = [f"session turns={view.session_turns} minutes={view.session_minutes}"]
    if view.slug_name is None:
        return lines[0]
    if view.slug_turns is None or view.slug_minutes_value is None:
        lines.append(f"slug {view.slug_name} absent")
    else:
        lines.append(
            f"slug {view.slug_name} turns={view.slug_turns} "
            f"minutes={view.slug_minutes_value}"
        )
    return "\n".join(lines)
