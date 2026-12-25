"""CLI ``python -m config.reliability_gate``. Sem rede e sem shell."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Protocol

from config.contract_path import resolve_contract
from config.reliability_gate.decide import Decision
from config.reliability_gate.paths import ledger_path_for_prompt, ledger_path_for_scope
from config.reliability_gate.service import (
    check_effect,
    mark_rerun,
    mark_skip,
    record_breaker,
    record_status,
    reset_breaker,
    task_status,
)

DEFAULT_CONTRACT = resolve_contract("reliability-gate.yaml")


class _Subparsers(Protocol):
    """O retorno de ``add_subparsers`` só precisa de ``add_parser``."""

    def add_parser(self, name: str) -> argparse.ArgumentParser:
        """Registra um verbo."""


def main(argv: list[str] | None = None) -> int:
    """Entry point. Sucesso sai 0. Parada sai 2."""
    parser = argparse.ArgumentParser(prog="python -m config.reliability_gate")
    sub = parser.add_subparsers(dest="verb", required=True)
    _add_effect_command(sub, "check")
    record = sub.add_parser("record")
    record.add_argument("--status", choices=("pending", "committed"))
    record.add_argument("--breaker", choices=("fail", "pass"))
    record.add_argument("--prompt", default="")
    record.add_argument("--task-line", default="")
    record.add_argument("--pattern-id", default="")
    record.add_argument("--command", default="")
    record.add_argument("--ledger", type=Path)
    record.add_argument("--contract", type=Path)
    _add_scope_args(record)
    _add_effect_command(sub, "skip")
    _add_effect_command(sub, "rerun")
    status = sub.add_parser("status")
    _add_task_args(status)
    reset = sub.add_parser("reset")
    _add_task_args(reset)
    args = parser.parse_args(argv)
    return _dispatch(args)


def _add_effect_command(sub: _Subparsers, name: str) -> None:
    parser = sub.add_parser(name)
    parser.add_argument("--prompt", default="")
    parser.add_argument("--task-line", default="")
    parser.add_argument("--pattern-id", default="")
    parser.add_argument("--command", default="")
    parser.add_argument("--ledger", type=Path)
    parser.add_argument("--contract", type=Path)
    _add_scope_args(parser)


def _add_task_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--prompt", default="")
    parser.add_argument("--task-line", default="")
    parser.add_argument("--ledger", type=Path)
    parser.add_argument("--contract", type=Path)
    _add_scope_args(parser)


def _add_scope_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--scope", choices=("dev", "pipeline", "fluxo"), default="dev")
    parser.add_argument("--project", default="")
    parser.add_argument("--stage", default="")


def _dispatch(args: argparse.Namespace) -> int:
    ledger = _ledger(args)
    contract = _contract(args)
    command = args.verb
    if command == "check":
        return _emit(
            check_effect(
                prompt=args.prompt,
                task_line=args.task_line,
                pattern_id=args.pattern_id,
                command=args.command,
                ledger=ledger,
                contract_path=contract,
                scope=args.scope,
                project=args.project,
                stage=args.stage,
            )
        )
    if command == "record":
        return _record(args, ledger, contract)
    if command == "skip":
        return _emit(
            mark_skip(
                prompt=args.prompt,
                task_line=args.task_line,
                pattern_id=args.pattern_id,
                command=args.command,
                ledger=ledger,
                contract_path=contract,
                scope=args.scope,
                project=args.project,
                stage=args.stage,
            )
        )
    if command == "rerun":
        return _emit(
            mark_rerun(
                prompt=args.prompt,
                task_line=args.task_line,
                pattern_id=args.pattern_id,
                command=args.command,
                ledger=ledger,
                contract_path=contract,
                scope=args.scope,
                project=args.project,
                stage=args.stage,
            )
        )
    if command == "reset":
        return _emit(
            reset_breaker(
                prompt=args.prompt,
                task_line=args.task_line,
                ledger=ledger,
                contract_path=contract,
                scope=args.scope,
            )
        )
    if command == "status":
        decision, body = task_status(
            prompt=args.prompt,
            task_line=args.task_line,
            ledger=ledger,
            contract_path=contract,
            scope=args.scope,
            project=args.project,
            stage=args.stage,
        )
        if body is None:
            return _emit(decision)
        print(json.dumps(body))
        return 0
    return _emit(Decision(False, "ask", "io"))


def _record(args: argparse.Namespace, ledger: Path, contract: Path) -> int:
    has_status = args.status is not None
    has_breaker = args.breaker is not None
    if has_status == has_breaker:
        return _emit(Decision(False, "ask", "io"))
    if has_breaker:
        return _emit(
            record_breaker(
                prompt=args.prompt,
                task_line=args.task_line,
                outcome=args.breaker,
                ledger=ledger,
                contract_path=contract,
                scope=args.scope,
            )
        )
    if args.pattern_id is None or args.command is None:
        return _emit(Decision(False, "ask", "io"))
    return _emit(
        record_status(
            prompt=args.prompt,
            task_line=args.task_line,
            pattern_id=args.pattern_id,
            command=args.command,
            status=args.status,
            ledger=ledger,
            contract_path=contract,
            scope=args.scope,
            project=args.project,
            stage=args.stage,
        )
    )


def _ledger(args: argparse.Namespace) -> Path:
    if args.ledger is not None:
        return args.ledger
    if args.scope == "dev":
        return ledger_path_for_prompt(args.prompt)
    return ledger_path_for_scope(args.scope, project=args.project)


def _contract(args: argparse.Namespace) -> Path:
    if args.contract is not None:
        return args.contract
    return DEFAULT_CONTRACT


def _emit(decision: Decision) -> int:
    print(json.dumps(decision.payload()))
    return decision.exit_code()
