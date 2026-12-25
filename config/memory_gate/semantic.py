"""Bloco semântico em MEMORY.md. Este arquivo não rotaciona."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from config.memory_gate.append import LessonRecord

_HEADER = re.compile(r"^## (?P<slug>.+?) — (?P<date>\d{4}-\d{2}-\d{2})\s*$")


@dataclass(frozen=True, slots=True)
class SemanticBlock:
    """Um bloco cujo cabeçalho identifica o slug."""

    slug: str
    date: str
    text: str


def render_block(record: LessonRecord) -> str:
    """Cabeçalho estável ``## {slug} — {data}`` mais os três bullets."""
    date = record.ts[:10]
    return (
        f"## {record.slug} — {date}\n"
        f"- Funcionou: {record.funcionou}\n"
        f"- Falhou: {record.falhou}\n"
        f"- Não repetir: {record.nao_repetir}\n"
    )


def append_block(path: Path, block: str) -> None:
    """Acrescenta o bloco. Um segundo extract grava de novo."""
    path.parent.mkdir(parents=True, exist_ok=True)
    existing = path.read_text(encoding="utf-8") if path.is_file() else ""
    if existing and not existing.endswith("\n"):
        existing += "\n"
    if existing and not existing.endswith("\n\n"):
        existing += "\n"
    path.write_text(existing + block, encoding="utf-8")


def parse_blocks(text: str) -> tuple[SemanticBlock, ...]:
    """Fatia o Markdown por cabeçalho, sem índice extra."""
    lines = text.splitlines()
    blocks: list[SemanticBlock] = []
    current_slug = ""
    current_date = ""
    current_lines: list[str] = []

    def flush() -> None:
        if not current_slug:
            return
        body = "\n".join(current_lines).rstrip() + "\n"
        blocks.append(SemanticBlock(slug=current_slug, date=current_date, text=body))

    for line in lines:
        match = _HEADER.match(line)
        if match:
            flush()
            current_slug = match.group("slug")
            current_date = match.group("date")
            current_lines = [line]
            continue
        if current_slug:
            current_lines.append(line)
    flush()
    return tuple(blocks)
