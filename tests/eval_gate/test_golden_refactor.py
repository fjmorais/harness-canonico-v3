"""Task 121 — suíte congelada da rubrica refactor, uma árvore só."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = resolve_contract("eval-gate.yaml")
GOLDEN = REPO_ROOT / "tests" / "eval_golden" / "refactor"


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
        text = f"\n{path.read_text(encoding='utf-8')}\n"
        if "\nexpect: pass\n" in text:
            found.add("pass")
        if "\nexpect: fail\n" in text:
            found.add("fail")
    return found


def test_refactor_has_three_cases_and_both_polarities() -> None:
    cases = sorted(GOLDEN.glob("*/case.yaml"))
    assert len(cases) >= 3
    assert _expects() == {"pass", "fail"}
    result = _run(GOLDEN)
    assert result.returncode == 0, result.stderr or result.stdout


def test_refactor_pass_matches_declared_surface() -> None:
    text = (GOLDEN / "pass-surface" / "case.yaml").read_text(encoding="utf-8")
    assert "surface:" in text
    for key in ("cli_verbs", "yaml_public_keys", "pytest_nodeids"):
        assert key in text
    result = _run(GOLDEN / "pass-surface")
    assert result.returncode == 0, result.stderr or result.stdout


def test_refactor_expected_fail_matching_surface_is_divergence(tmp_path: Path) -> None:
    dest = tmp_path / "pass-as-fail"
    shutil.copytree(GOLDEN / "pass-surface", dest)
    case_path = dest / "case.yaml"
    case_path.write_text(
        case_path.read_text(encoding="utf-8").replace("expect: pass", "expect: fail"),
        encoding="utf-8",
    )
    result = _run(dest)
    assert result.returncode == 1, result.stderr or result.stdout


def test_refactor_case_is_single_tree() -> None:
    cases = list(GOLDEN.glob("*/case.yaml"))
    assert cases
    for case_yaml in cases:
        root = case_yaml.parent
        assert not (root / "before").exists()
        assert not any(path.name == "before" for path in root.rglob("*"))
