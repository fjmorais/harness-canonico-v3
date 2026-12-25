"""Gate puro: sem Cursor, sem rede."""

from __future__ import annotations

from pathlib import Path

from config.context_builder.active_phase import write_active_phase
from config.context_builder.claude_pretooluse import handle_payload
from config.context_builder.contract import ContextBuilderContract
from config.context_builder.tool_gate import contract_tool_name, decide
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = ContextBuilderContract.load(resolve_contract("context-builder.yaml"))


def test_absent_phase_allows_grep(tmp_path: Path) -> None:
    decision = decide(tool_name="Grep", root=tmp_path, contract=CONTRACT)
    assert decision.permission == "allow"
    assert decision.user_message == ""


def test_phase_allows_listed_tool(tmp_path: Path) -> None:
    write_active_phase(root=tmp_path, phase=1, slug="demo")
    decision = decide(tool_name="Read", root=tmp_path, contract=CONTRACT)
    assert decision.permission == "allow"


def test_phase_denies_tool_outside_list(tmp_path: Path) -> None:
    write_active_phase(root=tmp_path, phase=1, slug="demo")
    decision = decide(tool_name="Grep", root=tmp_path, contract=CONTRACT)
    assert decision.permission == "deny"
    assert decision.user_message == "fase 1 não lista Grep"
    deleted = decide(tool_name="Delete", root=tmp_path, contract=CONTRACT)
    assert deleted.permission == "deny"


def test_phase_denies_mcp(tmp_path: Path) -> None:
    write_active_phase(root=tmp_path, phase=1, slug="demo")
    decision = decide(
        tool_name="MCP:cursor-ide-browser:browser_tabs",
        root=tmp_path,
        contract=CONTRACT,
    )
    assert decision.permission == "deny"
    assert "MCP:cursor-ide-browser:browser_tabs" in decision.agent_message


def test_shell_maps_to_bash(tmp_path: Path) -> None:
    assert contract_tool_name("Shell") == "Bash"
    write_active_phase(root=tmp_path, phase=1, slug="demo")
    decision = decide(tool_name="Shell", root=tmp_path, contract=CONTRACT)
    assert decision.permission == "allow"


def test_clear_phase_allows_grep_again(tmp_path: Path) -> None:
    from config.context_builder.active_phase import clear_active_phase

    write_active_phase(root=tmp_path, phase=1, slug="demo")
    clear_active_phase(root=tmp_path)
    decision = decide(tool_name="Grep", root=tmp_path, contract=CONTRACT)
    assert decision.permission == "allow"


def test_claude_adapter_uses_pretooluse_name(tmp_path: Path) -> None:
    write_active_phase(root=tmp_path, phase=1, slug="demo")
    code, body = handle_payload(
        {"tool_name": "Grep", "tool_input": {"pattern": "segredo"}},
        root=tmp_path,
        contract=CONTRACT,
    )
    assert code == 2
    output = body["hookSpecificOutput"]
    assert output["hookEventName"] == "PreToolUse"
    assert output["permissionDecision"] == "deny"
    assert "segredo" not in str(body)
