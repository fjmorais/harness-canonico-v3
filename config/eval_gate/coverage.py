"""Mudança vigiada pede caso novo ou justificativa. Função pura."""

from __future__ import annotations

GOLDEN_PREFIX = "tests/eval_golden/"


def coverage_gap(
    changed: tuple[str, ...],
    watched: tuple[str, ...],
    *,
    golden_prefix: str = GOLDEN_PREFIX,
) -> bool:
    """Verdadeiro quando um path vigiado mudou e nenhum ``case.yaml`` novo entrou."""
    if not watched:
        return False
    relevant = False
    has_case = False
    prefix = _normal(golden_prefix)
    for raw in changed:
        path = _normal(raw)
        if path.startswith(prefix) and path.endswith("/case.yaml"):
            has_case = True
        if _watched(path, watched):
            relevant = True
    return relevant and not has_case


def read_changed_lines(text: str) -> tuple[str, ...]:
    """Uma path por linha. Linha vazia sai."""
    seen: list[str] = []
    for line in text.splitlines():
        path = line.strip()
        if path and path not in seen:
            seen.append(path)
    return tuple(seen)


def _watched(path: str, watched: tuple[str, ...]) -> bool:
    for raw in watched:
        prefix = _normal(raw).rstrip("/")
        if path == prefix or path.startswith(prefix + "/"):
            return True
    return False


def _normal(path: str) -> str:
    return path.replace("\\", "/").lstrip("./")
