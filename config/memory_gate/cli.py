"""CLI ``python -m config.memory_gate prefetch|append|extract``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from config.contract_path import resolve_contract
from config.memory_gate.append import LessonRejected, append_lesson
from config.memory_gate.close import (
    approve_lesson,
    dispense_lesson,
    extract_lesson,
    list_pending,
)
from config.memory_gate.contract import MemoryGateContract
from config.memory_gate.prefetch import StoreUnavailable, prefetch_slug
from config.memory_gate.rotate import warn

DEFAULT_CONTRACT = resolve_contract("memory-gate.yaml")
DEFAULT_STORE = Path(".harness") / "memory"


def main(argv: list[str] | None = None) -> int:
    """Entry point. Prefetch é fail-soft; append/extract sem slug falham."""
    parser = argparse.ArgumentParser(
        prog="python -m config.memory_gate",
        description=(
            "Kernel memory-gate: prefetch, append e extract. "
            "Sem LLM. Ortogonal a evidence-gate, fluxo-events e agent-policies."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    append_p = sub.add_parser("append", help="Acrescenta uma linha em sessions.jsonl")
    _add_store_args(append_p)
    _add_lesson_args(append_p)

    extract_p = sub.add_parser(
        "extract",
        help="Propõe a lição. Não entra na leitura até aprovar",
    )
    _add_store_args(extract_p)
    _add_lesson_args(extract_p)
    extract_p.add_argument("--run-id", required=True, dest="run_id")
    extract_p.add_argument("--excecao-pii", default="", dest="excecao_pii")

    approve_p = sub.add_parser("aprovar", help="Aprova a lição e reescreve o resumo")
    _add_store_args(approve_p)
    approve_p.add_argument("--run-id", required=True, dest="run_id")

    dispense_p = sub.add_parser("dispensar", help="Registra dispensa com motivo")
    _add_store_args(dispense_p)
    dispense_p.add_argument("--slug", required=True)
    dispense_p.add_argument("--run-id", required=True, dest="run_id")
    dispense_p.add_argument("--motivo", required=True)

    pending_p = sub.add_parser("pendencias", help="Lista propostas ainda sem decisão")
    _add_store_args(pending_p)

    prefetch_p = sub.add_parser(
        "prefetch",
        help="Lê blocos e linhas do slug (fail-soft se o store faltar)",
    )
    _add_store_args(prefetch_p)
    prefetch_p.add_argument("--slug", required=True)

    args = parser.parse_args(argv)
    if args.command == "append":
        return _cmd_append(args)
    if args.command == "extract":
        return _cmd_extract(args)
    if args.command == "aprovar":
        return _cmd_approve(args)
    if args.command == "dispensar":
        return _cmd_dispense(args)
    if args.command == "pendencias":
        return _cmd_pending(args)
    if args.command == "prefetch":
        return _cmd_prefetch(args)
    return 2


def _add_store_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--contract", type=Path, default=DEFAULT_CONTRACT)
    parser.add_argument("--store", type=Path, default=DEFAULT_STORE)


def _add_lesson_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--slug", required=True)
    parser.add_argument("--funcionou", required=True)
    parser.add_argument("--falhou", required=True)
    parser.add_argument("--nao-repetir", required=True, dest="nao_repetir")


def _cmd_append(args: argparse.Namespace) -> int:
    try:
        contract = MemoryGateContract.load(args.contract)
        record = append_lesson(
            slug=args.slug,
            funcionou=args.funcionou,
            falhou=args.falhou,
            nao_repetir=args.nao_repetir,
            store_dir=args.store,
            contract=contract,
        )
    except (LessonRejected, ValueError, OSError) as exc:
        print(f"append failed: {exc}", file=sys.stderr)
        return 1
    print(f"ok: appended slug={record.slug}")
    return 0


def _cmd_extract(args: argparse.Namespace) -> int:
    try:
        contract = MemoryGateContract.load(args.contract)
        record = extract_lesson(
            slug=args.slug,
            funcionou=args.funcionou,
            falhou=args.falhou,
            nao_repetir=args.nao_repetir,
            store_dir=args.store,
            contract=contract,
            run_id=args.run_id,
            excecao_pii=args.excecao_pii,
        )
    except (LessonRejected, ValueError, OSError) as exc:
        print(f"extract failed: {exc}", file=sys.stderr)
        return 1
    print(
        f"ok: extracted slug={record.slug} run_id={record.run_id} status={record.status}"
    )
    return 0


def _cmd_approve(args: argparse.Namespace) -> int:
    try:
        contract = MemoryGateContract.load(args.contract)
        record = approve_lesson(
            run_id=args.run_id,
            store_dir=args.store,
            contract=contract,
        )
    except (LessonRejected, ValueError, OSError) as exc:
        print(f"aprovar failed: {exc}", file=sys.stderr)
        return 1
    print(f"ok: approved run_id={record.run_id}")
    return 0


def _cmd_dispense(args: argparse.Namespace) -> int:
    try:
        contract = MemoryGateContract.load(args.contract)
        record = dispense_lesson(
            slug=args.slug,
            run_id=args.run_id,
            motivo=args.motivo,
            store_dir=args.store,
            contract=contract,
        )
    except (LessonRejected, ValueError, OSError) as exc:
        print(f"dispensar failed: {exc}", file=sys.stderr)
        return 1
    print(f"ok: dispensed run_id={record.run_id}")
    return 0


def _cmd_pending(args: argparse.Namespace) -> int:
    try:
        contract = MemoryGateContract.load(args.contract)
        pending = list_pending(store_dir=args.store, contract=contract)
    except (LessonRejected, ValueError, OSError) as exc:
        print(f"pendencias failed: {exc}", file=sys.stderr)
        return 1
    for run_id in pending:
        print(run_id)
    return 0


def _cmd_prefetch(args: argparse.Namespace) -> int:
    try:
        contract = MemoryGateContract.load(args.contract)
        text = prefetch_slug(
            slug=args.slug,
            store_dir=args.store,
            contract=contract,
        )
    except StoreUnavailable as exc:
        warn(str(exc))
        return 0
    except LessonRejected as exc:
        print(f"prefetch failed: {exc}", file=sys.stderr)
        return 1
    sys.stdout.write(text)
    return 0
