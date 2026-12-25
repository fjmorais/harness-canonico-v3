"""Task 126 — tetos da sessão e do slug no contrato."""

from __future__ import annotations

from pathlib import Path

from config.budget_gate.contract import BudgetGateContract
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = resolve_contract("budget-gate.yaml")


def test_session_defaults() -> None:
    contract = BudgetGateContract.load(CONTRACT_PATH)
    assert contract.session.max_turns == 320
    assert contract.session.max_minutes == 480
    assert contract.session.soft_ratio == 0.8


def test_slug_defaults_present() -> None:
    contract = BudgetGateContract.load(CONTRACT_PATH)
    assert contract.slug.max_turns == 560
    assert contract.slug.max_minutes == 960
    assert contract.slug.soft_ratio == contract.session.soft_ratio == 0.8
