"""Contrato tipado e imutável do context-builder."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from config.context_builder.yaml_io import load_mapping

PHASE_IDS: tuple[int, ...] = (0, 1, 2, 3, 4)
CATALOG_KEYS: tuple[str, ...] = ("kb", "skills", "tools", "sources")


@dataclass(frozen=True, slots=True)
class PhaseCatalog:
    """Listas de uma fase. Tuplas vazias são o default explícito de 'nenhum'."""

    kb: tuple[str, ...]
    skills: tuple[str, ...]
    tools: tuple[str, ...]
    sources: tuple[str, ...]

    def replacing(self, **overrides: tuple[str, ...]) -> PhaseCatalog:
        """Devolve um catálogo novo só com as chaves informadas trocadas."""
        unknown = set(overrides) - set(CATALOG_KEYS)
        if unknown:
            names = ", ".join(sorted(unknown))
            raise ValueError(f"chave de catálogo desconhecida: {names}")
        return PhaseCatalog(
            kb=overrides.get("kb", self.kb),
            skills=overrides.get("skills", self.skills),
            tools=overrides.get("tools", self.tools),
            sources=overrides.get("sources", self.sources),
        )


@dataclass(frozen=True, slots=True)
class ContextBuilderContract:
    """Fonte normativa carregada de ``context-builder.yaml``."""

    version: int
    phases: Mapping[int, PhaseCatalog]

    def phase(self, phase_id: int) -> PhaseCatalog:
        """Devolve o catálogo da fase. Fase fora de 0–4 levanta ``ValueError``."""
        try:
            return self.phases[phase_id]
        except KeyError as exc:
            raise ValueError(f"fase desconhecida: {phase_id}") from exc

    @classmethod
    def load(cls, path: Path | str) -> ContextBuilderContract:
        """Carrega e valida o contrato. Contrato inválido levanta ``ValueError``."""
        return cls.from_mapping(load_mapping(Path(path)))

    @classmethod
    def from_mapping(cls, data: Mapping[str, object]) -> ContextBuilderContract:
        """Valida um mapping no boundary e cria o contrato imutável."""
        version = _require_positive_int(data, "version", "version")
        phases_raw = _require_mapping(data, "phases", "phases")
        phases = _build_phases(phases_raw)
        return cls(version=version, phases=phases)


def _build_phases(data: Mapping[str, object]) -> dict[int, PhaseCatalog]:
    phases: dict[int, PhaseCatalog] = {}
    for key, raw in data.items():
        phase_id = _phase_id(key, "phases")
        catalog = _build_catalog(_as_mapping(raw, f"phases.{phase_id}"), phase_id)
        phases[phase_id] = catalog
    missing = [str(phase_id) for phase_id in PHASE_IDS if phase_id not in phases]
    if missing:
        raise ValueError("phases deve incluir as fases 0–4 (faltando: " + ", ".join(missing) + ")")
    extra = sorted(set(phases) - set(PHASE_IDS))
    if extra:
        names = ", ".join(str(item) for item in extra)
        raise ValueError(f"fase desconhecida: {names}")
    return phases


def _build_catalog(data: Mapping[str, object], phase_id: int) -> PhaseCatalog:
    prefix = f"phases.{phase_id}"
    return PhaseCatalog(
        kb=_require_string_list(data, "kb", f"{prefix}.kb", allow_empty=True),
        skills=_require_string_list(data, "skills", f"{prefix}.skills", allow_empty=True),
        tools=_require_string_list(data, "tools", f"{prefix}.tools", allow_empty=False),
        sources=_require_string_list(data, "sources", f"{prefix}.sources", allow_empty=True),
    )


def _phase_id(key: object, path: str) -> int:
    if isinstance(key, bool):
        raise ValueError(f"{path} deve usar fases 0–4")
    if isinstance(key, int):
        return key
    if isinstance(key, str) and key.strip().isdigit():
        return int(key.strip())
    raise ValueError(f"{path} deve usar fases 0–4")


def _as_mapping(value: object, path: str) -> Mapping[str, object]:
    if not isinstance(value, dict):
        raise ValueError(f"{path} deve ser mapping")
    if not all(isinstance(key, str) for key in value):
        raise ValueError(f"{path} deve ter somente chaves string")
    return value


def _require_mapping(data: Mapping[str, object], key: str, path: str) -> Mapping[str, object]:
    raw = data.get(key)
    if raw is None:
        raise ValueError(f"{path} deve ser mapping não vazio")
    mapping = _as_mapping(raw, path)
    if not mapping:
        raise ValueError(f"{path} deve ser mapping não vazio")
    return mapping


def _require_positive_int(data: Mapping[str, object], key: str, path: str) -> int:
    value = data.get(key)
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise ValueError(f"{path} deve ser inteiro positivo")
    return value


def string_list(value: object, path: str, *, allow_empty: bool) -> tuple[str, ...]:
    """Normaliza uma lista do contrato ou do bloco ``## Context``."""
    items = _coerce_list(value, path)
    if not allow_empty and not items:
        raise ValueError(f"{path} deve ser lista não vazia")
    cleaned: list[str] = []
    for item in items:
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"{path} deve conter somente strings não vazias")
        cleaned.append(item.strip())
    return tuple(cleaned)


def _require_string_list(
    data: Mapping[str, object],
    key: str,
    path: str,
    *,
    allow_empty: bool,
) -> tuple[str, ...]:
    if key not in data:
        raise ValueError(f"{path} deve ser lista")
    return string_list(data[key], path, allow_empty=allow_empty)


def _coerce_list(value: object, path: str) -> list[object]:
    """Aceita lista YAML ou o escalar ``[]`` do loader mínimo."""
    if value == "[]":
        return []
    if isinstance(value, list):
        return list(value)
    raise ValueError(f"{path} deve ser lista")
