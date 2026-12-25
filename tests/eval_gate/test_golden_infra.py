"""Task 120 — suíte congelada da rubrica infra."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = resolve_contract("eval-gate.yaml")
GOLDEN = REPO_ROOT / "tests" / "eval_golden" / "infra"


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


def test_infra_has_three_cases_and_both_polarities() -> None:
    cases = sorted(GOLDEN.glob("*/case.yaml"))
    assert len(cases) >= 3
    assert _expects() == {"pass", "fail"}
    result = _run(GOLDEN)
    assert result.returncode == 0, result.stderr or result.stdout


def test_infra_pass_holds_three_assertions() -> None:
    case = (GOLDEN / "pass-mirror" / "case.yaml").read_text(encoding="utf-8")
    for assertion_id in (
        "dual_tree_mirror",
        "stack_map_entry",
        "seed_flag_matches_template",
    ):
        assert assertion_id in case
    result = _run(GOLDEN / "pass-mirror")
    assert result.returncode == 0, result.stderr or result.stdout


def test_infra_expected_fail_passing_all_is_divergence(tmp_path: Path) -> None:
    dest = tmp_path / "pass-as-fail"
    shutil.copytree(GOLDEN / "pass-mirror", dest)
    case_path = dest / "case.yaml"
    case_path.write_text(
        case_path.read_text(encoding="utf-8").replace("expect: pass", "expect: fail"),
        encoding="utf-8",
    )
    result = _run(dest)
    assert result.returncode == 1, result.stderr or result.stdout


def test_infra_mirror_maps_md_to_mdc() -> None:
    root = GOLDEN / "pass-mirror"
    claude = sorted((root / ".claude" / "rules").glob("*.md"))
    cursor = sorted((root / ".cursor" / "rules").glob("*.mdc"))
    assert claude
    assert {path.stem for path in claude} == {path.stem for path in cursor}
    assert not list((root / ".cursor" / "rules").glob("*.md"))
    assert not list((root / ".claude" / "rules").glob("*.mdc"))
