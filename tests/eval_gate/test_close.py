"""Task 123 — close grava inteiros; scorecard mostra a fração; check não exige."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from config.evidence_gate.check import check_task
from config.evidence_gate.collect import collect_criterion
from config.eval_gate.close import append_entrega_with_eval
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_CONTRACT = resolve_contract("evidence-gate.yaml")
SCORECARDS = (
    REPO_ROOT / ".claude" / "commands" / "scorecard.md",
    REPO_ROOT / ".cursor" / "commands" / "scorecard.md",
)


def _record() -> dict[str, object]:
    return {
        "issue": 123,
        "titulo": "close",
        "data": "2026-10-11",
        "criterios_aceite": {"total": 4, "atendidos": 4},
        "gate": {"resultado": "verde", "tentativas_ate_verde": 1},
        "revisor": {"veredito": "aprovado", "bloqueantes": 0, "ressalvas": 0},
        "intervencoes_humanas": 0,
        "commit": "pendente",
        "evidencias_ref": "evidencias/tasks/123.yaml",
    }


def test_close_writes_eval_counts(tmp_path: Path) -> None:
    path = tmp_path / "entregas.jsonl"
    append_entrega_with_eval(path, _record(), matched=2, total=3)
    line = json.loads(path.read_text(encoding="utf-8").strip())
    assert line["eval"] == {"matched": 2, "total": 3}
    assert isinstance(line["eval"]["matched"], int)
    assert isinstance(line["eval"]["total"], int)
    assert line["evidencias_ref"] == "evidencias/tasks/123.yaml"
    floated = json.loads("1.5")
    with pytest.raises(ValueError):
        append_entrega_with_eval(path, _record(), matched=floated, total=3)


def test_scorecard_shows_eval_fraction() -> None:
    for path in SCORECARDS:
        text = path.read_text(encoding="utf-8")
        lowered = text.lower()
        assert "matched/total" in lowered
        assert "eval.matched" in text
        assert "eval.total" in text
        assert "sem dado" in lowered
        assert "não exige" in lowered or "nao exige" in lowered


def test_evidence_check_ignores_missing_eval(tmp_path: Path) -> None:
    root = tmp_path / "evidencias"
    collect_criterion(
        root=root,
        task_id="123",
        criterion_id="ac-check",
        command=f"{sys.executable} -c \"print('ok')\"",
        test_paths=("tests/eval_gate/test_close.py",),
        contract_path=EVIDENCE_CONTRACT,
    )
    entregas = tmp_path / "entregas.jsonl"
    record = _record()
    assert "eval" not in record
    entregas.write_text(json.dumps(record) + "\n", encoding="utf-8")
    # O manifesto real fica em evidencias/tasks; o ref do teste aponta esse path.
    record["evidencias_ref"] = "evidencias/tasks/123.yaml"
    entregas.write_text(json.dumps(record) + "\n", encoding="utf-8")
    result = check_task(
        root=root,
        task_id="123",
        contract_path=EVIDENCE_CONTRACT,
        entregas_path=entregas,
        issue=123,
        ref_base=tmp_path,
    )
    assert result.ok, result.errors


def test_collect_does_not_run_eval() -> None:
    source = (REPO_ROOT / "config" / "evidence_gate" / "collect.py").read_text(
        encoding="utf-8"
    )
    assert "eval_gate" not in source
    assert "config.eval_gate" not in source
