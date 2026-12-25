"""Waiver local do fechamento. Não imprime motivo, nome nem referência."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from config.eval_gate.fingerprint import Fingerprint

WaiverState = str
_KINDS = frozenset({"excecao", "nao_aplicavel"})
_MAX_HUMAN = 240


@dataclass(frozen=True, slots=True)
class WaiverView:
    """O que o ship precisa. Os textos ficam só no arquivo."""

    state: WaiverState
    kinds: tuple[str, ...]


def assess(payload: object, current: Fingerprint) -> WaiverView:
    """``absent`` não entra aqui. Arquivo ruim fica ``incomplete``."""
    if not isinstance(payload, dict):
        return WaiverView("incomplete", ())
    if not _human_ok(payload) or not _bound(payload, current):
        return WaiverView("incomplete", ())
    kinds = _kinds(payload.get("cobre"))
    if not kinds:
        return WaiverView("incomplete", ())
    return WaiverView("ok", kinds)


def load_waiver(path: Path, current: Fingerprint) -> WaiverView:
    """Arquivo ausente é ``absent``. JSON ruim é ``incomplete``."""
    if not path.exists():
        return WaiverView("absent", ())
    if not path.is_file():
        return WaiverView("incomplete", ())
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return WaiverView("incomplete", ())
    return assess(payload, current)


def write_waiver(
    path: Path,
    *,
    motivo: str,
    responsavel: str,
    referencia: str,
    kinds: tuple[str, ...],
    current: Fingerprint,
) -> None:
    """Grava o waiver já amarrado aos três hashes."""
    cleaned = _require_human(motivo, responsavel, referencia)
    selected = tuple(kind for kind in kinds if kind in _KINDS)
    if not selected:
        raise ValueError("waiver sem cobertura")
    payload = {
        "motivo": cleaned[0],
        "responsavel": cleaned[1],
        "referencia": cleaned[2],
        "cobre": list(selected),
        **current.as_dict(),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=True, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def _bound(payload: dict[str, object], current: Fingerprint) -> bool:
    for key, value in current.as_dict().items():
        if payload.get(key) != value:
            return False
    return True


def _kinds(raw: object) -> tuple[str, ...]:
    if not isinstance(raw, list):
        return ()
    selected = [item for item in raw if isinstance(item, str) and item in _KINDS]
    return tuple(dict.fromkeys(selected))


def _human_ok(payload: dict[str, object]) -> bool:
    try:
        _require_human(
            _as_text(payload.get("motivo")),
            _as_text(payload.get("responsavel")),
            _as_text(payload.get("referencia")),
        )
    except ValueError:
        return False
    return True


def _require_human(
    motivo: str, responsavel: str, referencia: str
) -> tuple[str, str, str]:
    values = (motivo.strip(), responsavel.strip(), referencia.strip())
    for value in values:
        if not value or "\n" in value or len(value) > _MAX_HUMAN:
            raise ValueError("waiver incompleto")
    return values


def _as_text(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("waiver incompleto")
    return value
