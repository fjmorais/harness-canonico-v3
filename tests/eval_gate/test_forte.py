"""Fechamento forte: prova fresca, waiver completo e pino aprovado."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from config.eval_gate.coverage import coverage_gap
from config.eval_gate.runner import execute
from config.eval_gate.ship_gate import decision_for_close
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = resolve_contract("eval-gate.yaml")
GOLDEN = REPO_ROOT / "tests" / "eval_golden"


def test_canonical_suite_is_approved_and_green() -> None:
    summary = execute(CONTRACT, GOLDEN)
    assert summary.total > 0
    assert summary.matched == summary.total
    assert summary.reason == ""


def test_absence_stale_empty_and_divergent_block(tmp_path: Path) -> None:
    missing = _ship(tmp_path / "ausente.json", tmp_path / "vazio", tmp_path)
    assert missing.returncode == 2
    assert _payload(missing) == {"action": "block", "reason": "not_run"}

    empty = tmp_path / "empty"
    empty.mkdir()
    empty_run = _run(empty, tmp_path / "empty-run.json")
    assert empty_run.returncode == 1
    empty_ship = _ship(tmp_path / "empty-run.json", empty, tmp_path)
    assert empty_ship.returncode == 2
    assert _payload(empty_ship)["reason"] == "empty"

    green = _green_case(tmp_path / "green")
    last_run = tmp_path / "green-run.json"
    assert _run(green, last_run).returncode == 0
    recorded = json.loads(last_run.read_text(encoding="utf-8"))
    recorded["suite"] = "0" * 64
    last_run.write_text(json.dumps(recorded), encoding="utf-8")
    stale = _ship(last_run, green, tmp_path)
    assert _payload(stale)["reason"] == "stale"

    red = _red_case(tmp_path / "red")
    red_run = tmp_path / "red-run.json"
    assert _run(red, red_run).returncode == 1
    divergent = _ship(red_run, red, tmp_path)
    assert divergent.returncode == 2
    assert _payload(divergent)["reason"] == "divergent"


def test_green_current_result_proceeds(tmp_path: Path) -> None:
    green = _green_case(tmp_path / "green")
    last_run = tmp_path / "last-run.json"
    assert _run(green, last_run).returncode == 0
    shipped = _ship(last_run, green, tmp_path)
    assert shipped.returncode == 0
    assert _payload(shipped) == {"action": "proceed"}


def test_incomplete_waiver_blocks_and_complete_waiver_proceeds(tmp_path: Path) -> None:
    red = _red_case(tmp_path / "red")
    last_run = tmp_path / "last-run.json"
    waiver = tmp_path / "waiver.json"
    assert _run(red, last_run).returncode == 1
    recorded = json.loads(last_run.read_text(encoding="utf-8"))
    waiver.write_text(
        json.dumps({"responsavel": "mantenedores", "referencia": "ADR 018"}),
        encoding="utf-8",
    )
    incomplete = _ship(last_run, red, tmp_path, waiver=waiver)
    assert incomplete.returncode == 2
    assert _payload(incomplete)["reason"] == "waiver_incomplete"
    assert "segredo" not in incomplete.stdout

    granted = _waiver(red, waiver, "excecao")
    assert granted.returncode == 0
    assert granted.stdout.strip() == "ok: waiver gravado"
    assert "motivo interno" not in granted.stdout
    assert (
        json.loads(waiver.read_text(encoding="utf-8"))["commit"] == recorded["commit"]
    )
    accepted = _ship(last_run, red, tmp_path, waiver=waiver)
    assert accepted.returncode == 0
    assert _payload(accepted) == {"action": "proceed", "reason": "waiver"}


def test_expect_change_without_approval_blocks_even_with_waiver(tmp_path: Path) -> None:
    golden = _green_case(tmp_path / "pinned")
    (golden / "expect-approvals.json").write_text(
        json.dumps(
            {
                "version": 1,
                "cases": {
                    "de/clean": {
                        "expect": "fail",
                        "assertions": [
                            "no_live_sdk_import",
                            "no_secret_literal",
                            "rule_id_in_norm",
                        ],
                        "motivo": "baseline",
                        "responsavel": "mantenedores",
                        "referencia": "ADR 018",
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    last_run = tmp_path / "last-run.json"
    waiver = tmp_path / "waiver.json"
    assert _run(golden, last_run).returncode == 1
    assert (
        json.loads(last_run.read_text(encoding="utf-8"))["reason"]
        == "expect_unapproved"
    )
    assert _waiver(golden, waiver, "excecao").returncode == 0
    blocked = _ship(last_run, golden, tmp_path, waiver=waiver)
    assert blocked.returncode == 2
    assert _payload(blocked)["reason"] == "expect_unapproved"


def test_relevant_change_needs_case_or_justification(tmp_path: Path) -> None:
    green = _green_case(tmp_path / "green")
    last_run = tmp_path / "last-run.json"
    waiver = tmp_path / "waiver.json"
    changes = tmp_path / "changes.txt"
    changes.write_text("data-engineering.yaml\n", encoding="utf-8")
    assert _run(green, last_run).returncode == 0
    blocked = _ship(last_run, green, tmp_path, changes=changes, waiver=waiver)
    assert _payload(blocked)["reason"] == "caso_ausente"

    changes.write_text(
        "data-engineering.yaml\ntests/eval_golden/de/novo/case.yaml\n",
        encoding="utf-8",
    )
    covered = _ship(last_run, green, tmp_path, changes=changes, waiver=waiver)
    assert covered.returncode == 0
    assert _payload(covered) == {"action": "proceed"}

    changes.write_text("data-engineering.yaml\n", encoding="utf-8")
    assert _waiver(green, waiver, "nao_aplicavel").returncode == 0
    excused = _ship(last_run, green, tmp_path, changes=changes, waiver=waiver)
    assert excused.returncode == 0
    assert _payload(excused)["reason"] == "waiver"


def test_close_decision_rejects_stale_even_with_waiver() -> None:
    decision = decision_for_close(
        present=True,
        fresh=False,
        exit_code=1,
        matched=0,
        total=1,
        reason="divergent",
        waiver_state="ok",
        waiver_kinds=("excecao",),
        coverage_gap=False,
    )
    assert decision.action == "block"
    assert decision.reason == "stale"
    assert coverage_gap(("data-engineering.yaml",), ("data-engineering.yaml",))
    assert not coverage_gap((), ("data-engineering.yaml",))


def _green_case(root: Path) -> Path:
    case = root / "de" / "clean"
    (case / "src").mkdir(parents=True)
    (case / "src" / "app.py").write_text(
        "import json\n\ntoken = '<PLACEHOLDER>'\n",
        encoding="utf-8",
    )
    (case / "norm.yaml").write_text(
        "rules:\n  DE-A001:\n    title: synthetic\n",
        encoding="utf-8",
    )
    (case / "case.yaml").write_text(
        "id: clean\n"
        "rubric: de\n"
        "expect: pass\n"
        "assertions:\n"
        "  - no_live_sdk_import\n"
        "  - no_secret_literal\n"
        "  - rule_id_in_norm\n",
        encoding="utf-8",
    )
    return root


def _red_case(root: Path) -> Path:
    _green_case(root)
    (root / "de" / "clean" / "src" / "app.py").write_text(
        "import databricks\n",
        encoding="utf-8",
    )
    return root


def _run(golden: Path, last_run: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "config.eval_gate",
            "run",
            "--contract",
            str(CONTRACT),
            "--golden",
            str(golden),
            "--last-run",
            str(last_run),
            "--root",
            str(REPO_ROOT),
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def _ship(
    last_run: Path,
    golden: Path,
    tmp_path: Path,
    *,
    waiver: Path | None = None,
    changes: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    if changes is None:
        changes = tmp_path / "sem-mudanca.txt"
        changes.write_text("", encoding="utf-8")
    if waiver is None:
        waiver = tmp_path / "waiver-ausente.json"
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "config.eval_gate",
            "ship-gate",
            "--contract",
            str(CONTRACT),
            "--golden",
            str(golden),
            "--last-run",
            str(last_run),
            "--root",
            str(REPO_ROOT),
            "--waiver",
            str(waiver),
            "--changes",
            str(changes),
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def _waiver(
    golden: Path,
    waiver: Path,
    kind: str,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "config.eval_gate",
            "waiver",
            "--contract",
            str(CONTRACT),
            "--golden",
            str(golden),
            "--root",
            str(REPO_ROOT),
            "--waiver",
            str(waiver),
            "--motivo",
            "motivo interno",
            "--responsavel",
            "mantenedores",
            "--referencia",
            "ADR 018",
            "--cobre",
            kind,
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def _payload(result: subprocess.CompletedProcess[str]) -> dict[str, object]:
    return json.loads(result.stdout)
