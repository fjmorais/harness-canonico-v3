"""Task 148 — o contrato default traz versão, teto e limite de falhas."""

from __future__ import annotations

from tests.reliability_gate.support import CONTRACT_PATH


def test_default_contract_cap_and_failures() -> None:
    from config.reliability_gate.contract import ReliabilityContract

    contract = ReliabilityContract.load(CONTRACT_PATH)
    assert contract.version == 1
    assert contract.cap_bytes == 2097152
    assert contract.validar_failures == 3
