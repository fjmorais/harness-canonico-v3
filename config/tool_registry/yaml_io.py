"""Boundary YAML deste kernel. Não importa outro kernel de gate."""

from __future__ import annotations

from config.git_hygiene.yaml_loader import MinimalYamlError, _parse_block

__all__ = ["MinimalYamlError", "load_mapping_text"]


def load_mapping_text(text: str) -> dict[str, object]:
    """Carrega um mapping a partir do texto já lido."""
    root, _end = _parse_block(text.splitlines(), 0, 0)
    if not isinstance(root, dict):
        raise MinimalYamlError("root must be a mapping")
    return dict(root)
