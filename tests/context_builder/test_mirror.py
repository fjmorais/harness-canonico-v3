"""Task 112 — espelho opcional em .cursor/projetos na mesma chamada."""

from __future__ import annotations

from pathlib import Path

from tests.context_builder.test_render import _render, _stage_root
from tests.context_builder.test_write import _write


def _claude(root: Path, slug: str, name: str) -> Path:
    return root / ".claude" / "projetos" / slug / name


def _cursor(root: Path, slug: str, name: str) -> Path:
    return root / ".cursor" / "projetos" / slug / name


def test_mirror_writes_both_trees(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    (root / ".cursor" / "projetos").mkdir(parents=True)
    code_render, _out_r, err_r = _render(root, "1", "espelho")
    assert code_render == 0, err_r
    code_write, _out_w, err_w = _write(root, slug="espelho")
    assert code_write == 0, err_w
    for name in ("context-manifest.yaml", "HANDOFF.md"):
        claude = _claude(root, "espelho", name)
        cursor = _cursor(root, "espelho", name)
        assert claude.is_file()
        assert cursor.is_file()
        assert claude.read_bytes() == cursor.read_bytes()


def test_missing_cursor_tree_exits_0(tmp_path: Path) -> None:
    root = _stage_root(tmp_path)
    assert not (root / ".cursor" / "projetos").exists()
    code_render, _out_r, err_r = _render(root, "1", "so-claude")
    code_write, _out_w, err_w = _write(root, slug="so-claude")
    assert code_render == 0, err_r
    assert code_write == 0, err_w
    assert _claude(root, "so-claude", "context-manifest.yaml").is_file()
    assert _claude(root, "so-claude", "HANDOFF.md").is_file()
    assert not _cursor(root, "so-claude", "context-manifest.yaml").exists()
    assert not _cursor(root, "so-claude", "HANDOFF.md").exists()
