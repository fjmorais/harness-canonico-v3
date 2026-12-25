"""Contrato tipado do budget-gate. Contador local, sem moeda."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from config.budget_gate.yaml_loader import load_mapping

_ROOT_KEYS = frozenset({"version", "session", "slug"})
_LEDGER_KEYS = frozenset({"max_turns", "max_minutes", "soft_ratio"})


@dataclass(frozen=True, slots=True)
class LedgerLimits:
    """Tetos de um ledger e a razão do piso soft."""

    max_turns: int
    max_minutes: int
    soft_ratio: float

    @property
    def soft_turns(self) -> int:
        """Piso inteiro de turns (80% de 15 = 12, de 80 = 64)."""
        return int(self.max_turns * self.soft_ratio)

    @property
    def soft_minutes(self) -> int:
        """Piso inteiro de minutos (80% de 90 = 72, de 480 = 384)."""
        return int(self.max_minutes * self.soft_ratio)


@dataclass(frozen=True, slots=True)
class BudgetGateContract:
    """Fonte normativa carregada de ``budget-gate.yaml``."""

    version: int
    session: LedgerLimits
    slug: LedgerLimits

    @classmethod
    def load(cls, path: Path | str) -> BudgetGateContract:
        """Carrega e valida o contrato. Contrato inválido levanta ``ValueError``."""
        return cls.from_mapping(load_mapping(Path(path)))

    @classmethod
    def from_mapping(cls, data: Mapping[str, object]) -> BudgetGateContract:
        """Valida um mapping no boundary e cria o contrato imutável."""
        extra = [key for key in data if key not in _ROOT_KEYS]
        if extra:
            raise ValueError("chave desconhecida: " + ", ".join(extra))
        version = _require_positive_int(data, "version", "version")
        session = _limits(data, "session")
        slug = _limits(data, "slug")
        return cls(version=version, session=session, slug=slug)


def _limits(data: Mapping[str, object], name: str) -> LedgerLimits:
    raw = data.get(name)
    if not isinstance(raw, Mapping):
        raise ValueError(f"{name} deve ser mapping")
    extra = [key for key in raw if key not in _LEDGER_KEYS]
    if extra:
        raise ValueError(f"{name}: chave desconhecida: " + ", ".join(str(k) for k in extra))
    return LedgerLimits(
        max_turns=_require_positive_int(raw, "max_turns", f"{name}.max_turns"),
        max_minutes=_require_positive_int(raw, "max_minutes", f"{name}.max_minutes"),
        soft_ratio=_require_ratio(raw, "soft_ratio", f"{name}.soft_ratio"),
    )


def _require_positive_int(data: Mapping[str, object], key: str, label: str) -> int:
    value = data.get(key)
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{label} deve ser inteiro > 0")
    return value


def _require_ratio(data: Mapping[str, object], key: str, label: str) -> float:
    value = data.get(key)
    if isinstance(value, bool):
        raise ValueError(f"{label} deve ser número entre 0 e 1")
    if isinstance(value, (int, float)):
        ratio = float(value)
    elif isinstance(value, str):
        try:
            ratio = float(value)
        except ValueError as exc:
            raise ValueError(f"{label} deve ser número entre 0 e 1") from exc
    else:
        raise ValueError(f"{label} deve ser número entre 0 e 1")
    if ratio <= 0 or ratio > 1:
        raise ValueError(f"{label} deve ser número entre 0 e 1")
    return ratio
