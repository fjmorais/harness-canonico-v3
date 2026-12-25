"""Task 118 — CLI run e report, sem rede e sem alterar o fixture."""

from __future__ import annotations

import hashlib
import json
import socket
import subprocess
import sys
from pathlib import Path

import pytest

from config.eval_gate.cli import main
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = resolve_contract("eval-gate.yaml")


def _invoke(
    command: str,
    golden: Path,
    last_run: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    command_line = [
        sys.executable,
        "-m",
        "config.eval_gate",
        command,
        "--contract",
        str(CONTRACT),
        "--golden",
        str(golden),
    ]
    if last_run is not None:
        command_line.extend(["--last-run", str(last_run)])
    return subprocess.run(
        command_line,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def _snapshot(root: Path) -> tuple[tuple[str, str], ...]:
    rows: list[tuple[str, str]] = []
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        rows.append((path.relative_to(root).as_posix(), digest))
    return tuple(rows)


def _write_de_pass(case: Path) -> None:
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


def test_run_empty_suite_exits_1(tmp_path: Path) -> None:
    golden = tmp_path / "empty"
    golden.mkdir()
    last_run = tmp_path / "last-run.json"
    result = _invoke("run", golden, last_run)
    assert result.returncode == 1
    payload = json.loads(last_run.read_text(encoding="utf-8"))
    assert payload["exit"] == 1
    assert payload["total"] == 0
    assert payload["reason"] == "empty"


def test_report_empty_suite_exits_0(tmp_path: Path) -> None:
    golden = tmp_path / "empty"
    golden.mkdir()
    result = _invoke("report", golden)
    assert result.returncode == 0
    assert result.stdout.strip() == "matched=0 total=0"


def test_run_leaves_fixture_unchanged(tmp_path: Path) -> None:
    golden = tmp_path / "golden"
    _write_de_pass(golden / "de" / "clean")
    before = _snapshot(golden)
    last_run = tmp_path / "last-run.json"
    first = _invoke("run", golden, last_run)
    middle = _snapshot(golden)
    second = _invoke("run", golden, last_run)
    after = _snapshot(golden)
    assert first.returncode == 0
    assert second.returncode == 0
    assert before == middle == after


def test_run_and_report_work_offline(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def _refuse_network(*_args: object, **_kwargs: object) -> None:
        raise OSError("rede bloqueada")

    monkeypatch.setattr(socket, "create_connection", _refuse_network)
    monkeypatch.setattr(socket.socket, "connect", _refuse_network)
    golden = tmp_path / "empty"
    golden.mkdir()
    args = ["--contract", str(CONTRACT), "--golden", str(golden)]
    last_run = tmp_path / "last-run.json"
    assert main(["run", *args, "--last-run", str(last_run)]) == 1
    assert main(["report", *args]) == 0
    assert last_run.is_file()
    captured = capsys.readouterr()
    assert captured.out.strip() == "matched=0 total=0"
