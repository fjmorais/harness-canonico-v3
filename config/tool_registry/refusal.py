"""Shape de recusa e o teto de bytes deste kernel."""

from __future__ import annotations

from dataclasses import dataclass

# Teto próprio. Não importar o cap de evidence-gate nem de fluxo-events.
ARGS_BYTE_CAP = 2_097_152


@dataclass(frozen=True, slots=True)
class Refusal:
    """Uma recusa. O texto cita tool, shape e campo, nunca o valor."""

    shape: str
    field: str
    size_limited: bool = False


def describe(tool: str, refusal: Refusal) -> str:
    """Mensagem estável. Não recebe valor de argumento nem corpo."""
    message = f"tool '{tool}' shape {refusal.shape} field '{refusal.field}'"
    if refusal.size_limited:
        message += f" limit {ARGS_BYTE_CAP}"
    return message
