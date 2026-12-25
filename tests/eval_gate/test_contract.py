"""Task 117 — contrato das três rubricas e loader que recusa o desconhecido."""

from __future__ import annotations

from pathlib import Path

import pytest

from config.eval_gate import EvalGateContract
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = resolve_contract("eval-gate.yaml")

DE_ASSERTIONS = (
    "no_live_sdk_import",
    "no_secret_literal",
    "rule_id_in_norm",
)
INFRA_ASSERTIONS = (
    "dual_tree_mirror",
    "stack_map_entry",
    "seed_flag_matches_template",
)
REFACTOR_ASSERTIONS = (
    "cli_verbs",
    "yaml_public_keys",
    "pytest_nodeids",
)


def test_contract_loads_three_rubrics() -> None:
    assert CONTRACT_PATH.is_file(), f"Fonte única ausente: {CONTRACT_PATH}"
    contract = EvalGateContract.load(CONTRACT_PATH)
    assert contract.version >= 1
    assert contract.rubric_names == ("de", "infra", "refactor")


def test_de_assertion_ids() -> None:
    contract = EvalGateContract.load(CONTRACT_PATH)
    assert contract.assertions_of("de") == DE_ASSERTIONS
    assert contract.surface_on_case("de") is False


def test_infra_assertion_ids() -> None:
    contract = EvalGateContract.load(CONTRACT_PATH)
    assert contract.assertions_of("infra") == INFRA_ASSERTIONS
    assert contract.surface_on_case("infra") is False


def test_refactor_assertion_ids_and_surface() -> None:
    contract = EvalGateContract.load(CONTRACT_PATH)
    assert contract.assertions_of("refactor") == REFACTOR_ASSERTIONS
    assert contract.surface_on_case("refactor") is True


def test_unknown_assertion_rejected(tmp_path: Path) -> None:
    unknown_assertion = tmp_path / "unknown-assertion.yaml"
    unknown_assertion.write_text(
        "version: 1\n"
        "rubrics:\n"
        "  de:\n"
        "    assertions:\n"
        "      - no_live_sdk_import\n"
        "      - no_secret_literal\n"
        "      - rule_id_in_norm\n"
        "      - invented_check\n"
        "  infra:\n"
        "    assertions:\n"
        "      - dual_tree_mirror\n"
        "      - stack_map_entry\n"
        "      - seed_flag_matches_template\n"
        "  refactor:\n"
        "    surface_on_case: true\n"
        "    assertions:\n"
        "      - cli_verbs\n"
        "      - yaml_public_keys\n"
        "      - pytest_nodeids\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="invented_check"):
        EvalGateContract.load(unknown_assertion)

    unknown_rubric = tmp_path / "unknown-rubric.yaml"
    unknown_rubric.write_text(
        "version: 1\n"
        "rubrics:\n"
        "  de:\n"
        "    assertions:\n"
        "      - no_live_sdk_import\n"
        "      - no_secret_literal\n"
        "      - rule_id_in_norm\n"
        "  infra:\n"
        "    assertions:\n"
        "      - dual_tree_mirror\n"
        "      - stack_map_entry\n"
        "      - seed_flag_matches_template\n"
        "  refactor:\n"
        "    surface_on_case: true\n"
        "    assertions:\n"
        "      - cli_verbs\n"
        "      - yaml_public_keys\n"
        "      - pytest_nodeids\n"
        "  produto:\n"
        "    assertions:\n"
        "      - no_live_sdk_import\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="produto"):
        EvalGateContract.load(unknown_rubric)
