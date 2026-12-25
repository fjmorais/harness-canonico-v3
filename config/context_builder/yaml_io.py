"""Boundary YAML do contrato context-builder. Não importa o kernel de memória."""

from __future__ import annotations

from typing import Any

from config.git_hygiene.yaml_loader import MinimalYamlError, _parse_block, load_mapping

__all__ = ["MinimalYamlError", "load_mapping", "load_mapping_text"]


def load_mapping_text(text: str) -> dict[str, Any]:
    """Carrega um mapping YAML a partir do texto, sem arquivo temporário."""
    root, _end = _parse_block(text.splitlines(), 0, 0)
    if not isinstance(root, dict):
        raise MinimalYamlError("root deve ser mapping")
    return root
