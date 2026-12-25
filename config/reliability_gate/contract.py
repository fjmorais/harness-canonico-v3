"""Contrato imutável de teto e limite de falhas de validação."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from config.reliability_gate.yaml_io import MinimalYamlError, load_mapping_text


class ContractInvalid(Exception):
    """Conteúdo do contrato fora do schema fechado."""

    def __init__(self, field: str) -> None:
        self.field = field
        super().__init__(field)


@dataclass(frozen=True, slots=True)
class ReliabilityContract:
    """Fonte normativa carregada de ``reliability-gate.yaml``."""

    version: int
    cap_bytes: int
    validar_failures: int

    @classmethod
    def load(cls, path: Path | str) -> ReliabilityContract:
        """Carrega o arquivo. Arquivo ilegível sobe a exceção da leitura."""
        text = Path(path).read_text(encoding="utf-8")
        return cls.from_text(text)

    @classmethod
    def from_text(cls, text: str) -> ReliabilityContract:
        """Interpreta o YAML já lido. Conteúdo inválido levanta ``ContractInvalid``."""
        try:
            data = load_mapping_text(text)
        except MinimalYamlError as exc:
            raise ContractInvalid("contract") from exc
        return cls.from_mapping(data)

    @classmethod
    def from_mapping(cls, data: Mapping[str, object]) -> ReliabilityContract:
        """Valida o mapping no boundary e cria o contrato imutável."""
        return cls(
            version=_positive_int(data.get("version"), "version"),
            cap_bytes=_positive_int(data.get("cap_bytes"), "cap_bytes"),
            validar_failures=_positive_int(
                data.get("validar_failures"),
                "validar_failures",
            ),
        )


def _positive_int(value: object, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ContractInvalid(field)
    return value
