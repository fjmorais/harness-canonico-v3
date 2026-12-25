"""Contrato tipado e imutável do eval-gate."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from config.eval_gate.yaml_loader import load_mapping

CLOSED_RUBRICS: tuple[str, ...] = ("de", "infra", "refactor")

CLOSED_ASSERTIONS: Mapping[str, tuple[str, ...]] = {
    "de": (
        "no_live_sdk_import",
        "no_secret_literal",
        "rule_id_in_norm",
    ),
    "infra": (
        "dual_tree_mirror",
        "stack_map_entry",
        "seed_flag_matches_template",
    ),
    "refactor": (
        "cli_verbs",
        "yaml_public_keys",
        "pytest_nodeids",
    ),
}

SURFACE_ON_CASE: Mapping[str, bool] = {
    "de": False,
    "infra": False,
    "refactor": True,
}

_ROOT_KEYS = frozenset({"version", "rubrics", "watched"})
_RUBRIC_KEYS = frozenset({"assertions", "surface_on_case"})


@dataclass(frozen=True, slots=True)
class RubricContract:
    """Lista fechada de asserções de uma rubrica."""

    name: str
    assertions: tuple[str, ...]
    surface_on_case: bool


@dataclass(frozen=True, slots=True)
class EvalGateContract:
    """Fonte normativa carregada de ``eval-gate.yaml``."""

    version: int
    rubrics: tuple[RubricContract, ...]
    watched: tuple[str, ...] = ()

    @classmethod
    def load(cls, path: Path | str) -> EvalGateContract:
        """Carrega e valida o contrato. Contrato inválido levanta ``ValueError``."""
        return cls.from_mapping(load_mapping(Path(path)))

    @classmethod
    def from_mapping(cls, data: Mapping[str, object]) -> EvalGateContract:
        """Valida um mapping no boundary e cria o contrato imutável."""
        extra = [key for key in data if key not in _ROOT_KEYS]
        if extra:
            raise ValueError("chave desconhecida: " + ", ".join(extra))
        version = _require_positive_int(data, "version", "version")
        raw_rubrics = _require_non_empty_mapping(data, "rubrics", "rubrics")
        rubrics = _build_rubrics(raw_rubrics)
        watched: tuple[str, ...] = ()
        if "watched" in data:
            watched = _require_string_list(data, "watched", "watched")
        return cls(version=version, rubrics=rubrics, watched=watched)

    @property
    def rubric_names(self) -> tuple[str, ...]:
        """Nomes das rubricas na ordem do contrato."""
        return tuple(item.name for item in self.rubrics)

    def assertions_of(self, name: str) -> tuple[str, ...]:
        """Asserções permitidas da rubrica."""
        return self._rubric(name).assertions

    def surface_on_case(self, name: str) -> bool:
        """A rubrica exige ``surface`` no caso."""
        return self._rubric(name).surface_on_case

    def _rubric(self, name: str) -> RubricContract:
        for item in self.rubrics:
            if item.name == name:
                return item
        raise ValueError(f"rubrica desconhecida: {name}")


def _build_rubrics(data: Mapping[str, object]) -> tuple[RubricContract, ...]:
    names = tuple(data)
    unknown = [name for name in names if name not in CLOSED_RUBRICS]
    if unknown:
        raise ValueError("rubrica desconhecida: " + ", ".join(unknown))
    missing = [name for name in CLOSED_RUBRICS if name not in data]
    if missing:
        raise ValueError("rubrica ausente: " + ", ".join(missing))
    if names != CLOSED_RUBRICS:
        raise ValueError("rubrics deve listar de, infra, refactor nessa ordem")
    return tuple(_build_rubric(name, data[name]) for name in CLOSED_RUBRICS)


def _build_rubric(name: str, raw: object) -> RubricContract:
    path = f"rubrics.{name}"
    mapping = _as_mapping(raw, path)
    extra = [key for key in mapping if key not in _RUBRIC_KEYS]
    if extra:
        raise ValueError(f"{path} tem chave desconhecida: {', '.join(extra)}")
    assertions = _require_string_list(mapping, "assertions", f"{path}.assertions")
    expected = CLOSED_ASSERTIONS[name]
    unknown = [item for item in assertions if item not in expected]
    if unknown:
        raise ValueError(f"{path}.assertions desconhecida: " + ", ".join(unknown))
    if assertions != expected:
        raise ValueError(
            f"{path}.assertions deve ser exatamente: " + ", ".join(expected)
        )
    surface = _require_bool(mapping, "surface_on_case", f"{path}.surface_on_case")
    if surface is not SURFACE_ON_CASE[name]:
        raise ValueError(f"{path}.surface_on_case deve ser {SURFACE_ON_CASE[name]}")
    return RubricContract(
        name=name,
        assertions=assertions,
        surface_on_case=surface,
    )


def _as_mapping(value: object, path: str) -> Mapping[str, object]:
    if not isinstance(value, dict):
        raise ValueError(f"{path} deve ser mapping")
    if not all(isinstance(key, str) for key in value):
        raise ValueError(f"{path} deve ter somente chaves string")
    return value


def _require_non_empty_mapping(
    data: Mapping[str, object],
    key: str,
    path: str,
) -> Mapping[str, object]:
    raw = data.get(key)
    if raw is None:
        raise ValueError(f"{path} deve ser mapping não vazio")
    mapping = _as_mapping(raw, path)
    if not mapping:
        raise ValueError(f"{path} deve ser mapping não vazio")
    return mapping


def _require_string_list(
    data: Mapping[str, object],
    key: str,
    path: str,
) -> tuple[str, ...]:
    value = data.get(key)
    if not isinstance(value, list) or not value:
        raise ValueError(f"{path} deve ser lista não vazia")
    if not all(isinstance(item, str) and item.strip() for item in value):
        raise ValueError(f"{path} deve conter somente strings não vazias")
    return tuple(item.strip() for item in value)


def _require_bool(data: Mapping[str, object], key: str, path: str) -> bool:
    value = data.get(key)
    if not isinstance(value, bool):
        raise ValueError(f"{path} deve ser booleano")
    return value


def _require_positive_int(data: Mapping[str, object], key: str, path: str) -> int:
    value = data.get(key)
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise ValueError(f"{path} deve ser inteiro positivo")
    return value
