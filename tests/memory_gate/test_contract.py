"""Task 99 — contrato versionado e loader tipado do memory-gate."""

from __future__ import annotations

from pathlib import Path

import pytest

from config.memory_gate import MemoryGateContract
from config.memory_gate.contract import MemoryLimits
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = resolve_contract("memory-gate.yaml")


def test_load_contract_limits() -> None:
    assert CONTRACT_PATH.is_file(), (
        f"Fonte única ausente: {CONTRACT_PATH}. Crie memory-gate.yaml no caminho resolvido."
    )
    contract = MemoryGateContract.load(CONTRACT_PATH)
    assert contract.version >= 1
    assert isinstance(contract.limits, MemoryLimits)
    assert contract.limits.max_episode_bytes == 2_097_152
    assert contract.limits.prefetch_max_lines == 20
    assert contract.paths.sessions_file == "sessions.jsonl"
    assert contract.paths.semantic_file == "MEMORY.md"
    assert set(contract.lesson.required_fields) >= {
        "ts",
        "slug",
        "funcionou",
        "falhou",
        "nao_repetir",
    }


def test_invalid_contract_fails(tmp_path: Path) -> None:
    empty_limits = tmp_path / "empty-limits.yaml"
    empty_limits.write_text("version: 1\nlimits:\n", encoding="utf-8")
    with pytest.raises(ValueError, match="limits"):
        MemoryGateContract.load(empty_limits)

    missing_lesson = tmp_path / "missing-lesson.yaml"
    missing_lesson.write_text(
        "version: 1\n"
        "limits:\n"
        "  max_episode_bytes: 2097152\n"
        "  prefetch_max_lines: 20\n"
        "paths:\n"
        "  sessions_file: sessions.jsonl\n"
        "  semantic_file: MEMORY.md\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="lesson"):
        MemoryGateContract.load(missing_lesson)


def test_package_importable() -> None:
    import config.memory_gate as package

    assert package.MemoryGateContract is MemoryGateContract
    contract = MemoryGateContract.load(CONTRACT_PATH)
    assert contract.limits.max_episode_bytes == 2_097_152
