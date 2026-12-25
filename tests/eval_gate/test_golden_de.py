"""Task 119 — suíte congelada da rubrica DE."""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = resolve_contract("eval-gate.yaml")
GOLDEN = REPO_ROOT / "tests" / "eval_golden" / "de"
_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_CPF = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
_PHONE = re.compile(r"(?:\+55\b|\(\d{2}\)\s*\d{4,5})")


def _run(golden: Path) -> subprocess.CompletedProcess[str]:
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
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def _expects() -> set[str]:
    found: set[str] = set()
    for path in GOLDEN.glob("*/case.yaml"):
        text = path.read_text(encoding="utf-8")
        if "\nexpect: pass\n" in f"\n{text}\n":
            found.add("pass")
        if "\nexpect: fail\n" in f"\n{text}\n":
            found.add("fail")
    return found


def test_de_has_three_cases_and_both_polarities() -> None:
    cases = sorted(GOLDEN.glob("*/case.yaml"))
    assert len(cases) >= 3
    assert _expects() == {"pass", "fail"}
    result = _run(GOLDEN)
    assert result.returncode == 0, result.stderr or result.stdout


def test_de_pass_holds_three_assertions() -> None:
    case = (GOLDEN / "pass-clean" / "case.yaml").read_text(encoding="utf-8")
    for assertion_id in (
        "no_live_sdk_import",
        "no_secret_literal",
        "rule_id_in_norm",
    ):
        assert assertion_id in case
    result = _run(GOLDEN / "pass-clean")
    assert result.returncode == 0, result.stderr or result.stdout


def test_de_expected_fail_passing_all_is_divergence(tmp_path: Path) -> None:
    dest = tmp_path / "pass-as-fail"
    shutil.copytree(GOLDEN / "pass-clean", dest)
    case_path = dest / "case.yaml"
    case_path.write_text(
        case_path.read_text(encoding="utf-8").replace("expect: pass", "expect: fail"),
        encoding="utf-8",
    )
    result = _run(dest)
    assert result.returncode == 1, result.stderr or result.stdout


def test_de_fixtures_have_no_direct_identifier() -> None:
    chunks = [
        path.read_text(encoding="utf-8")
        for path in GOLDEN.rglob("*")
        if path.is_file()
    ]
    text = "\n".join(chunks)
    assert _EMAIL.search(text) is None
    assert _CPF.search(text) is None
    assert _PHONE.search(text) is None


def test_de_unreadable_file_breaks_pass_case(tmp_path: Path) -> None:
    dest = tmp_path / "unreadable"
    shutil.copytree(GOLDEN / "pass-clean", dest)
    (dest / "src" / "blob.bin").write_bytes(b"\xff\xfe")
    result = _run(dest)
    assert result.returncode == 1
