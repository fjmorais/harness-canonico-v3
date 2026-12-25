"""Ledger do slug. Minutos só no trecho em que o ponteiro esteve ativo."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config.budget_gate.clock import elapsed_minutes, parse_instant
from config.budget_gate.paths import pointer_path, slug_ledger_path
from config.budget_gate.session import fresh_marks
from config.budget_gate.store import read_object, write_object

_SLUG_NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def validate_slug(slug: str) -> str:
    """Nome de ledger. Rejeita path e texto solto."""
    if not _SLUG_NAME.fullmatch(slug):
        raise ValueError("slug inválido")
    return slug


def read_pointer(root: Path) -> str | None:
    """Uma linha em ``active-slug``. Arquivo ausente não cria nada."""
    path = pointer_path(root)
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return None
    return validate_slug(text)


def read_slug(root: Path, slug: str) -> dict[str, Any] | None:
    """Lê o ledger. Arquivo ausente devolve ``None`` e não cria diretório."""
    return read_object(slug_ledger_path(root, validate_slug(slug)))


def write_slug(root: Path, slug: str, payload: dict[str, Any]) -> None:
    write_object(slug_ledger_path(root, validate_slug(slug)), payload)


def slug_minutes(payload: dict[str, Any], now: datetime) -> int:
    """Minutos fechados mais o trecho aberto, se houver."""
    closed = payload.get("minutes", 0)
    if isinstance(closed, bool) or not isinstance(closed, int) or closed < 0:
        raise ValueError("minutes inválido")
    started = payload.get("slice_started_at")
    if started is None:
        return closed
    return closed + elapsed_minutes(parse_instant(started), now)


def write_active_slug(
    slug: str,
    *,
    root: Path | None = None,
    now: datetime | None = None,
) -> None:
    """Grava o ponteiro. Troca de slug fecha o trecho anterior."""
    root = Path(".harness/budget") if root is None else root
    now = datetime.now(timezone.utc) if now is None else now
    name = validate_slug(slug)
    current = read_pointer(root)
    if current is not None and current != name:
        _close_named(root, current, now)
    _write_pointer(root, name)
    payload = read_slug(root, name)
    if payload is None:
        write_slug(root, name, _fresh_slug(now))
        return
    if payload.get("slice_started_at") is None:
        payload["slice_started_at"] = now.isoformat()
        write_slug(root, name, payload)


def close_active_slice(
    root: Path | None = None,
    *,
    now: datetime | None = None,
) -> None:
    """Soma o decorrido e limpa o início. Não zera turns nem minutes."""
    root = Path(".harness/budget") if root is None else root
    now = datetime.now(timezone.utc) if now is None else now
    current = read_pointer(root)
    if current is None:
        return
    _close_named(root, current, now)


def clear_pointer(root: Path) -> None:
    """Apaga só o ponteiro. O ledger do slug permanece."""
    path = pointer_path(root)
    if path.is_file():
        path.unlink()


def _fresh_slug(now: datetime) -> dict[str, Any]:
    return {
        "turns": 0,
        "minutes": 0,
        "slice_started_at": now.isoformat(),
        "last_entrega_turns": 0,
        "last_entrega_minutes": 0,
        "emitted": fresh_marks(),
    }


def _write_pointer(root: Path, slug: str) -> None:
    path = pointer_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(validate_slug(slug) + "\n", encoding="utf-8")


def _close_named(root: Path, slug: str, now: datetime) -> None:
    payload = read_slug(root, slug)
    if payload is None or payload.get("slice_started_at") is None:
        return
    payload["minutes"] = slug_minutes(payload, now)
    payload["slice_started_at"] = None
    write_slug(root, slug, payload)
