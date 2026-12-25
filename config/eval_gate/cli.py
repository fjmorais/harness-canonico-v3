"""CLI ``python -m config.eval_gate run|report|ship-gate|waiver``. Sem LLM e sem rede."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import TextIO

from config.contract_path import resolve_contract
from config.eval_gate.contract import EvalGateContract
from config.eval_gate.coverage import coverage_gap, read_changed_lines
from config.eval_gate.fingerprint import (
    Fingerprint,
    changed_paths,
    compute_fingerprint,
    matches,
)
from config.eval_gate.runner import execute, format_report
from config.eval_gate.ship_gate import decision_for_close, decision_for_run
from config.eval_gate.waiver import load_waiver, write_waiver

DEFAULT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONTRACT = resolve_contract("eval-gate.yaml")
DEFAULT_GOLDEN = DEFAULT_ROOT / "tests" / "eval_golden"
DEFAULT_LAST_RUN = DEFAULT_ROOT / ".harness" / "eval-gate" / "last-run.json"
DEFAULT_WAIVER = DEFAULT_ROOT / ".harness" / "eval-gate" / "waiver.json"


def main(argv: list[str] | None = None) -> int:
    """``run`` sai 1 na suíte vazia ou na divergência. ``report`` sai 0."""
    parser = argparse.ArgumentParser(
        prog="python -m config.eval_gate",
        description=(
            "Kernel eval-gate: run, report, ship-gate e waiver. "
            "Sem LLM e sem rede. Ortogonal ao evidence-gate."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("run", "Executa a suíte. Sai 1 se total=0 ou se algum caso divergir."),
        ("report", "Imprime matched e total. Sai 0 mesmo com divergência."),
    ):
        command = sub.add_parser(name, help=help_text)
        _add_suite_args(command)
        if name == "run":
            command.add_argument("--last-run", default=None)
            command.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    ship = sub.add_parser(
        "ship-gate",
        help="Roda depois do run. Prova ausente, antiga ou vermelha bloqueia.",
    )
    ship.add_argument("--last-run", default=None)
    _add_suite_args(ship)
    ship.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    ship.add_argument("--waiver", type=Path, default=DEFAULT_WAIVER)
    ship.add_argument("--changes", type=Path, default=None)
    waiver = sub.add_parser(
        "waiver",
        help="Grava motivo, responsável e referência para este código.",
    )
    _add_suite_args(waiver)
    waiver.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    waiver.add_argument("--waiver", type=Path, default=DEFAULT_WAIVER)
    waiver.add_argument("--motivo", required=True)
    waiver.add_argument("--responsavel", required=True)
    waiver.add_argument("--referencia", required=True)
    waiver.add_argument("--cobre", action="append", required=True)

    args = parser.parse_args(argv)
    if args.command == "ship-gate":
        return ship_gate_command(
            args.last_run,
            sys.stdin,
            contract=args.contract,
            golden=args.golden,
            waiver=args.waiver,
            changes=args.changes,
            root=args.root,
        )
    if args.command == "waiver":
        return waiver_command(args)
    return _run_or_report(args)


def ship_gate_command(
    last_run: str | None,
    stdin: TextIO,
    *,
    contract: Path = DEFAULT_CONTRACT,
    golden: Path = DEFAULT_GOLDEN,
    waiver: Path = DEFAULT_WAIVER,
    changes: Path | None = None,
    root: Path = DEFAULT_ROOT,
) -> int:
    """Imprime proceed ou block. Exit 2 no block. Não ecoa o waiver."""
    try:
        payload, missing = read_recorded(last_run, stdin)
        current = compute_fingerprint(root, contract, golden)
        changed = _changed(root, changes)
        watched = _watched(contract)
    except (OSError, UnicodeError, ValueError):
        print("eval-gate failed: last-run", file=sys.stderr)
        return 1
    if missing or payload is None:
        decision = decision_for_close(
            present=False,
            fresh=False,
            exit_code=None,
            matched=None,
            total=None,
            reason="",
            waiver_state="absent",
            waiver_kinds=(),
            coverage_gap=False,
        )
    else:
        view = load_waiver(waiver, current)
        decision = decision_for_close(
            present=True,
            fresh=matches(payload, current),
            exit_code=_exit_code(payload),
            matched=_count(payload, "matched"),
            total=_count(payload, "total"),
            reason=_reason_text(payload),
            waiver_state=view.state,
            waiver_kinds=view.kinds,
            coverage_gap=coverage_gap(changed, watched),
        )
    body: dict[str, str] = {"action": decision.action}
    status = 0
    if decision.reason:
        body["reason"] = decision.reason
    if decision.action == "block":
        status = 2
    print(json.dumps(body, separators=(",", ":")))
    return status


def waiver_command(args: argparse.Namespace) -> int:
    """Grava o arquivo local. A saída não repete os campos humanos."""
    try:
        current = compute_fingerprint(args.root, args.contract, args.golden)
        write_waiver(
            args.waiver,
            motivo=args.motivo,
            responsavel=args.responsavel,
            referencia=args.referencia,
            kinds=tuple(args.cobre),
            current=current,
        )
    except (OSError, UnicodeError, ValueError):
        print("eval-gate failed: waiver", file=sys.stderr)
        return 1
    print("ok: waiver gravado")
    return 0


def write_last_run(
    path: Path,
    exit_code: int,
    *,
    matched: int,
    total: int,
    fingerprint: Fingerprint,
    reason: str,
) -> None:
    """Grava exit, contagem e os três hashes. Outro exit não grava."""
    decision_for_run(exit_code)
    if exit_code not in (0, 1):
        raise ValueError("last-run só grava exit 0 ou 1")
    payload = {
        "exit": exit_code,
        "matched": matched,
        "total": total,
        "reason": reason,
        **fingerprint.as_dict(),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(
        json.dumps(payload, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def read_recorded(
    last_run: str | None, stdin: TextIO
) -> tuple[dict[str, object] | None, bool]:
    """Devolve ``(payload, ausente)``. ``-`` lê o JSON do stdin."""
    if last_run == "-":
        return parse_recorded_text(stdin.read()), False
    path = resolve_last_run(last_run)
    if not path.exists():
        return None, True
    if not path.is_file():
        raise ValueError("last-run ilegível")
    return parse_recorded_text(path.read_text(encoding="utf-8")), False


def parse_recorded_text(text: str) -> dict[str, object]:
    """Lê o objeto do last-run. Exige ``exit`` 0 ou 1."""
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("last-run ilegível") from exc
    if not isinstance(payload, dict) or "exit" not in payload:
        raise ValueError("last-run sem exit")
    decision_for_run(payload["exit"])
    return payload


def resolve_last_run(last_run: str | None) -> Path:
    """Path explícito ou o last-run gitignored do repositório."""
    if last_run is None:
        return DEFAULT_LAST_RUN
    return Path(last_run)


def _run_or_report(args: argparse.Namespace) -> int:
    try:
        summary = execute(args.contract, args.golden)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"eval-gate failed: {exc}", file=sys.stderr)
        if args.command == "report":
            print(format_report_zeros())
            return 0
        _record_failure(args)
        return 1
    if args.command == "report":
        print(format_report(summary))
        return 0
    exit_code = 1 if summary.reason else 0
    if not _record_run(args, exit_code, summary.matched, summary.total, summary.reason):
        return 1
    return exit_code


def _record_failure(args: argparse.Namespace) -> None:
    try:
        fingerprint = compute_fingerprint(args.root, args.contract, args.golden)
    except (OSError, UnicodeError, ValueError):
        fingerprint = Fingerprint(commit="", contract="", suite="")
    _record_run(args, 1, 0, 0, "divergent", fingerprint)


def _record_run(
    args: argparse.Namespace,
    exit_code: int,
    matched: int,
    total: int,
    reason: str,
    fingerprint: Fingerprint | None = None,
) -> bool:
    try:
        current = fingerprint or compute_fingerprint(
            args.root, args.contract, args.golden
        )
        write_last_run(
            resolve_last_run(args.last_run),
            exit_code,
            matched=matched,
            total=total,
            fingerprint=current,
            reason=reason,
        )
    except (OSError, UnicodeError, ValueError):
        print("eval-gate failed: last-run", file=sys.stderr)
        return False
    return True


def _add_suite_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--contract", type=Path, default=DEFAULT_CONTRACT)
    parser.add_argument("--golden", type=Path, default=DEFAULT_GOLDEN)


def _changed(root: Path, changes: Path | None) -> tuple[str, ...]:
    if changes is None:
        return changed_paths(root)
    return read_changed_lines(changes.read_text(encoding="utf-8"))


def _watched(contract: Path) -> tuple[str, ...]:
    return EvalGateContract.load(contract).watched


def _exit_code(payload: dict[str, object]) -> int | None:
    value = payload.get("exit")
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def _count(payload: dict[str, object], key: str) -> int | None:
    value = payload.get(key)
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def _reason_text(payload: dict[str, object]) -> str:
    value = payload.get("reason")
    if not isinstance(value, str):
        return ""
    return value


def format_report_zeros() -> str:
    """Report ainda imprime inteiros quando o contrato não carrega."""
    return "matched=0 total=0"
