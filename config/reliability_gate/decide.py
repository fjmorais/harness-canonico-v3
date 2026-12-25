"""Função pura ``estado(chave, breaker, io) → skip | ask | run``."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Decision:
    """Veredito da CLI. ``reason`` só existe em ``ask``."""

    ok: bool
    action: str | None = None
    reason: str | None = None

    def exit_code(self) -> int:
        """0 conclui. 2 é parada. Só ``action`` ``run`` autoriza shell."""
        return 0 if self.ok else 2

    def payload(self) -> dict[str, object]:
        """JSON de stdout. Não carrega comando."""
        if not self.ok:
            return {"ok": False, "action": "ask", "reason": self.reason}
        if self.action is None:
            return {"ok": True}
        return {"ok": True, "action": self.action}


def decide_check(
    *,
    last_status: str | None,
    breaker_open: bool,
    unreadable: bool,
    cap_hit: bool,
    write_failed: bool,
) -> Decision:
    """Resolve o check. ``cleared`` e ausência pedem execução."""
    if unreadable or write_failed:
        return Decision(False, "ask", "io")
    if breaker_open:
        return Decision(False, "ask", "breaker")
    if last_status == "committed":
        return Decision(True, "skip")
    if last_status == "pending":
        return Decision(False, "ask", "pending")
    if cap_hit:
        return Decision(False, "ask", "cap")
    return Decision(True, "run")
