"""Paths do estado local ``.harness/budget/``."""

from __future__ import annotations

from pathlib import Path

DEFAULT_RELATIVE_ROOT = Path(".harness") / "budget"


def budget_root(root: Path | None) -> Path:
    """Diretório de estado. ``None`` usa ``.harness/budget`` no cwd."""
    if root is None:
        return DEFAULT_RELATIVE_ROOT
    return root


def session_path(root: Path) -> Path:
    return root / "session.json"


def pointer_path(root: Path) -> Path:
    return root / "active-slug"


def allow_once_path(root: Path) -> Path:
    """Carimbo de uma passagem. Gitignored com o resto de ``.harness/budget/``."""
    return root / "allow-once"


def slug_ledger_path(root: Path, slug: str) -> Path:
    return root / "slugs" / f"{slug}.json"
