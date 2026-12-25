"""Task 133 — severidade pr, precedência e push do tronco."""

from __future__ import annotations

from pathlib import Path

import pytest

from config.agent_policies.contract import AgentPoliciesContract
from config.agent_policies.guard import BYPASS_ENV, evaluate_command
from config.agent_policies.matcher import match_command


def _overlap_contract() -> AgentPoliciesContract:
    return AgentPoliciesContract.from_mapping(
        {
            "version": 1,
            "core_families": ["demo"],
            "families": {
                "demo": {
                    "description": "disputa de severidade",
                    "core": True,
                    "enabled_by_default": True,
                    "patterns": {
                        "hard": {
                            "severity": "deny",
                            "match": "DANGER",
                            "tool_deny": "Bash(danger:*)",
                            "message": "bloqueado",
                        },
                        "review": {
                            "severity": "pr",
                            "match": "REVIEW|DANGER",
                            "tool_deny": "Bash(review:*)",
                            "message": "a mudança segue por pull request",
                        },
                        "soft": {
                            "severity": "ask",
                            "match": "SOFT|REVIEW",
                            "tool_deny": "Bash(soft:*)",
                            "message": "confirma",
                        },
                    },
                }
            },
        }
    )


def test_contract_accepts_pr(contract_yaml_path: Path, tmp_path: Path) -> None:
    contract = AgentPoliciesContract.load(contract_yaml_path)
    severities = {
        pattern.severity
        for family in contract.families
        for pattern in family.patterns
    }
    assert {"deny", "ask", "pr"} <= severities

    rejected = tmp_path / "bad-severity.yaml"
    rejected.write_text(
        "version: 1\n"
        "core_families:\n"
        "  - demo\n"
        "families:\n"
        "  demo:\n"
        "    description: demo\n"
        "    core: true\n"
        "    enabled_by_default: true\n"
        "    patterns:\n"
        "      bad:\n"
        "        severity: block\n"
        "        match: x\n"
        "        tool_deny: \"Bash(x:*)\"\n"
        "        message: nao\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="severity"):
        AgentPoliciesContract.load(rejected)


def test_precedence_deny_pr_ask() -> None:
    contract = _overlap_contract()
    deny_hit = match_command("DANGER", contract)
    pr_hit = match_command("REVIEW", contract)
    ask_hit = match_command("SOFT", contract)
    allow_hit = match_command("ok", contract)

    assert deny_hit.action == "deny"
    assert pr_hit.action == "pr"
    assert ask_hit.action == "ask"
    assert allow_hit.action == "allow"


def test_push_trunk_is_pr(contract_yaml_path: Path) -> None:
    contract = AgentPoliciesContract.load(contract_yaml_path)
    for command in ("git push origin main", "git push origin master"):
        decision = match_command(command, contract)
        assert decision.action == "pr", command
        assert decision.family_id == "git"
        assert "pull request" in decision.message.lower()

    force_and_trunk = match_command("git push --force origin main", contract)
    assert force_and_trunk.action == "pr"

    assert match_command("git push origin HEAD", contract).action == "allow"
    assert match_command("git commit -m 'docs'", contract).action == "allow"
    assert match_command("gh pr create --fill", contract).action == "allow"
    assert match_command("az repos pr create --title x", contract).action == "allow"


def test_push_force_stays_ask(contract_yaml_path: Path) -> None:
    contract = AgentPoliciesContract.load(contract_yaml_path)
    decision = match_command("git push --force origin feature", contract)
    assert decision.action == "ask"
    assert decision.pattern_id == "push-force"


def test_bypass_does_not_unlock_pr(
    contract_yaml_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setenv(BYPASS_ENV, "1")
    result = evaluate_command(
        "git push origin main",
        contract_path=contract_yaml_path,
    )
    assert result.action == "pr"
    assert result.bypassed is False
    assert "pull request" in result.message.lower()
    assert "AUDIT" not in capsys.readouterr().err


def test_bypass_still_unlocks_old_deny(
    contract_yaml_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setenv(BYPASS_ENV, "1")
    result = evaluate_command(
        "rm -rf /tmp/x",
        contract_path=contract_yaml_path,
    )
    assert result.action == "allow"
    assert result.bypassed is True
    err = capsys.readouterr().err
    assert "AUDIT" in err
    assert "shell" in err
    assert "rm-rf" in err
