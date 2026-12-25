"""Junta styles/shared.css com o CSS do formato. O HTML final continua sendo um arquivo só."""

from __future__ import annotations

from pathlib import Path

FORMATS = frozenset({"deck", "guia", "estudo"})
_STYLES = {"deck": "deck.css", "guia": "guia.css", "estudo": "guia.css"}


class StylesheetBundle:
    def __init__(self, skill_root: Path) -> None:
        self._styles = skill_root / "styles"

    def render(self, formato: str) -> str:
        if formato not in FORMATS:
            raise ValueError(f"formato desconhecido: {formato}")
        shared = (self._styles / "shared.css").read_text(encoding="utf-8").strip()
        specific_name = _STYLES[formato]
        specific = (self._styles / specific_name).read_text(encoding="utf-8").strip()
        return f"/* shared.css */\n{shared}\n\n/* {specific_name} */\n{specific}\n"
