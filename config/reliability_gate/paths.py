"""Caminho default do ledger. O nome acompanha ``PROGRESS_{NOME}.md``."""

from __future__ import annotations

from pathlib import Path

_PROMPT_PREFIX = "PROMPT_"


def ledger_path_for_prompt(prompt: str, *, root: Path | None = None) -> Path:
    """``.claude/dev/progress/LEDGER_{NOME}.jsonl`` a partir do stem do PROMPT."""
    stem = Path(prompt).stem
    if stem.startswith(_PROMPT_PREFIX):
        nome = stem[len(_PROMPT_PREFIX) :]
    else:
        nome = stem
    safe = "".join(char if char.isalnum() or char in "-_" else "_" for char in nome)
    if not safe:
        safe = "SESSION"
    base = Path(".claude/dev/progress") if root is None else root
    return base / f"LEDGER_{safe}.jsonl"


def ledger_path_for_scope(
    scope: str,
    *,
    project: str,
    root: Path | None = None,
) -> Path:
    """Caderno de pipeline ou do fluxo. Não usa o nome do Dev Loop."""
    label = {"pipeline": "PIPELINE", "fluxo": "FLUXO"}.get(scope)
    if label is None:
        raise ValueError("escopo sem caderno próprio")
    safe = "".join(char if char.isalnum() or char in "-_" else "_" for char in project)
    if not safe:
        safe = "SESSION"
    base = Path(".claude/dev/progress") if root is None else root
    return base / f"LEDGER_{label}_{safe}.jsonl"
