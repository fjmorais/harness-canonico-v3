"""Caso congelado: case.yaml mais a mini-árvore ao lado."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from config.eval_gate.yaml_loader import MinimalYamlError, load_mapping

_EXPECTATIONS = frozenset({"pass", "fail"})
_SURFACE_KEYS = ("cli_verbs", "yaml_public_keys", "pytest_nodeids")


@dataclass(frozen=True, slots=True)
class Surface:
    """Superfície declarada no caso de refactor."""

    cli_verbs: tuple[str, ...]
    yaml_public_keys: tuple[str, ...]
    pytest_nodeids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class EvalCase:
    """Um caso descoberto. ``readable`` falso falha as asserções."""

    case_id: str
    rubric: str
    expect: str
    assertions: tuple[str, ...]
    root: Path
    surface: Surface | None
    readable: bool


def discover_case_dirs(golden: Path) -> tuple[Path, ...]:
    """Diretórios que contêm ``case.yaml``. Ausência da suíte é lista vazia."""
    if not golden.exists():
        return ()
    if (golden / "case.yaml").is_file():
        return (golden,)
    found = [path.parent for path in golden.rglob("case.yaml") if path.is_file()]
    return tuple(sorted(found, key=lambda item: item.as_posix()))


def load_case(case_dir: Path) -> EvalCase:
    """Lê o caso. YAML ilegível vira caso não legível, sem exceção."""
    try:
        data = load_mapping(case_dir / "case.yaml")
        return _case_from_mapping(case_dir, data)
    except (OSError, UnicodeError, MinimalYamlError, ValueError):
        return _unreadable(case_dir)


def _case_from_mapping(case_dir: Path, data: Mapping[str, object]) -> EvalCase:
    case_id = _require_string(data, "id")
    rubric = _require_string(data, "rubric")
    expect = _require_string(data, "expect")
    if expect not in _EXPECTATIONS:
        raise ValueError(f"expect inválido: {expect}")
    assertions = _require_string_list(data, "assertions")
    surface = _surface_from(data.get("surface"))
    return EvalCase(
        case_id=case_id,
        rubric=rubric,
        expect=expect,
        assertions=assertions,
        root=case_dir,
        surface=surface,
        readable=True,
    )


def _surface_from(raw: object) -> Surface | None:
    if raw is None:
        return None
    if not isinstance(raw, dict):
        raise ValueError("surface deve ser mapping")
    values = {key: _require_string_list(raw, key) for key in _SURFACE_KEYS}
    return Surface(
        cli_verbs=values["cli_verbs"],
        yaml_public_keys=values["yaml_public_keys"],
        pytest_nodeids=values["pytest_nodeids"],
    )


def _unreadable(case_dir: Path) -> EvalCase:
    return EvalCase(
        case_id=case_dir.name,
        rubric="",
        expect="",
        assertions=(),
        root=case_dir,
        surface=None,
        readable=False,
    )


def _require_string(data: Mapping[str, object], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} deve ser string não vazia")
    return value.strip()


def _require_string_list(data: Mapping[str, object], key: str) -> tuple[str, ...]:
    value = data.get(key)
    if not isinstance(value, list) or not value:
        raise ValueError(f"{key} deve ser lista não vazia")
    if not all(isinstance(item, str) and item.strip() for item in value):
        raise ValueError(f"{key} deve conter somente strings não vazias")
    return tuple(item.strip() for item in value)
