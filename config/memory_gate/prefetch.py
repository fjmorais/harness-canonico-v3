"""Leitura fail-soft do store, filtrada por slug."""

from __future__ import annotations

import json
from pathlib import Path

from config.memory_gate.append import LessonRejected
from config.memory_gate.contract import MemoryGateContract
from config.memory_gate.semantic import parse_blocks


class StoreUnavailable(Exception):
    """Store ausente ou ilegível. O prefetch segue com corpo vazio."""


def prefetch_slug(
    *,
    slug: str,
    store_dir: Path,
    contract: MemoryGateContract,
) -> str:
    """Blocos daquele slug e no máximo N linhas JSONL daquele slug.

    Não escreve. Store ausente ou ilegível levanta ``StoreUnavailable``.
    """
    cleaned = slug.strip()
    if not cleaned:
        raise LessonRejected("slug obrigatório")

    sessions = store_dir / contract.paths.sessions_file
    semantic = store_dir / contract.paths.semantic_file
    if not sessions.exists() and not semantic.exists():
        raise StoreUnavailable("store ausente ou ilegível")

    blocks = _blocks_for_slug(_read_text(semantic), cleaned)
    lines = _lines_for_slug(
        _read_text(sessions),
        cleaned,
        contract.limits.prefetch_max_lines,
    )
    parts: list[str] = []
    if blocks:
        parts.append("\n\n".join(block.rstrip("\n") for block in blocks))
    if lines:
        parts.append("\n".join(lines))
    if not parts:
        return ""
    return "\n\n".join(parts) + "\n"


def _read_text(path: Path) -> str:
    if not path.exists():
        return ""
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise StoreUnavailable("store ausente ou ilegível") from exc


def _blocks_for_slug(text: str, slug: str) -> list[str]:
    return [block.text for block in parse_blocks(text) if block.slug == slug]


def _lines_for_slug(text: str, slug: str, limit: int) -> list[str]:
    matched: list[str] = []
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped:
            continue
        try:
            payload = json.loads(stripped)
        except json.JSONDecodeError:
            continue
        if (
            isinstance(payload, dict)
            and payload.get("slug") == slug
            and _readable(payload)
        ):
            matched.append(stripped)
    if limit < 1:
        return []
    return matched[-limit:]


def _readable(payload: dict[str, object]) -> bool:
    status = payload.get("status")
    return status in (None, "", "approved")
