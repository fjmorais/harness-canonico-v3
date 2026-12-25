"""Orquestra leitura, lock e append. Não executa shell e não chama o freio."""

from __future__ import annotations

from pathlib import Path

from config.reliability_gate.clock import utc_now
from config.reliability_gate.contract import ContractInvalid, ReliabilityContract
from config.reliability_gate.decide import Decision, decide_check
from config.reliability_gate.identity import EffectKey
from config.reliability_gate.ledger import (
    CapExceeded,
    LedgerUnreadable,
    append_entry,
    consecutive_failures,
    last_effect_status,
    latest_effects_for_task,
    read_entries,
)
from config.reliability_gate.lock import LedgerLock


def check_effect(
    *,
    prompt: str,
    task_line: str,
    pattern_id: str,
    command: str,
    ledger: Path,
    contract_path: Path,
    scope: str = "dev",
    project: str = "",
    stage: str = "",
) -> Decision:
    """Lê o ledger sob lock e grava ``pending`` só quando a ação é executar."""
    contract = _load(contract_path)
    if contract is None:
        return Decision(False, "ask", "io")
    key = _effect_key(
        scope=scope,
        prompt=prompt,
        task_line=task_line,
        pattern_id=pattern_id,
        command=command,
        project=project,
        stage=stage,
    )
    if isinstance(key, Decision):
        return key
    try:
        with LedgerLock(ledger):
            return _check_locked(
                key,
                ledger,
                contract,
                scope=scope,
            )
    except OSError:
        return Decision(False, "ask", "io")


def record_status(
    *,
    prompt: str,
    task_line: str,
    pattern_id: str,
    command: str,
    status: str,
    ledger: Path,
    contract_path: Path,
    scope: str = "dev",
    project: str = "",
    stage: str = "",
) -> Decision:
    """Grava ``pending`` ou ``committed``. Não imprime o comando."""
    if status not in {"pending", "committed"}:
        return Decision(False, "ask", "io")
    contract = _load(contract_path)
    if contract is None:
        return Decision(False, "ask", "io")
    key = _effect_key(
        scope=scope,
        prompt=prompt,
        task_line=task_line,
        pattern_id=pattern_id,
        command=command,
        project=project,
        stage=stage,
    )
    if isinstance(key, Decision):
        return key
    if status == "pending":
        try:
            with LedgerLock(ledger):
                return _append_status(key, ledger, contract, status, scope=scope)
        except OSError:
            return Decision(False, "ask", "io")
    return _append_status(key, ledger, contract, status, scope=scope)


def record_breaker(
    *,
    prompt: str,
    task_line: str,
    outcome: str,
    ledger: Path,
    contract_path: Path,
    scope: str = "dev",
) -> Decision:
    """Grava falha ou passagem da validação. Não recebe comando."""
    if scope != "dev":
        return Decision(False, "ask", "io")
    if outcome not in {"fail", "pass"}:
        return Decision(False, "ask", "io")
    contract = _load(contract_path)
    if contract is None:
        return Decision(False, "ask", "io")
    key = EffectKey.from_parts(
        prompt=prompt,
        task_line=task_line,
        pattern_id="breaker",
        command="",
    )
    return _append_breaker(ledger, contract, key, outcome)


def mark_skip(
    *,
    prompt: str,
    task_line: str,
    pattern_id: str,
    command: str,
    ledger: Path,
    contract_path: Path,
    scope: str = "dev",
    project: str = "",
    stage: str = "",
) -> Decision:
    """Acrescenta ``committed`` sem executar o shell."""
    recorded = record_status(
        prompt=prompt,
        task_line=task_line,
        pattern_id=pattern_id,
        command=command,
        status="committed",
        ledger=ledger,
        contract_path=contract_path,
        scope=scope,
        project=project,
        stage=stage,
    )
    if not recorded.ok:
        return recorded
    return Decision(True, "skip")


def mark_rerun(
    *,
    prompt: str,
    task_line: str,
    pattern_id: str,
    command: str,
    ledger: Path,
    contract_path: Path,
    scope: str = "dev",
    project: str = "",
    stage: str = "",
) -> Decision:
    """Acrescenta ``cleared`` sem truncar o arquivo."""
    contract = _load(contract_path)
    if contract is None:
        return Decision(False, "ask", "io")
    key = _effect_key(
        scope=scope,
        prompt=prompt,
        task_line=task_line,
        pattern_id=pattern_id,
        command=command,
        project=project,
        stage=stage,
    )
    if isinstance(key, Decision):
        return key
    return _append_status(key, ledger, contract, "cleared", scope=scope)


def reset_breaker(
    *,
    prompt: str,
    task_line: str,
    ledger: Path,
    contract_path: Path,
    scope: str = "dev",
) -> Decision:
    """Fecha o breaker da task com uma linha ``reset``."""
    if scope != "dev":
        return Decision(False, "ask", "io")
    contract = _load(contract_path)
    if contract is None:
        return Decision(False, "ask", "io")
    key = EffectKey.from_parts(
        prompt=prompt,
        task_line=task_line,
        pattern_id="breaker",
        command="",
    )
    return _append_breaker(ledger, contract, key, "reset")


