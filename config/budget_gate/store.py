"""Leitura e escrita do JSON inteiro. Sem mutex."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class IllegibleStore(ValueError):
    """JSON ausente de forma ilegível, ou bytes que não são um objeto."""


def read_object(path: Path) -> dict[str, Any] | None:
    """``None`` se o arquivo não existe. Ilegível levanta ``IllegibleStore``."""
    if not path.is_file():
        return None
    try:
        raw = path.read_text(encoding="utf-8")
        payload = json.loads(raw)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise IllegibleStore(str(path)) from exc
    if not isinstance(payload, dict):
        raise IllegibleStore(str(path))
    return payload


def write_object(path: Path, payload: dict[str, Any]) -> None:
    """Substitui o arquivo inteiro. O resultado é JSON de objeto."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    path.write_text(text + "\n", encoding="utf-8")
