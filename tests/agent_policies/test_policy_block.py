"""Task 137 — policy_block sem texto do comando; run_id opcional."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from config.agent_policies.guard import evaluate_command
from config.agent_policies.hooks import claude_pretooluse
from config.evidence_gate.audit import read_audit_events
from config.evidence_gate.check import check_task
from config.evidence_gate.close import append_entrega_with_ref
from config.evidence_gate.collect import collect_criterion
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_CONTRACT = resolve_contract("evidence-gate.yaml")
SCORECARDS = (
    REPO_ROOT / ".claude" / "commands" / "scorecard.md",
    REPO_ROOT / ".cursor" / "commands" / "scorecard.md",
)
_RUN_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
_MARKER = "MARKER_COMANDO_137_NAO_GRAVAR"


def _events(tmp_path: Path) -> list[dict[str, object]]:
    path = tmp_path / "projetos" / "pytest-policies" / "fluxo" / "events.jsonl"
    assert path.is_file(), path
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_policy_block_omits_command_text(
    tmp_path: Path,
    contract_yaml_path: Path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("HARNESS_FLUXO_SLUG", "pytest-policies")
    monkeypatch.setenv("HARNESS_PROJETOS_ROOT", str(tmp_path / "projetos"))
    pr_cmd = f"airflow dags trigger sales_prod {_MARKER}"
    deny_cmd = f"dropdb app {_MARKER}"
    pr = evaluate_command(
        pr_cmd,
        contract_path=contract_yaml_path,
        run_id=_RUN_ID,
        task_id="137",
    )
    deny = evaluate_command(
        deny_cmd,
        contract_path=contract_yaml_path,
        run_id=_RUN_ID,
        task_id="137",
    )
    assert pr.action == "pr"
    assert deny.action == "deny"
    blocks = [row for row in _events(tmp_path) if row.get("event_type") == "policy_block"]
    assert len(blocks) == 2
    by_action = {str(row["action"]): row for row in blocks}
    assert by_action["pr"]["family"] == "airflow"
    assert by_action["pr"]["pattern"] == "publish-unpause-trigger"
    assert by_action["deny"]["family"] == "sql-cli"
    assert by_action["deny"]["pattern"] == "dropdb"
    for row in blocks:
        assert row["run_id"] == _RUN_ID
        assert row["task_id"] == "137"
        blob = json.dumps(row, ensure_ascii=False)
        assert _MARKER not in blob
        assert "sales_prod" not in blob
        assert "dropdb" not in blob or row["pattern"] == "dropdb"
    raw = (tmp_path / "projetos" / "pytest-policies" / "fluxo" / "events.jsonl").read_text(
        encoding="utf-8"
    )
    assert _MARKER not in raw
    assert pr_cmd not in raw
    assert deny_cmd not in raw


def test_emit_failure_keeps_hook_action(monkeypatch) -> None:
    called = {"n": 0}

    def boom(*_args: object, **_kwargs: object) -> None:
        called["n"] += 1
        raise OSError("disco cheio")

    monkeypatch.setenv("HARNESS_FLUXO_SLUG", "pytest-policies")
    monkeypatch.setattr("config.fluxo_events.emit.emit_event", boom)
    code, body = claude_pretooluse.handle_payload(
        {"tool_input": {"command": "dropdb app"}}
    )
    assert called["n"] >= 1
    assert code == 2
    assert body["permission"] == "deny"
    assert body["family"] == "sql-cli"


def test_audit_without_run_id_still_checks(tmp_path: Path) -> None:
    root = tmp_path / "evidencias"
    collect_criterion(
        root=root,
        task_id="137",
        criterion_id="audit-legado",
        command=f"{sys.executable} -c \"print('ok')\"",
        test_paths=("tests/agent_policies/test_policy_block.py",),
        contract_path=EVIDENCE_CONTRACT,
    )
    audit = root / "audit.jsonl"
    legacy = {
        "timestamp": "2026-10-12T00:00:00Z",
        "task_id": "137",
        "criterion_id": "linha-antiga",
        "exit_code": 0,
        "log_path": "logs/137/audit-legado.log",
        "command_summary": "print",
        "collect_ok": True,
        "invalid_cap": False,
    }
    assert "run_id" not in legacy
    with audit.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(legacy) + "\n")
    events = read_audit_events(root)
    assert any(event.criterion_id == "linha-antiga" for event in events)
    assert all(getattr(event, "run_id", None) in {None, ""} for event in events)
    result = check_task(
        root=root,
        task_id="137",
        contract_path=EVIDENCE_CONTRACT,
    )
    assert result.ok, result.errors


def test_entrega_without_run_id_scorecard_ok(tmp_path: Path) -> None:
    record = {
        "issue": 137,
        "titulo": "policy-block",
        "data": "2026-10-12",
        "criterios_aceite": {"total": 4, "atendidos": 4},
        "gate": {"resultado": "verde", "tentativas_ate_verde": 1},
        "revisor": {"veredito": "aprovado", "bloqueantes": 0, "ressalvas": 0},
        "intervencoes_humanas": 0,
        "commit": "pendente",
        "evidencias_ref": "evidencias/tasks/137.yaml",
    }
    assert "run_id" not in record
    path = tmp_path / "entregas.jsonl"
    append_entrega_with_ref(path, record)
    stored = json.loads(path.read_text(encoding="utf-8").strip())
    assert "run_id" not in stored
    for scorecard in SCORECARDS:
        text = scorecard.read_text(encoding="utf-8").lower()
        assert "run_id" in text
        assert "não exige" in text or "nao exige" in text
        assert "sem dado" in text
