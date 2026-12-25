"""Task 136 — pii-scan no diff preparado, valor mascarado, sem git hook."""

from __future__ import annotations

import subprocess
from pathlib import Path

from config.agent_policies.pii_scan import scan_repo
from config.agent_policies.profile import load_project_profile

REPO_ROOT = Path(__file__).resolve().parents[2]
_CPF = "123.456.789-09"
_EMAIL = "ana@example.com"
_OTHER = "outro@example.com"
_SECRET = "SEGREDO_UNICO_136_NAO_IMPRIMIR"


def _git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", *args],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )


def _repo(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    _git(path, "init")
    _git(path, "config", "user.email", "dev@local.test")
    _git(path, "config", "user.name", "Dev")
    return path


def test_cpf_fails_masked(tmp_path: Path) -> None:
    repo = _repo(tmp_path / "repo")
    (repo / "cadastro.txt").write_text(f"cpf {_CPF}\n", encoding="utf-8")
    _git(repo, "add", "cadastro.txt")
    code, output = scan_repo(repo, allow=())
    assert code == 1
    assert "cadastro.txt" in output
    assert "cpf" in output.lower()
    assert "***.***.***-**" in output
    assert _CPF not in output


def test_email_fails_masked(tmp_path: Path) -> None:
    repo = _repo(tmp_path / "repo")
    (repo / "contato.txt").write_text(f"mail {_EMAIL}\n", encoding="utf-8")
    _git(repo, "add", "contato.txt")
    code, output = scan_repo(repo, allow=())
    assert code == 1
    assert "contato.txt" in output
    assert "email" in output.lower()
    assert "***@***" in output
    assert _EMAIL not in output


def test_empty_diff_passes(tmp_path: Path) -> None:
    repo = _repo(tmp_path / "repo")
    code, output = scan_repo(repo, allow=())
    assert code == 0
    assert output.strip() == ""


def test_git_failure_exits_1_without_content(tmp_path: Path) -> None:
    repo = tmp_path / "nao-git"
    repo.mkdir()
    (repo / "nota.txt").write_text(_SECRET + "\n", encoding="utf-8")
    code, output = scan_repo(repo, allow=())
    assert code == 1
    lowered = output.lower()
    assert "não pôde ser lido" in lowered or "nao pode ser lido" in lowered
    assert _SECRET not in output
    assert "nota.txt" not in output


def test_allowlist_glob_and_empty_default(tmp_path: Path) -> None:
    repo = _repo(tmp_path / "repo")
    (repo / "tests").mkdir()
    (repo / "tests" / "amostra.txt").write_text(_EMAIL + "\n", encoding="utf-8")
    (repo / "ok").mkdir()
    (repo / "ok" / "nota.txt").write_text(_OTHER + "\n", encoding="utf-8")
    _git(repo, "add", ".")

    empty = tmp_path / "vazio.yaml"
    empty.write_text("families:\n", encoding="utf-8")
    code, output = scan_repo(repo, allow=load_project_profile(empty).pii_allow)
    assert code == 1
    assert "tests/amostra.txt" in output
    assert _EMAIL not in output

    custom = tmp_path / "perfil.yaml"
    custom.write_text("pii_allow:\n  - ok/*\n", encoding="utf-8")
    code2, output2 = scan_repo(repo, allow=load_project_profile(custom).pii_allow)
    assert code2 == 1
    assert "tests/amostra.txt" in output2
    assert "ok/nota.txt" not in output2
    assert _EMAIL not in output2
    assert _OTHER not in output2


def test_skill_dual_runtime_not_a_hook() -> None:
    claude = REPO_ROOT / ".claude" / "skills" / "pii-scan" / "SKILL.md"
    cursor = REPO_ROOT / ".cursor" / "skills" / "pii-scan" / "SKILL.md"
    assert claude.is_file()
    assert cursor.is_file()
    for path in (claude, cursor):
        text = path.read_text(encoding="utf-8")
        assert "config.agent_policies.pii_scan" in text
        assert "git diff --cached" in text
    hook = (REPO_ROOT / ".githooks" / "pre-commit").read_text(encoding="utf-8")
    assert "pii-scan" not in hook
    assert "pii_scan" not in hook
