"""Executa a suíte congelada e conta o que coincide com o pino expect."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from config.eval_gate.assertions import assertion_holds
from config.eval_gate.case_file import EvalCase, discover_case_dirs, load_case
from config.eval_gate.contract import EvalGateContract
from config.eval_gate.expect_approval import unapproved_case_ids


@dataclass(frozen=True, slots=True)
class RunSummary:
    """Contagem inteira. A fração fica para quem lê."""

    matched: int
    total: int
    reason: str = ""


def execute(contract_path: Path, golden: Path) -> RunSummary:
    """Lê os casos e devolve a contagem. Não grava no fixture."""
    contract = EvalGateContract.load(contract_path)
    cases = tuple(load_case(path) for path in discover_case_dirs(golden))
    matched = sum(1 for case in cases if case_matches(case, contract))
    total = len(cases)
    return RunSummary(
        matched=matched,
        total=total,
        reason=_reason(golden, cases, matched, total),
    )


def case_matches(case: EvalCase, contract: EvalGateContract) -> bool:
    """``pass`` exige todas. ``fail`` exige ao menos uma quebrada."""
    if not case.readable or case.expect not in {"pass", "fail"}:
        return False
    if case.rubric not in contract.rubric_names or not case.assertions:
        return False
    allowed = contract.assertions_of(case.rubric)
    results = [
        assertion_holds(case, assertion_id) if assertion_id in allowed else False
        for assertion_id in case.assertions
    ]
    holds = all(results)
    if case.expect == "pass":
        return holds
    return not holds


def _reason(
    golden: Path,
    cases: tuple[EvalCase, ...],
    matched: int,
    total: int,
) -> str:
    if total == 0:
        return "empty"
    if unapproved_case_ids(golden, cases):
        return "expect_unapproved"
    if matched != total:
        return "divergent"
    return ""


def format_report(summary: RunSummary) -> str:
    """Linha estável para o close parsear."""
    return f"matched={summary.matched} total={summary.total}"
