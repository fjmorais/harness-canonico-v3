"""Contratos só em config/contracts. A raiz não publica mais o destino antigo."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from config.contract_path import ContractNotFound, resolve_contract

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = (
    "agent-policies.yaml",
    "budget-gate.yaml",
    "context-builder.yaml",
    "data-engineering.yaml",
    "eval-gate.yaml",
    "evidence-gate.yaml",
    "fluxo-events.yaml",
    "git-hygiene.yaml",
    "memory-gate.yaml",
    "reliability-gate.yaml",
    "tool-registry.yaml",
)
GUIDES = (
    "HARNESS-GUIDE.md",
    "COMO-USAR.md",
    "DEV-LOOP.md",
    "GUIA-PASSO-A-PASSO.md",
)
ROOT_DESTINATIONS = CONTRACTS + GUIDES
STACK_MAPS = (
    ROOT / ".claude/skills/install-harness/scripts/stack_map.json",
    ROOT / ".cursor/skills/install-harness/scripts/stack_map.json",
)


def test_contracts_directory_is_the_only_source(tmp_path: Path) -> None:
    preferred = tmp_path / "config" / "contracts" / "budget-gate.yaml"
    preferred.parent.mkdir(parents=True)
    preferred.write_text("version: 1\n", encoding="utf-8")
    (tmp_path / "budget-gate.yaml").write_text("version: 9\n", encoding="utf-8")
    assert resolve_contract("budget-gate.yaml", tmp_path) == preferred


def test_root_file_is_not_a_contract(tmp_path: Path) -> None:
    (tmp_path / "budget-gate.yaml").write_text("version: 1\n", encoding="utf-8")
    with pytest.raises(ContractNotFound) as exc_info:
        resolve_contract("budget-gate.yaml", tmp_path)
    message = str(exc_info.value)
    assert str(tmp_path / "config" / "contracts" / "budget-gate.yaml") in message


def test_absent_contract_names_the_contracts_path(tmp_path: Path) -> None:
    with pytest.raises(ContractNotFound) as exc_info:
        resolve_contract("budget-gate.yaml", tmp_path)
    assert str(tmp_path / "config" / "contracts" / "budget-gate.yaml") in str(exc_info.value)


def test_nested_name_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="inválido"):
        resolve_contract("config/contracts/budget-gate.yaml", tmp_path)


def test_canonical_contracts_live_under_config() -> None:
    for name in CONTRACTS:
        found = resolve_contract(name, ROOT)
        assert found == ROOT / "config" / "contracts" / name
        assert not (ROOT / name).exists()


def test_stack_map_drops_root_destinations() -> None:
    texts = [path.read_text(encoding="utf-8") for path in STACK_MAPS]
    assert texts[0] == texts[1]
    stack = json.loads(texts[0])
    paths = {
        item["path"]
        for category in stack["categories"]
        for item in category["artifacts"]
    }
    assert set(ROOT_DESTINATIONS).isdisjoint(paths)
    for name in GUIDES:
        assert (ROOT / "docs" / "get-started" / name).is_file()
