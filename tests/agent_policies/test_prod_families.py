"""Task 134 — famílias Airflow e Unity Catalog com marca de produção."""

from __future__ import annotations

from pathlib import Path

from config.agent_policies.contract import AgentPoliciesContract
from config.agent_policies.matcher import match_command
from config.agent_policies.profile import load_project_profile


def _contract(path: Path) -> AgentPoliciesContract:
    return AgentPoliciesContract.load(path)


def test_airflow_prod_marker_is_pr(contract_yaml_path: Path) -> None:
    contract = _contract(contract_yaml_path)
    commands = (
        "airflow dags trigger sales_prod",
        "airflow dags unpause production_daily",
        "airflow dags publish dag_prod",
    )
    for command in commands:
        decision = match_command(command, contract)
        assert decision.action == "pr", command
        assert decision.family_id == "airflow"
        assert "pull request" in decision.message.lower()


def test_airflow_without_marker_allows(contract_yaml_path: Path) -> None:
    contract = _contract(contract_yaml_path)
    for command in (
        "airflow dags trigger sales_daily",
        "airflow dags unpause sandbox_daily",
        "airflow dags publish local_dag",
    ):
        assert match_command(command, contract).action == "allow", command


def test_uc_prod_suffix_is_pr(contract_yaml_path: Path) -> None:
    contract = _contract(contract_yaml_path)
    decision = match_command(
        "INSERT INTO sales_prod.bronze.events VALUES (1)",
        contract,
    )
    assert decision.action == "pr"
    assert decision.family_id == "databricks-uc"
    assert "pull request" in decision.message.lower()


def test_uc_non_prod_allows(contract_yaml_path: Path) -> None:
    contract = _contract(contract_yaml_path)
    for command in (
        "INSERT INTO dev.bronze.events VALUES (1)",
        "INSERT INTO sandbox.gold.t VALUES (1)",
    ):
        assert match_command(command, contract).action == "allow", command


def test_destructive_prod_stays_deny(contract_yaml_path: Path) -> None:
    contract = _contract(contract_yaml_path)
    drop = match_command("DROP TABLE sales_prod.bronze.t", contract)
    truncate = match_command("TRUNCATE TABLE sales_prod.bronze.t", contract)
    overwrite = match_command(
        'df.write.mode("overwrite").save("s3://bucket/prod/path")',
        contract,
    )
    assert drop.action == "deny"
    assert truncate.action == "deny"
    assert overwrite.action == "deny"
    assert overwrite.family_id == "databricks-uc"

    plain = match_command(
        'df.write.mode("overwrite").save("s3://bucket/dev/path")',
        contract,
    )
    assert plain.action == "allow"


def test_profile_markers_override_defaults(
    contract_yaml_path: Path,
    tmp_path: Path,
) -> None:
    contract = _contract(contract_yaml_path)
    custom = tmp_path / "project_profile.yaml"
    custom.write_text(
        "prod_markers:\n  - live\ncatalog_suffix: _live\n",
        encoding="utf-8",
    )
    profile = load_project_profile(custom)

    assert (
        match_command(
            "airflow dags trigger live_sales",
            contract,
            profile=profile,
        ).action
        == "pr"
    )
    assert (
        match_command(
            "airflow dags trigger sales_prod",
            contract,
            profile=profile,
        ).action
        == "allow"
    )
    assert (
        match_command(
            "INSERT INTO sales_live.bronze.t VALUES (1)",
            contract,
            profile=profile,
        ).action
        == "pr"
    )
    assert (
        match_command(
            "INSERT INTO sales_prod.bronze.t VALUES (1)",
            contract,
            profile=profile,
        ).action
        == "allow"
    )

    partial = tmp_path / "partial.yaml"
    partial.write_text("families:\n", encoding="utf-8")
    defaults = load_project_profile(partial)
    assert (
        match_command(
            "airflow dags trigger sales_prod",
            contract,
            profile=defaults,
        ).action
        == "pr"
    )
    assert (
        match_command(
            "INSERT INTO sales_prod.bronze.t VALUES (1)",
            contract,
            profile=defaults,
        ).action
        == "pr"
    )
