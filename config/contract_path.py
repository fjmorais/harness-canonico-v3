"""Resolvedor único dos contratos YAML do harness.

O contrato real fica em ``config/contracts/<nome>.yaml``.
"""

from __future__ import annotations

from pathlib import Path

CONTRACTS_DIR = Path("config") / "contracts"


class ContractNotFound(FileNotFoundError):
    """O contrato não está em ``config/contracts/``."""


def repo_root() -> Path:
    """Raiz do repositório que contém este módulo."""
    return Path(__file__).resolve().parents[1]


def resolve_contract(name: str, root: Path | None = None) -> Path:
    """Devolve o contrato real de ``name`` a partir de ``root``."""
    filename = _filename(name)
    base = (root or repo_root()).resolve()
    preferred = base / CONTRACTS_DIR / filename
    if preferred.is_file():
        return preferred
    raise ContractNotFound(f"contrato {filename} ausente em {preferred}")


def _filename(name: str) -> str:
    if "/" in name or "\\" in name or not name.endswith(".yaml"):
        raise ValueError(f"nome de contrato inválido: {name}")
    return name
