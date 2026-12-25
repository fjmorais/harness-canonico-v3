"""Helpers da CLI ``python -m config.reliability_gate``. Sem rede."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = resolve_contract("reliability-gate.yaml")
RAW_COMMAND = "rm -rf /var/sentinel-reliability-do-not-store"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    """Roda a CLI no repositório e captura stdout e stderr."""
    return subprocess.run(
        [sys.executable, "-m", "config.reliability_gate", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def effect_args(
    ledger: Path,
    *,
    command: str = RAW_COMMAND,
    pattern_id: str = "ask.shell.rm",
    prompt: str = "PROMPT_DEMO.md",
    task_line: str = "- [ ] wipe the scratch dir",
) -> list[str]:
    """Argumentos da chave de side effect, com ledger temporário."""
    return [
        "--prompt",
        prompt,
        "--task-line",
        task_line,
        "--pattern-id",
        pattern_id,
        "--command",
        command,
        "--ledger",
        str(ledger),
        "--contract",
        str(CONTRACT_PATH),
    ]


def json_stdout(stdout: str) -> dict[str, object]:
    """Um único objeto JSON. Falha se o stdout não for objeto."""
    parsed = json.loads(stdout)
    if not isinstance(parsed, dict):
        raise AssertionError("stdout must be one JSON object")
    return parsed


def ledger_lines(ledger: Path) -> list[dict[str, object]]:
    """Lê o JSONL. Linha inválida sobe ``json.JSONDecodeError``."""
    lines: list[dict[str, object]] = []
    for raw in ledger.read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        item = json.loads(raw)
        if not isinstance(item, dict):
            raise AssertionError("ledger line must be an object")
        lines.append(item)
    return lines
