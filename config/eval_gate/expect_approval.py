"""Aprova o pino ``expect`` de cada caso. Sem rede."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Mapping

from config.eval_gate.case_file import EvalCase

APPROVALS_NAME = "expect-approvals.json"
_HUMAN = ("motivo", "responsavel", "referencia")
_MAX_HUMAN = 240


def unapproved_case_ids(golden: Path, cases: tuple[EvalCase, ...]) -> tuple[str, ...]:
    """Sem o arquivo, não há regra. Com o arquivo, cada caso precisa bater.

    O retorno são as chaves relativas. Não inclui o texto da aprovação.
    """
    path = golden / APPROVALS_NAME
    if not path.is_file():
        return ()
    approvals = _load(path)
    pending: list[str] = []
    for case in cases:
        key = case_key(golden, case)
        entry = approvals.get(key)
        if not isinstance(entry, dict) or not _accepted(case, entry):
            pending.append(key)
    return tuple(pending)


def approval_entry(
    case: EvalCase,
    *,
    motivo: str,
    responsavel: str,
    referencia: str,
) -> dict[str, object]:
    """Monta o registro que uma pessoa grava junto com o caso."""
    entry: dict[str, object] = {
        "expect": case.expect,
        "assertions": list(case.assertions),
        "motivo": motivo,
        "responsavel": responsavel,
        "referencia": referencia,
    }
    if case.surface is not None:
        entry["surface"] = {
            "cli_verbs": list(case.surface.cli_verbs),
            "yaml_public_keys": list(case.surface.yaml_public_keys),
            "pytest_nodeids": list(case.surface.pytest_nodeids),
        }
    return entry


def case_key(golden: Path, case: EvalCase) -> str:
    """Caminho do caso dentro da suíte."""
    try:
        return case.root.relative_to(golden).as_posix()
    except ValueError:
        return case.case_id


def _load(path: Path) -> Mapping[str, object]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError("expect-approvals ilegível") from exc
    if not isinstance(payload, dict) or payload.get("version") != 1:
        raise ValueError("expect-approvals sem version 1")
    cases = payload.get("cases")
    if not isinstance(cases, dict):
        raise ValueError("expect-approvals sem cases")
    return cases


def _accepted(case: EvalCase, entry: Mapping[str, object]) -> bool:
    if not case.readable or not _human_ok(entry):
        return False
    if entry.get("expect") != case.expect:
        return False
    if entry.get("assertions") != list(case.assertions):
        return False
    if case.surface is None:
        return "surface" not in entry
    return entry.get("surface") == {
        "cli_verbs": list(case.surface.cli_verbs),
        "yaml_public_keys": list(case.surface.yaml_public_keys),
        "pytest_nodeids": list(case.surface.pytest_nodeids),
    }


def _human_ok(entry: Mapping[str, object]) -> bool:
    for key in _HUMAN:
        value = entry.get(key)
        if not isinstance(value, str):
            return False
        text = value.strip()
        if not text or "\n" in text or len(text) > _MAX_HUMAN:
            return False
    return True
