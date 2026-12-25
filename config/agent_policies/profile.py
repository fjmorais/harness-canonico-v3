"""Perfil do projeto-filho: extras, marca de produção e exceção de PII."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from config.agent_policies.yaml_loader import load_mapping

DEFAULT_PROD_MARKERS: tuple[str, ...] = ("prod", "production")
DEFAULT_CATALOG_SUFFIX = "_prod"


@dataclass(frozen=True, slots=True)
class ProjectProfile:
    """Marca e extras lidos de ``project_profile.yaml``. Chave ausente usa o padrão."""

    extra_families: frozenset[str]
    prod_markers: tuple[str, ...]
    catalog_suffix: str
    pii_allow: tuple[str, ...]


def default_profile() -> ProjectProfile:
    """Padrão da decisão 4 quando não há arquivo ou a chave falta."""
    return ProjectProfile(
        extra_families=frozenset(),
        prod_markers=DEFAULT_PROD_MARKERS,
        catalog_suffix=DEFAULT_CATALOG_SUFFIX,
        pii_allow=(),
    )


def load_project_profile(profile_path: Path | None) -> ProjectProfile:
    """Carrega o perfil. Arquivo ausente devolve o padrão."""
    if profile_path is None or not profile_path.is_file():
        return default_profile()
    data = load_mapping(profile_path)
    return ProjectProfile(
        extra_families=_families(data.get("families")),
        prod_markers=_string_list(
            data, "prod_markers", DEFAULT_PROD_MARKERS, "prod_markers"
        ),
        catalog_suffix=_string_value(
            data, "catalog_suffix", DEFAULT_CATALOG_SUFFIX, "catalog_suffix"
        ),
        pii_allow=_string_list(data, "pii_allow", (), "pii_allow"),
    )


def _families(raw: object) -> frozenset[str]:
    if raw is None:
        return frozenset()
    if isinstance(raw, dict) and not raw:
        return frozenset()
    if isinstance(raw, str) and raw.strip() in {"", "[]"}:
        return frozenset()
    if not isinstance(raw, list):
        raise ValueError(
            "project_profile.families deve ser lista (use block-style; "
            "não use families: [])"
        )
    return frozenset(str(item).strip() for item in raw if str(item).strip())


def _string_list(
    data: dict[str, object],
    key: str,
    default: tuple[str, ...],
    path: str,
) -> tuple[str, ...]:
    if key not in data:
        return default
    raw = data[key]
    if isinstance(raw, dict) and not raw:
        return ()
    if isinstance(raw, str) and raw.strip() in {"", "[]"}:
        return ()
    if not isinstance(raw, list) or not all(isinstance(item, str) for item in raw):
        raise ValueError(f"{path} deve ser lista de strings")
    return tuple(item.strip() for item in raw if item.strip())


def _string_value(
    data: dict[str, object],
    key: str,
    default: str,
    path: str,
) -> str:
    if key not in data:
        return default
    raw = data[key]
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError(f"{path} deve ser string não vazia")
    return raw.strip()
