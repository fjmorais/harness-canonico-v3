"""Task 138 — seed do perfil com marca, sufixo e pii_allow; re-install KEEP."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from config.agent_policies.profile import load_project_profile

REPO_ROOT = Path(__file__).resolve().parents[2]
INSTALL_SCRIPT = (
    REPO_ROOT / ".claude" / "skills" / "install-harness" / "scripts" / "install_harness.py"
)


def _install(target: Path) -> subprocess.CompletedProcess[str]:
    target.mkdir(parents=True, exist_ok=True)
    (target / "pyproject.toml").write_text("[project]\nname='filho'\n", encoding="utf-8")
    return subprocess.run(
        [
            sys.executable,
            str(INSTALL_SCRIPT),
            str(target),
            "--canonical",
            str(REPO_ROOT),
            "--yes",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_fresh_profile_has_three_keys(tmp_path: Path) -> None:
    target = tmp_path / "filho"
    proc = _install(target)
    assert proc.returncode == 0, proc.stderr or proc.stdout
    profile = target / ".harness" / "policies" / "project_profile.yaml"
    text = profile.read_text(encoding="utf-8")
    assert "prod_markers:" in text
    assert "catalog_suffix:" in text
    assert "pii_allow:" in text
    loaded = load_project_profile(profile)
    assert loaded.prod_markers == ("prod", "production")
    assert loaded.catalog_suffix == "_prod"
    assert loaded.pii_allow == ()
    assert "airflow" not in loaded.extra_families
    assert "databricks-uc" not in loaded.extra_families


def test_reinstall_keeps_profile(tmp_path: Path) -> None:
    target = tmp_path / "filho-re"
    first = _install(target)
    assert first.returncode == 0, first.stderr or first.stdout
    profile = target / ".harness" / "policies" / "project_profile.yaml"
    profile.write_text(
        "families:\n"
        "  - cloud-cli-extra\n"
        "prod_markers:\n"
        "  - live\n"
        "catalog_suffix: _live\n"
        "pii_allow:\n"
        "  - ok/*\n",
        encoding="utf-8",
    )
    second = _install(target)
    assert second.returncode == 0, second.stderr or second.stdout
    saved = profile.read_text(encoding="utf-8")
    assert "cloud-cli-extra" in saved
    assert "live" in saved
    assert "_live" in saved
    assert "ok/*" in saved
    loaded = load_project_profile(profile)
    assert loaded.prod_markers == ("live",)
    assert loaded.catalog_suffix == "_live"
    assert loaded.pii_allow == ("ok/*",)


def test_install_copies_pii_scan_both_runtimes(tmp_path: Path) -> None:
    target = tmp_path / "filho-skill"
    proc = _install(target)
    assert proc.returncode == 0, proc.stderr or proc.stdout
    claude = target / ".claude" / "skills" / "pii-scan" / "SKILL.md"
    cursor = target / ".cursor" / "skills" / "pii-scan" / "SKILL.md"
    assert claude.is_file()
    assert cursor.is_file()
    for path in (claude, cursor):
        assert "config.agent_policies.pii_scan" in path.read_text(encoding="utf-8")
