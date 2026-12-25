"""Corte de cauda do episódio JSONL. Não toca o Markdown semântico."""

from __future__ import annotations

import sys
from pathlib import Path


def append_with_rotate(path: Path, line: str, *, max_bytes: int) -> str | None:
    """Acrescenta uma linha. Se estourar o teto, mantém a cauda e avisa.

    Retorna o texto do aviso, ou ``None`` quando o arquivo cabe no teto.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    text = line.rstrip("\n") + "\n"
    with path.open("a", encoding="utf-8") as handle:
        handle.write(text)

    size = path.stat().st_size
    if size <= max_bytes:
        return None

    warning = (
        f"sessions.jsonl excedeu {max_bytes} bytes ({size}); rotate keep-tail aplicado"
    )
    warn(warning)
    rotate_keep_tail(path, max_bytes=max_bytes)
    return warning


def rotate_keep_tail(path: Path, *, max_bytes: int) -> None:
    """Reescreve o arquivo mantendo o maior sufixo de linhas dentro do teto."""
    if not path.is_file():
        return
    raw = path.read_bytes()
    if len(raw) <= max_bytes:
        return
    tail = raw[-max_bytes:]
    newline = tail.find(b"\n")
    if newline != -1 and newline + 1 < len(tail):
        tail = tail[newline + 1 :]
    path.write_bytes(tail)


def warn(message: str) -> None:
    """Aviso operacional sem texto de lição, PII ou secret."""
    print(f"[memory-gate] WARN: {message}", file=sys.stderr)
