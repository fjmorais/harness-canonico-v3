"""Contrato tipado e imutável do memory-gate."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from config.memory_gate.yaml_loader import load_mapping

REQUIRED_LESSON_FIELDS: tuple[str, ...] = (
    "ts",
    "slug",
    "funcionou",
    "falhou",
    "nao_repetir",
)


@dataclass(frozen=True, slots=True)
class MemoryLimits:
    """Teto do episódio JSONL e corte do prefetch."""

    max_episode_bytes: int
    prefetch_max_lines: int


@dataclass(frozen=True, slots=True)
class LessonSchema:
    """Campos obrigatórios da linha de lição."""

    required_fields: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class MemoryPaths:
    """Nomes dos arquivos sob o diretório do store."""

    sessions_file: str
    semantic_file: str


@dataclass(frozen=True, slots=True)
class MemoryGateContract:
    """Fonte normativa carregada de ``memory-gate.yaml``."""

    version: int
    limits: MemoryLimits
    lesson: LessonSchema
    paths: MemoryPaths

    @classmethod
    def load(cls, path: Path | str) -> MemoryGateContract:
        """Carrega e valida o contrato. Contrato inválido levanta ``ValueError``."""
        return cls.from_mapping(load_mapping(Path(path)))

    @classmethod
    def from_mapping(cls, data: Mapping[str, object]) -> MemoryGateContract:
        """Valida um mapping no boundary e cria o contrato imutável."""
        version = _require_positive_int(data, "version", "version")
        limits = _build_limits(_require_non_empty_mapping(data, "limits", "limits"))
        lesson = _build_lesson(_require_non_empty_mapping(data, "lesson", "lesson"))
        paths = _build_paths(_require_non_empty_mapping(data, "paths", "paths"))
        return cls(version=version, limits=limits, lesson=lesson, paths=paths)


def _build_limits(data: Mapping[str, object]) -> MemoryLimits:
    return MemoryLimits(
        max_episode_bytes=_require_positive_int(
            data, "max_episode_bytes", "limits.max_episode_bytes"
        ),
        prefetch_max_lines=_require_positive_int(
            data, "prefetch_max_lines", "limits.prefetch_max_lines"
        ),
    )


def _build_lesson(data: Mapping[str, object]) -> LessonSchema:
    fields = _require_string_list(data, "required_fields", "lesson.required_fields")
    missing = [name for name in REQUIRED_LESSON_FIELDS if name not in fields]
    if missing:
        raise ValueError(
            "lesson.required_fields deve incluir: "
            + ", ".join(REQUIRED_LESSON_FIELDS)
            + f" (faltando: {', '.join(missing)})"
        )
    return LessonSchema(required_fields=fields)


def _build_paths(data: Mapping[str, object]) -> MemoryPaths:
    return MemoryPaths(
        sessions_file=_require_string(data, "sessions_file", "paths.sessions_file"),
        semantic_file=_require_string(data, "semantic_file", "paths.semantic_file"),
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


def _require_string(data: Mapping[str, object], key: str, path: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path} deve ser string não vazia")
    return value.strip()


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


def _require_positive_int(data: Mapping[str, object], key: str, path: str) -> int:
    value = data.get(key)
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise ValueError(f"{path} deve ser inteiro positivo")
    return value
