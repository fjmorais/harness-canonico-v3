"""Merge por chave da seção ``## Context``. Chave ausente mantém o default."""

from __future__ import annotations

from typing import Mapping

from config.context_builder.contract import CATALOG_KEYS, PhaseCatalog, string_list
from config.context_builder.yaml_io import MinimalYamlError, load_mapping_text

_HEADING = "## Context"


def select_for_task(catalog: PhaseCatalog, task_text: str) -> PhaseCatalog:
    """Aplica o bloco de contexto. Seção ausente devolve o catálogo intacto."""
    block = _context_block(task_text)
    if block is None or not block.strip():
        return catalog
    try:
        parsed = _load_block(block)
    except (MinimalYamlError, OSError, ValueError) as exc:
        raise ValueError(f"seção Context inválida: {exc}") from exc
    overrides = _overrides(parsed)
    if not overrides:
        return catalog
    if "tools" in overrides:
        overrides["tools"] = restrict_tools(catalog.tools, overrides["tools"])
    return catalog.replacing(**overrides)


def restrict_tools(
    phase_tools: tuple[str, ...],
    requested: tuple[str, ...],
) -> tuple[str, ...]:
    """A tarefa estreita a fase. Não acrescenta ferramenta fora da lista."""
    if not requested:
        raise ValueError("a tarefa precisa listar ao menos uma ferramenta da fase")
    allowed = set(phase_tools)
    extra = [name for name in requested if name not in allowed]
    if extra:
        names = ", ".join(extra)
        raise ValueError(f"a fase não permite: {names}")
    chosen = set(requested)
    return tuple(name for name in phase_tools if name in chosen)


def _context_block(task_text: str) -> str | None:
    lines = task_text.splitlines()
    start: int | None = None
    for index, line in enumerate(lines):
        if line.strip() == _HEADING:
            start = index + 1
            break
    if start is None:
        return None
    body: list[str] = []
    for line in lines[start:]:
        stripped = line.strip()
        if stripped.startswith("## ") and stripped != _HEADING:
            break
        body.append(line)
    return "\n".join(body)


def _load_block(block: str) -> Mapping[str, object]:
    loaded = load_mapping_text(block)
    if not isinstance(loaded, dict):
        raise ValueError("seção Context deve ser mapping")
    return loaded


def _overrides(data: Mapping[str, object]) -> dict[str, tuple[str, ...]]:
    unknown = sorted(key for key in data if key not in CATALOG_KEYS)
    if unknown:
        names = ", ".join(unknown)
        raise ValueError(f"chave desconhecida na seção Context: {names}")
    overrides: dict[str, tuple[str, ...]] = {}
    for key in CATALOG_KEYS:
        if key not in data:
            continue
        overrides[key] = string_list(data[key], f"Context.{key}", allow_empty=True)
    return overrides
