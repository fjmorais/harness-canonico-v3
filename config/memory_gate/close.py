"""Fechamento da lição: proposta, aprovação, dispensa e resumo gerado do JSONL."""

from __future__ import annotations

import json
import re
from pathlib import Path

from config.memory_gate.append import LessonRecord, LessonRejected, append_lesson
from config.memory_gate.contract import MemoryGateContract
from config.memory_gate.pii import find_personal_data
from config.memory_gate.semantic import render_block

_RUN_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,80}$")
_APPROVED = "approved"
_PENDING = "pending"
_DISPENSED = "dispensed"


def extract_lesson(
    *,
    slug: str,
    funcionou: str,
    falhou: str,
    nao_repetir: str,
    store_dir: Path,
    contract: MemoryGateContract,
    run_id: str,
    excecao_pii: str = "",
    now=None,
) -> LessonRecord:
    """Grava a proposta uma vez. Não entra no resumo até a aprovação."""
    cleaned_id = _require_run_id(run_id)
    sessions = _sessions_path(store_dir, contract)
    existing = _find(sessions, cleaned_id)
    if existing is not None:
        return _record_from(existing)
    kind = find_personal_data(funcionou, falhou, nao_repetir)
    if kind and not excecao_pii.strip():
        raise LessonRejected("dado pessoal bloqueado")
    return append_lesson(
        slug=slug,
        funcionou=funcionou,
        falhou=falhou,
        nao_repetir=nao_repetir,
        store_dir=store_dir,
        contract=contract,
        now=now,
        run_id=cleaned_id,
        status=_PENDING,
        motivo=excecao_pii.strip(),
        pii_exception=bool(kind),
    )


def approve_lesson(
    *,
    run_id: str,
    store_dir: Path,
    contract: MemoryGateContract,
) -> LessonRecord:
    """Marca a proposta como aprovada e reescreve o resumo."""
    return _set_status(
        run_id=run_id,
        store_dir=store_dir,
        contract=contract,
        status=_APPROVED,
    )


def dispense_lesson(
    *,
    slug: str,
    run_id: str,
    motivo: str,
    store_dir: Path,
    contract: MemoryGateContract,
    now=None,
) -> LessonRecord:
    """Registra a dispensa. O motivo é obrigatório e a lição não entra na leitura."""
    cleaned_id = _require_run_id(run_id)
    reason = motivo.strip()
    if not reason:
        raise LessonRejected("motivo obrigatório")
    sessions = _sessions_path(store_dir, contract)
    existing = _find(sessions, cleaned_id)
    if existing is None:
        record = append_lesson(
            slug=slug,
            funcionou="dispensado",
            falhou="dispensado",
            nao_repetir=reason,
            store_dir=store_dir,
            contract=contract,
            now=now,
            run_id=cleaned_id,
            status=_DISPENSED,
            motivo=reason,
        )
        rebuild_memory(store_dir, contract)
        return record
    updated = _set_status(
        run_id=cleaned_id,
        store_dir=store_dir,
        contract=contract,
        status=_DISPENSED,
        motivo=reason,
    )
    return updated


def list_pending(*, store_dir: Path, contract: MemoryGateContract) -> list[str]:
    """Identificadores ainda sem aprovação nem dispensa."""
    sessions = _sessions_path(store_dir, contract)
    found: list[str] = []
    for payload in _read(sessions):
        if payload.get("status") == _PENDING and isinstance(payload.get("run_id"), str):
            found.append(payload["run_id"])
    return found


def rebuild_memory(store_dir: Path, contract: MemoryGateContract) -> None:
    """O resumo nasce só das lições aprovadas, na ordem do JSONL."""
    sessions = _sessions_path(store_dir, contract)
    blocks: list[str] = []
    for payload in _read(sessions):
        if not _is_approved(payload):
            continue
        blocks.append(render_block(_record_from(payload)).rstrip("\n"))
    text = "\n\n".join(blocks)
    if text:
        text += "\n"
    path = store_dir / contract.paths.semantic_file
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _set_status(
    *,
    run_id: str,
    store_dir: Path,
    contract: MemoryGateContract,
    status: str,
    motivo: str = "",
) -> LessonRecord:
    cleaned_id = _require_run_id(run_id)
    sessions = _sessions_path(store_dir, contract)
    rows = _read(sessions)
    found = False
    for payload in rows:
        if payload.get("run_id") != cleaned_id:
            continue
        payload["status"] = status
        if motivo:
            payload["motivo"] = motivo
        found = True
        break
    if not found:
        raise LessonRejected("run-id ausente")
    _write(sessions, rows)
    rebuild_memory(store_dir, contract)
    current = _find(sessions, cleaned_id)
    if current is None:
        raise LessonRejected("run-id ausente")
    return _record_from(current)


def _sessions_path(store_dir: Path, contract: MemoryGateContract) -> Path:
    return store_dir / contract.paths.sessions_file


def _require_run_id(run_id: str) -> str:
    cleaned = run_id.strip()
    if not _RUN_ID.fullmatch(cleaned):
        raise LessonRejected("run-id inválido")
    return cleaned


def _find(path: Path, run_id: str) -> dict[str, object] | None:
    for payload in _read(path):
        if payload.get("run_id") == run_id:
            return payload
    return None


def _read(path: Path) -> list[dict[str, object]]:
    if not path.is_file():
        return []
    rows: list[dict[str, object]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        stripped = raw.strip()
        if not stripped:
            continue
        try:
            payload = json.loads(stripped)
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict):
            rows.append(payload)
    return rows


def _write(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in rows]
    text = "\n".join(lines)
    if text:
        text += "\n"
    path.write_text(text, encoding="utf-8")


def _is_approved(payload: dict[str, object]) -> bool:
    status = payload.get("status")
    return status in (None, "", _APPROVED)


def _record_from(payload: dict[str, object]) -> LessonRecord:
    return LessonRecord(
        ts=str(payload.get("ts", "")),
        slug=str(payload.get("slug", "")),
        funcionou=str(payload.get("funcionou", "")),
        falhou=str(payload.get("falhou", "")),
        nao_repetir=str(payload.get("nao_repetir", "")),
        run_id=str(payload.get("run_id", "")),
        status=str(payload.get("status", "")),
        motivo=str(payload.get("motivo", "")),
        pii_exception=bool(payload.get("pii_exception", False)),
    )
