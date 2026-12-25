"""Decisão pura do ship. Sem rede, sem arquivo e sem judge."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

ShipAction = Literal["proceed", "ask"]
CloseAction = Literal["proceed", "block"]


def decision_for_run(exit_code: int | None) -> ShipAction:
    """``None`` e ``0`` seguem. ``1`` pergunta. Outro inteiro é erro.

    Não lê veredito, diff nem arquivo. Bool não conta como inteiro.
    """
    if exit_code is None:
        return "proceed"
    if isinstance(exit_code, bool) or not isinstance(exit_code, int):
        raise ValueError("exit do run deve ser inteiro 0 ou 1")
    if exit_code == 0:
        return "proceed"
    if exit_code == 1:
        return "ask"
    raise ValueError("exit do run deve ser inteiro 0 ou 1")


@dataclass(frozen=True, slots=True)
class CloseDecision:
    """Ação do fechamento e o motivo curto. Sem texto de waiver."""

    action: CloseAction
    reason: str


def decision_for_close(
    *,
    present: bool,
    fresh: bool,
    exit_code: int | None,
    matched: int | None,
    total: int | None,
    reason: str,
    waiver_state: str,
    waiver_kinds: tuple[str, ...],
    coverage_gap: bool,
) -> CloseDecision:
    """Prova ausente ou antiga bloqueia. Waiver não cobre esses dois casos.

    Prova vermelha ou mudança sem caso só segue com a cobertura certa.
    ``expect_unapproved`` não aceita waiver.
    """
    if not present:
        return CloseDecision("block", "not_run")
    if not fresh:
        return CloseDecision("block", "stale")
    if reason == "expect_unapproved":
        return CloseDecision("block", "expect_unapproved")
    red = _red(exit_code, matched, total, reason)
    if red and not _covers(waiver_state, waiver_kinds, "excecao"):
        if waiver_state == "incomplete":
            return CloseDecision("block", "waiver_incomplete")
        if total == 0 or reason == "empty":
            return CloseDecision("block", "empty")
        return CloseDecision("block", "divergent")
    if coverage_gap and not _covers(waiver_state, waiver_kinds, "nao_aplicavel"):
        if waiver_state == "incomplete":
            return CloseDecision("block", "waiver_incomplete")
        return CloseDecision("block", "caso_ausente")
    if red or coverage_gap:
        return CloseDecision("proceed", "waiver")
    return CloseDecision("proceed", "")


def _red(
    exit_code: int | None,
    matched: int | None,
    total: int | None,
    reason: str,
) -> bool:
    if reason in {"empty", "divergent"} or exit_code == 1 or total == 0:
        return True
    if matched is None or total is None or matched != total:
        return True
    return False


def _covers(state: str, kinds: tuple[str, ...], kind: str) -> bool:
    return state == "ok" and kind in kinds
