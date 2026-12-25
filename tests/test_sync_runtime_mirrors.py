"""Sincronização não destrutiva de skills em árvore temporária."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

_MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "sync_runtime_mirrors.py"
_SPEC = importlib.util.spec_from_file_location("sync_runtime_mirrors", _MODULE_PATH)
assert _SPEC is not None and _SPEC.loader is not None
sync_runtime_mirrors = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = sync_runtime_mirrors
_SPEC.loader.exec_module(sync_runtime_mirrors)


def _repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / ".cursor" / "skills").mkdir(parents=True)
    (repo / ".claude" / "skills").mkdir(parents=True)
    return repo


def _write(root: Path, relative: str, content: bytes) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)


def _seed_skills(repo: Path) -> dict[str, bytes]:
    source = repo / ".cursor" / "skills"
    files = {
        "alpha/SKILL.md": b"alpha-skill\n",
        "alpha/nested/keep.txt": b"manter\n",
        "beta/SKILL.md": b"beta-skill\n",
        "gamma/refs/nota.md": b"gamma\n",
    }
    for relative, content in files.items():
        _write(source, relative, content)
    return files


def _snapshot(root: Path) -> dict[str, bytes]:
    if not root.exists():
        return {}
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file() and not path.is_symlink()
    }


def test_copia_todas_as_skills(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    _seed_skills(repo)
    assert sync_runtime_mirrors.main(["--repo", str(repo)]) == 0
    dest = repo / ".claude" / "skills"
    assert {path.name for path in dest.iterdir() if path.is_dir()} == {
        "alpha",
        "beta",
        "gamma",
    }


def test_paridade_byte_a_byte(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    files = _seed_skills(repo)
    assert sync_runtime_mirrors.main(["--repo", str(repo)]) == 0
    dest = repo / ".claude" / "skills"
    for relative, content in files.items():
        assert (dest / relative).read_bytes() == content


def test_exclui_caches(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    source = repo / ".cursor" / "skills"
    _write(source, "alpha/nested/keep.txt", b"manter\n")
    _write(source, "alpha/__pycache__/mod.pyc", b"cache\n")
    _write(source, "alpha/.pytest_cache/state", b"pytest\n")
    _write(source, "alpha/.mypy_cache/cache.json", b"mypy\n")
    _write(source, "alpha/.ruff_cache/cache.json", b"ruff\n")
    _write(source, "alpha/nested/__pycache__/x.pyc", b"nested\n")
    _write(source, "alpha/nested/mod.pyc", b"solto\n")
    assert sync_runtime_mirrors.main(["--repo", str(repo)]) == 0
    dest = repo / ".claude" / "skills"
    assert (dest / "alpha" / "nested" / "keep.txt").read_bytes() == b"manter\n"
    assert not (dest / "alpha" / "__pycache__").exists()
    assert not (dest / "alpha" / ".pytest_cache").exists()
    assert not (dest / "alpha" / ".mypy_cache").exists()
    assert not (dest / "alpha" / ".ruff_cache").exists()
    assert not (dest / "alpha" / "nested" / "__pycache__").exists()
    assert not (dest / "alpha" / "nested" / "mod.pyc").exists()


def test_preserva_arquivo_exclusivo_do_destino(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    _seed_skills(repo)
    dest = repo / ".claude" / "skills"
    _write(dest, "beta/somente-claude.txt", b"exclusivo\n")
    _write(dest, "skill-so-no-espelho/nota.txt", b"fica\n")
    assert sync_runtime_mirrors.main(["--repo", str(repo)]) == 0
    assert (dest / "beta" / "somente-claude.txt").read_bytes() == b"exclusivo\n"
    assert (dest / "skill-so-no-espelho" / "nota.txt").read_bytes() == b"fica\n"
    assert (dest / "beta" / "SKILL.md").read_bytes() == b"beta-skill\n"


def test_segunda_execucao_idempotente(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    _seed_skills(repo)
    assert sync_runtime_mirrors.main(["--repo", str(repo)]) == 0
    dest = repo / ".claude" / "skills"
    before = _snapshot(dest)
    mtimes = {path: path.stat().st_mtime_ns for path in dest.rglob("*") if path.is_file()}
    assert sync_runtime_mirrors.main(["--repo", str(repo)]) == 0
    assert _snapshot(dest) == before
    after = {path: path.stat().st_mtime_ns for path in dest.rglob("*") if path.is_file()}
    assert after == mtimes


def test_check_retorna_zero_quando_igual(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    _seed_skills(repo)
    assert sync_runtime_mirrors.main(["--repo", str(repo)]) == 0
    before = _snapshot(repo / ".claude" / "skills")
    assert sync_runtime_mirrors.main(["--repo", str(repo), "--check"]) == 0
    assert _snapshot(repo / ".claude" / "skills") == before


def test_check_retorna_um_quando_diverge(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    _seed_skills(repo)
    assert sync_runtime_mirrors.main(["--repo", str(repo)]) == 0
    dest_file = repo / ".claude" / "skills" / "alpha" / "SKILL.md"
    dest_file.write_bytes(b"alterado\n")
    before = dest_file.read_bytes()
    assert sync_runtime_mirrors.main(["--repo", str(repo), "--check"]) == 1
    assert dest_file.read_bytes() == before


def test_recusa_destino_fora_do_repositorio(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    _seed_skills(repo)
    outside = tmp_path / "fora"
    code = sync_runtime_mirrors.main(["--repo", str(repo), "--dest", str(outside)])
    assert code == 2
    assert not outside.exists()


def test_recusa_symlink_que_escapa(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    source = repo / ".cursor" / "skills" / "alpha"
    source.mkdir(parents=True)
    _write(source, "ok.txt", b"ok\n")
    fora_da_skill = tmp_path / "fora-da-skill.txt"
    fora_da_skill.write_bytes(b"conteudo-externo\n")
    (source / "link.txt").symlink_to(fora_da_skill)
    code = sync_runtime_mirrors.main(["--repo", str(repo)])
    assert code == 2
    assert fora_da_skill.read_bytes() == b"conteudo-externo\n"
    assert not (repo / ".claude" / "skills" / "alpha").exists()


def test_recusa_origem_e_destino_iguais(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    skills = repo / ".cursor" / "skills"
    _write(skills, "alpha/SKILL.md", b"alpha\n")
    code = sync_runtime_mirrors.main(
        ["--repo", str(repo), "--source", str(skills), "--dest", str(skills)]
    )
    assert code == 2
    alias = repo / "alias-skills"
    alias.symlink_to(skills)
    code_alias = sync_runtime_mirrors.main(
        ["--repo", str(repo), "--source", str(skills), "--dest", str(alias)]
    )
    assert code_alias == 2
    assert (skills / "alpha" / "SKILL.md").read_bytes() == b"alpha\n"


def test_origem_fora_do_repositorio_nao_copia(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    outside = tmp_path / "origem"
    _write(outside, "alpha/SKILL.md", b"de-fora\n")
    with pytest.raises(sync_runtime_mirrors.MirrorRefused, match="origem fora"):
        sync_runtime_mirrors.build_service().sync(
            outside,
            repo / ".claude" / "skills",
            repo,
        )
    assert not (repo / ".claude" / "skills" / "alpha").exists()
