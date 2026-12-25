"""Grava o arquivo que o Cursor lê. Não sobe processo e não invoca a tool."""

from __future__ import annotations

import json
from pathlib import Path

EXTRA_NAMES: tuple[str, ...] = ("context7", "postgres")


class ExtrasError(ValueError):
    """Catálogo ilegível. A mensagem pública não inclui o corpo do arquivo."""


class ExtrasMount:
    """Escolhe servidores do catálogo e grava só esses no destino."""

    def __init__(self, catalog_path: Path) -> None:
        self._catalog_path = catalog_path

    def apply(self, dest: Path, requested: tuple[str, ...]) -> tuple[str, ...]:
        """Grava só as extras pedidas, na ordem do catálogo."""
        definitions = self._definitions()
        selected = tuple(
            name for name in EXTRA_NAMES if name in requested and name in definitions
        )
        servers = {name: definitions[name] for name in selected}
        _write(dest, servers)
        return tuple(servers)

    def clear(self, dest: Path) -> None:
        """Volta o destino ao estado desligado."""
        _write(dest, {})

    def _definitions(self) -> dict[str, object]:
        try:
            payload = json.loads(self._catalog_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ExtrasError("catálogo de extras ilegível") from exc
        if not isinstance(payload, dict):
            raise ExtrasError("catálogo de extras ilegível")
        definitions: dict[str, object] = {}
        for name in EXTRA_NAMES:
            block = payload.get(name)
            if isinstance(block, dict):
                definitions[name] = block
        return definitions


def _write(dest: Path, servers: dict[str, object]) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps({"mcpServers": servers}, indent=2, ensure_ascii=False) + "\n"
    dest.write_text(text, encoding="utf-8")
