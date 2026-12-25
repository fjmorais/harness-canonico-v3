"""Ledger append-only. A última linha de cada chave vale. Sem rotação."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Mapping


class LedgerUnreadable(Exception):
    """O arquivo existe e não pôde ser lido como JSONL."""


class CapExceeded(Exception):
    """O próximo append passaria de ``cap_bytes``."""


def read_entries(path: Path) -> list[dict[str, object]]:
    """Lê o JSONL. Arquivo ausente é ledger vazio. Conteúdo inválido é ilegível."""
    if not path.exists():
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise LedgerUnreadable from exc
    entries: list[dict[str, object]] = []
    for raw in text.splitlines():
        if not raw.strip():
            continue
        try:
            item = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise LedgerUnreadable from exc
        if not isinstance(item, dict):
            raise LedgerUnreadable
        entries.append(dict(item))
    return entries


def append_entry(path: Path, payload: Mapping[str, object], *, cap_bytes: int) -> None:
    """Acrescenta uma linha. Recusa se o arquivo passaria do teto. Não trunca."""
    encoded = json.dumps(payload, ensure_ascii=True, sort_keys=True) + "\n"
    current = path.stat().st_size if path.exists() else 0
    if current + len(encoded.encode("utf-8")) > cap_bytes:
        raise CapExceeded
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("a", encoding="utf-8") as handle:
            handle.write(encoded)
    except OSError as exc:
        raise LedgerUnreadable from exc


def last_effect_status(
    entries: list[dict[str, object]],
    *,
    prompt_hash: str,
    task_line_hash: str,
    command_hash: str,
    pattern_id: str,
) -> str | None:
    """Status da última linha da chave. Ausência de linha devolve ``None``."""
    status: str | None = None
    for entry in entries:
        if entry.get("kind") not in (None, "effect"):
            continue
        if not _same_effect(
            entry,
            prompt_hash=prompt_hash,
            task_line_hash=task_line_hash,
            command_hash=command_hash,
            pattern_id=pattern_id,
        ):
            continue
        found = entry.get("status")
        if isinstance(found, str):
            status = found
    return status


def consecutive_failures(
    entries: list[dict[str, object]],
    *,
    prompt_hash: str,
    task_line_hash: str,
) -> int:
    """Falhas de validação seguidas no fim. Passagem ou reset zeram a contagem."""
    count = 0
    for entry in reversed(entries):
        if entry.get("kind") != "breaker":
            continue
        if entry.get("prompt_hash") != prompt_hash:
            continue
        if entry.get("task_line_hash") != task_line_hash:
            continue
        outcome = entry.get("outcome")
        if outcome == "fail":
            count += 1
            continue
        if outcome in {"pass", "reset"}:
            break
    return count


def latest_effects_for_task(
    entries: list[dict[str, object]],
    *,
    prompt_hash: str,
    task_line_hash: str,
) -> list[dict[str, str]]:
    """Último status de cada chave da task. Sem o texto do comando."""
    found: dict[tuple[str, str, str, str], dict[str, str]] = {}
    for entry in entries:
        if entry.get("kind") not in (None, "effect"):
            continue
        if entry.get("prompt_hash") != prompt_hash:
            continue
        if entry.get("task_line_hash") != task_line_hash:
            continue
        command_hash = entry.get("command_hash")
        pattern_id = entry.get("pattern_id")
        status = entry.get("status")
        if not all(isinstance(item, str) for item in (command_hash, pattern_id, status)):
            continue
        row = {
            "prompt_hash": prompt_hash,
            "task_line_hash": task_line_hash,
            "command_hash": str(command_hash),
            "pattern_id": str(pattern_id),
            "status": str(status),
        }
        found[(prompt_hash, task_line_hash, str(command_hash), str(pattern_id))] = row
    return list(found.values())


def _same_effect(
    entry: Mapping[str, object],
    *,
    prompt_hash: str,
    task_line_hash: str,
    command_hash: str,
    pattern_id: str,
) -> bool:
    return (
        entry.get("prompt_hash") == prompt_hash
        and entry.get("task_line_hash") == task_line_hash
        and entry.get("command_hash") == command_hash
        and entry.get("pattern_id") == pattern_id
    )
