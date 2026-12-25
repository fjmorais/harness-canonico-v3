"""Task 111 — write das quatro seções, recusa de vazio e substituição."""

from __future__ import annotations

import contextlib
from io import StringIO
from pathlib import Path

from config.context_builder.cli import main
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = resolve_contract("context-builder.yaml")


def _write(
    root: Path,
    *,
    decisoes: str = "Decisão um",
    pendencias: str = "Pendência um",
    arquivos: str = "arquivo.py",
    proximo: str = "Seguir",
    phase: str = "1",
    slug: str = "slug-write",
) -> tuple[int, str, str]:
    argv = [
        "write",
        "--slug",
        slug,
        "--phase",
        phase,
        "--root",
        str(root),
        "--contract",
        str(CONTRACT),
        "--decisoes",
        decisoes,
        "--pendencias",
        pendencias,
        "--arquivos",
        arquivos,
        "--proximo",
        proximo,
    ]
    stdout, stderr = StringIO(), StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = main(argv)
    return code, stdout.getvalue(), stderr.getvalue()


def _handoff(root: Path, slug: str = "slug-write") -> Path:
    return root / ".claude" / "projetos" / slug / "HANDOFF.md"


def test_write_persists_four_sections(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    code, _stdout, stderr = _write(root)
    handoff = _handoff(root)
    assert code == 0, stderr
    assert handoff.is_file()
    text = handoff.read_text(encoding="utf-8")
    assert "## Decisões tomadas" in text
    assert "Decisão um" in text
    assert "## Pendências" in text
    assert "Pendência um" in text
    assert "## Arquivos alterados" in text
    assert "arquivo.py" in text
    assert "## Próximo passo" in text
    assert "Seguir" in text


def test_blank_section_exits_1_without_writing(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    code, _stdout, stderr = _write(root, pendencias="   \n  ")
    assert code == 1
    assert not _handoff(root).exists()
    assert "Pendências" in stderr

    code_empty, _stdout_empty, stderr_empty = _write(root, decisoes="")
    assert code_empty == 1
    assert not _handoff(root).exists()
    assert "Decisões tomadas" in stderr_empty


def test_second_write_replaces_file(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    first, _out1, err1 = _write(root, decisoes="primeira")
    assert first == 0, err1
    second, _out2, err2 = _write(root, decisoes="segunda")
    assert second == 0, err2
    text = _handoff(root).read_text(encoding="utf-8")
    assert "segunda" in text
    assert "primeira" not in text
