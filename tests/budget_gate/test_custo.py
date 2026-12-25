"""Task 129 — delta de custo do slug e leitura no scorecard."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from config.budget_gate.custo import apply_custo_estimado
from config.budget_gate.slug import read_slug, write_active_slug, write_slug
from config.evidence_gate.check import check_task
from config.evidence_gate.collect import collect_criterion
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_CONTRACT = resolve_contract("evidence-gate.yaml")
T0 = datetime(2026, 10, 11, 12, 0, tzinfo=timezone.utc)
SCORECARDS = (
    REPO_ROOT / ".claude" / "commands" / "scorecard.md",
    REPO_ROOT / ".cursor" / "commands" / "scorecard.md",
)


def _seed(root: Path, *, turns: int, minutes: int) -> None:
    write_active_slug("alpha", root=root, now=T0)
    payload = read_slug(root, "alpha")
    assert payload is not None
    payload["turns"] = turns
    payload["minutes"] = minutes
    payload["slice_started_at"] = None
    write_slug(root, "alpha", payload)


def test_first_delivery_delta_is_cumulative(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    _seed(root, turns=10, minutes=20)
    updated = apply_custo_estimado({"issue": 129}, root=root, now=T0)
    assert updated["custo_estimado"] == {"turns": 10, "minutes": 20}
    saved = read_slug(root, "alpha")
    assert saved is not None
    assert saved["last_entrega_turns"] == 10
    assert saved["last_entrega_minutes"] == 20
    assert "moeda" not in json.dumps(updated)


def test_second_delivery_is_increment(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    _seed(root, turns=10, minutes=20)
    apply_custo_estimado({"issue": 129}, root=root, now=T0)
    payload = read_slug(root, "alpha")
    assert payload is not None
    payload["turns"] = 15
    payload["minutes"] = 25
    write_slug(root, "alpha", payload)
    updated = apply_custo_estimado({"issue": 129}, root=root, now=T0)
    assert updated["custo_estimado"] == {"turns": 5, "minutes": 5}
    saved = read_slug(root, "alpha")
    assert saved is not None
    assert saved["last_entrega_turns"] == 15
    assert saved["last_entrega_minutes"] == 25


def test_omits_field_without_slug(tmp_path: Path) -> None:
    root = tmp_path / "budget"
    updated = apply_custo_estimado({"issue": 129}, root=root, now=T0)
    assert "custo_estimado" not in updated
    assert not (root / "slugs").exists()
    assert not (root / "active-slug").exists()


def test_scorecard_shows_pair_or_sem_dado() -> None:
    for path in SCORECARDS:
        text = path.read_text(encoding="utf-8")
        section = _section(text, "## Custo (budget-gate)", "## Telemetria")
        lowered = section.lower()
        assert "custo_estimado.turns" in section
        assert "custo_estimado.minutes" in section
        assert "sem dado" in lowered
        assert "sem moeda" in lowered


def test_harness_build_applies_custo_before_append() -> None:
    builds = (
        REPO_ROOT / ".claude" / "agents" / "workflow" / "harness-build.md",
        REPO_ROOT / ".cursor" / "agents" / "workflow" / "harness-build.md",
    )
    for path in builds:
        section = _section(
            path.read_text(encoding="utf-8"),
            "### 8. Registrar entrega",
            "### 9. Atualizar STATUS.md",
        )
        assert "apply_custo_estimado" in section
        assert "from config.budget_gate.custo import apply_custo_estimado" in section


def test_evidence_check_allows_line_without_custo(tmp_path: Path) -> None:
    root = tmp_path / "evidencias"
    collect_criterion(
        root=root,
        task_id="129",
        criterion_id="ac-check",
        command=f"{sys.executable} -c \"print('ok')\"",
        test_paths=("tests/budget_gate/test_custo.py",),
        contract_path=EVIDENCE_CONTRACT,
    )
    entregas = tmp_path / "entregas.jsonl"
    record = {
        "issue": 129,
        "titulo": "custo",
        "data": "2026-10-11",
        "criterios_aceite": {"total": 5, "atendidos": 5},
        "gate": {"resultado": "verde", "tentativas_ate_verde": 1},
        "revisor": {"veredito": "aprovado", "bloqueantes": 0, "ressalvas": 0},
        "intervencoes_humanas": 0,
        "commit": "pendente",
        "evidencias_ref": "evidencias/tasks/129.yaml",
    }
    assert "custo_estimado" not in record
    entregas.write_text(json.dumps(record) + "\n", encoding="utf-8")
    result = check_task(
        root=root,
        task_id="129",
        contract_path=EVIDENCE_CONTRACT,
        entregas_path=entregas,
        issue=129,
        ref_base=tmp_path,
    )
    assert result.ok, result.errors
    source = (REPO_ROOT / "config" / "evidence_gate" / "collect.py").read_text(
        encoding="utf-8"
    )
    assert "budget_gate" not in source


def _section(text: str, start: str, end: str) -> str:
    begin = text.index(start)
    finish = text.index(end, begin)
    return text[begin:finish]