def task_status(
    *,
    prompt: str,
    task_line: str,
    ledger: Path,
    contract_path: Path,
    scope: str = "dev",
    project: str = "",
    stage: str = "",
) -> tuple[Decision, dict[str, object] | None]:
    """Lista hashes, pattern e status. O corpo extra não leva comando."""
    contract = _load(contract_path)
    if contract is None:
        return Decision(False, "ask", "io"), None
    key = _effect_key(
        scope=scope,
        prompt=prompt,
        task_line=task_line,
        pattern_id="status",
        command="",
        project=project,
        stage=stage,
        require_command=False,
    )
    if isinstance(key, Decision):
        return key, None
    try:
        entries = read_entries(ledger)
    except LedgerUnreadable:
        return Decision(False, "ask", "io"), None
    failures = consecutive_failures(
        entries,
        prompt_hash=key.prompt_hash,
        task_line_hash=key.task_line_hash,
    )
    if scope != "dev":
        failures = 0
    body: dict[str, object] = {
        "ok": True,
        "entries": latest_effects_for_task(
            entries,
            prompt_hash=key.prompt_hash,
            task_line_hash=key.task_line_hash,
        ),
        "breaker_open": failures >= contract.validar_failures,
        "consecutive_failures": failures,
    }
    return Decision(True, "skip"), body


def _check_locked(
    key: EffectKey,
    ledger: Path,
    contract: ReliabilityContract,
    *,
    scope: str,
) -> Decision:
    try:
        entries = read_entries(ledger)
    except LedgerUnreadable:
        return decide_check(
            last_status=None,
            breaker_open=False,
            unreadable=True,
            cap_hit=False,
            write_failed=False,
        )
    failures = consecutive_failures(
        entries,
        prompt_hash=key.prompt_hash,
        task_line_hash=key.task_line_hash,
    )
    breaker_open = scope == "dev" and failures >= contract.validar_failures
    last = last_effect_status(
        entries,
        prompt_hash=key.prompt_hash,
        task_line_hash=key.task_line_hash,
        command_hash=key.command_hash,
        pattern_id=key.pattern_id,
    )
    if last == "cleared":
        last = None
    preliminary = decide_check(
        last_status=last,
        breaker_open=breaker_open,
        unreadable=False,
        cap_hit=False,
        write_failed=False,
    )
    if preliminary.action != "run":
        return preliminary
    try:
        append_entry(
            ledger,
            _effect_payload(key, "pending", scope),
            cap_bytes=contract.cap_bytes,
        )
    except CapExceeded:
        return decide_check(
            last_status=None,
            breaker_open=False,
            unreadable=False,
            cap_hit=True,
            write_failed=False,
        )
    except LedgerUnreadable:
        return decide_check(
            last_status=None,
            breaker_open=False,
            unreadable=False,
            cap_hit=False,
            write_failed=True,
        )
    return Decision(True, "run")


def _append_status(
    key: EffectKey,
    ledger: Path,
    contract: ReliabilityContract,
    status: str,
    *,
    scope: str,
) -> Decision:
    try:
        append_entry(
            ledger,
            _effect_payload(key, status, scope),
            cap_bytes=contract.cap_bytes,
        )
    except CapExceeded:
        return Decision(False, "ask", "cap")
    except LedgerUnreadable:
        return Decision(False, "ask", "io")
    return Decision(True, None)


def _effect_payload(key: EffectKey, status: str, scope: str) -> dict[str, str]:
    body = key.payload(status, utc_now())
    if scope != "dev":
        body["scope"] = scope
    return body


def _effect_key(
    *,
    scope: str,
    prompt: str,
    task_line: str,
    pattern_id: str,
    command: str,
    project: str,
    stage: str,
    require_command: bool = True,
) -> EffectKey | Decision:
    """Dev usa prompt, task e comando. Pipeline e fluxo usam projeto e etapa."""
    if scope not in {"dev", "pipeline", "fluxo"}:
        return Decision(False, "ask", "io")
    if scope == "dev":
        if not prompt.strip() or not task_line.strip() or not pattern_id.strip():
            return Decision(False, "ask", "io")
        if require_command and not command.strip():
            return Decision(False, "ask", "io")
        return EffectKey.from_parts(
            prompt=prompt,
            task_line=task_line,
            pattern_id=pattern_id,
            command=command,
        )
    if command.strip():
        return Decision(False, "ask", "io")
    if not project.strip() or not stage.strip() or not pattern_id.strip():
        return Decision(False, "ask", "io")
    return EffectKey.from_parts(
        prompt=project,
        task_line=stage,
        pattern_id=pattern_id,
        command="",
    )


def _append_breaker(
    ledger: Path,
    contract: ReliabilityContract,
    key: EffectKey,
    outcome: str,
) -> Decision:
    payload = {
        "kind": "breaker",
        "prompt_hash": key.prompt_hash,
        "task_line_hash": key.task_line_hash,
        "outcome": outcome,
        "recorded_at": utc_now(),
    }
    try:
        append_entry(ledger, payload, cap_bytes=contract.cap_bytes)
    except CapExceeded:
        return Decision(False, "ask", "cap")
    except LedgerUnreadable:
        return Decision(False, "ask", "io")
    return Decision(True, None)


def _load(path: Path) -> ReliabilityContract | None:
    try:
        return ReliabilityContract.load(path)
    except (OSError, UnicodeError, ContractInvalid):
        return None
