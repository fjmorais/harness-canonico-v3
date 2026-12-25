"""Decisão pura do estouro. Sem rede e sem arquivo."""

from __future__ import annotations

ACTION_ALLOW = "allow"
ACTION_ASK = "ask"
ACTION_STOP = "stop"


def decide_overrun(*, over: bool, stamp_present: bool, stop: bool) -> str:
    """Abaixo do teto permite. No teto, sem carimbo pergunta.

    Com carimbo, permite uma vez. Parar no teto recusa e não consome o carimbo.
    Quem chama é que soma, ou deixa de somar.
    """
    if not over:
        return ACTION_ALLOW
    if stop:
        return ACTION_STOP
    if stamp_present:
        return ACTION_ALLOW
    return ACTION_ASK
