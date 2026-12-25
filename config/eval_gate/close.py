"""Grava ``eval.matched`` e ``eval.total`` na linha de entrega.

O campo é aditivo. O ``check`` do evidence-gate não o exige. O ``collect``
não chama este módulo.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from config.evidence_gate.close import append_entrega_with_ref


def append_eval_ship_continue(
    entregas_path: Path,
    record: dict[str, Any],
    *,
    asked: bool,
    decision: str,
) -> None:
    """Anexa a linha de sucesso só com ``continue`` depois de um ask.

    ``stop`` retorna sem chamar o append. Sem ask, ``continue`` é erro e
    também não grava.
    """
    if decision == "stop":
        return
    if decision != "continue" or not asked:
        raise ValueError("eval_ship.decision=continue só depois de um ask")
    payload = dict(record)
    payload["eval_ship"] = {"decision": "continue"}
    append_entrega_with_ref(entregas_path, payload)


def append_entrega_with_eval(
    entregas_path: Path,
    record: dict[str, Any],
    *,
    matched: int,
    total: int,
) -> None:
    """Append da linha com o par de inteiros ao lado de ``evidencias_ref``."""
    matched_value = _require_count(matched, "eval.matched")
    total_value = _require_count(total, "eval.total")
    if matched_value > total_value:
        raise ValueError("eval.matched não pode exceder eval.total")
    payload = dict(record)
    payload["eval"] = {"matched": matched_value, "total": total_value}
    append_entrega_with_ref(entregas_path, payload)


def _require_count(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{label} deve ser inteiro >= 0")
    return value
