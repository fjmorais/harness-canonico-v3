"""Única escrita de ``sessions.jsonl``."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from config.memory_gate.contract import MemoryGateContract
from config.memory_gate.rotate import append_with_rotate


class LessonRejected(ValueError):
    """Slug ausente ou campo que quebraria a linha JSONL."""


@dataclass(frozen=True, slots=True)
class LessonRecord:
    """Linha de episódio já validada."""

    ts: str
    slug: str
    funcionou: str
    falhou: str
    nao_repetir: str
    run_id: str = ""
    status: str = ""
    motivo: str = ""
    pii_exception: bool = False

    def to_json_line(self) -> str:
        payload = {
            "ts": self.ts,
            "slug": self.slug,
            "funcionou": self.funcionou,
            "falhou": self.falhou,
            "nao_repetir": self.nao_repetir,
        }
        if self.run_id:
            payload["run_id"] = self.run_id
            payload["status"] = self.status or "pending"
            if self.motivo:
                payload["motivo"] = self.motivo
            if self.pii_exception:
                payload["pii_exception"] = True
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def append_lesson(
    *,
    slug: str,
    funcionou: str,
    falhou: str,
    nao_repetir: str,
    store_dir: Path,
    contract: MemoryGateContract,
    now: datetime | None = None,
    run_id: str = "",
    status: str = "",
    motivo: str = "",
    pii_exception: bool = False,
) -> LessonRecord:
    """Acrescenta uma linha no JSONL. Não cria nem altera o Markdown."""
    record = build_record(
        slug=slug,
        funcionou=funcionou,
        falhou=falhou,
        nao_repetir=nao_repetir,
        now=now,
        run_id=run_id,
        status=status,
        motivo=motivo,
        pii_exception=pii_exception,
    )
    sessions = store_dir / contract.paths.sessions_file
    append_with_rotate(
        sessions,
        record.to_json_line(),
        max_bytes=contract.limits.max_episode_bytes,
    )
    return record


def build_record(
    *,
    slug: str,
    funcionou: str,
    falhou: str,
    nao_repetir: str,
    now: datetime | None = None,
    run_id: str = "",
    status: str = "",
    motivo: str = "",
    pii_exception: bool = False,
) -> LessonRecord:
    """Monta a linha sem escrever. Slug vazio é erro."""
    cleaned = _require_slug(slug)
    _reject_newlines("funcionou", funcionou)
    _reject_newlines("falhou", falhou)
    _reject_newlines("nao_repetir", nao_repetir)
    if run_id:
        _reject_newlines("run_id", run_id)
    if motivo:
        _reject_newlines("motivo", motivo)
    moment = _utc_now(now)
    return LessonRecord(
        ts=moment.isoformat(timespec="seconds"),
        slug=cleaned,
        funcionou=funcionou,
        falhou=falhou,
        nao_repetir=nao_repetir,
        run_id=run_id.strip(),
        status=status,
        motivo=motivo.strip(),
        pii_exception=pii_exception,
    )


def _require_slug(slug: str) -> str:
    cleaned = slug.strip()
    if not cleaned:
        raise LessonRejected("slug obrigatório")
    _reject_newlines("slug", cleaned)
    return cleaned


def _reject_newlines(field: str, value: str) -> None:
    if "\n" in value or "\r" in value:
        raise LessonRejected(f"{field} não pode conter quebra de linha")


def _utc_now(now: datetime | None) -> datetime:
    moment = now or datetime.now(timezone.utc)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc)
