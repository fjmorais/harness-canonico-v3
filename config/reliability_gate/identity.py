"""Chave de side effect. O comando entra só no hash e não sai daqui."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass


def normalize_command(command: str) -> str:
    """Colapsa espaço em branco. A forma normalizada é a que entra no hash."""
    return " ".join(command.split())


def digest(value: str) -> str:
    """SHA-256 hex do texto UTF-8."""
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class EffectKey:
    """Identidade do efeito. Nenhum campo é o texto do comando."""

    prompt_hash: str
    task_line_hash: str
    command_hash: str
    pattern_id: str

    @classmethod
    def from_parts(
        cls,
        *,
        prompt: str,
        task_line: str,
        pattern_id: str,
        command: str,
    ) -> EffectKey:
        """Monta a chave. O comando é normalizado antes do hash."""
        return cls(
            prompt_hash=digest(prompt),
            task_line_hash=digest(task_line),
            command_hash=digest(normalize_command(command)),
            pattern_id=pattern_id,
        )

    def payload(self, status: str, recorded_at: str) -> dict[str, str]:
        """Linha de side effect. Sem a chave ``command``."""
        return {
            "kind": "effect",
            "prompt_hash": self.prompt_hash,
            "task_line_hash": self.task_line_hash,
            "command_hash": self.command_hash,
            "pattern_id": self.pattern_id,
            "status": status,
            "recorded_at": recorded_at,
        }
