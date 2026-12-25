"""Task 135 — generate inclui pr; hooks bloqueiam com mensagem de pull request."""

from __future__ import annotations

from pathlib import Path

from config.agent_policies.generate import generate_artifacts
from config.agent_policies.hooks import claude_pretooluse, cursor_before_shell

_PUSH = "git push origin main"


def test_generate_includes_deny_and_pr(contract_yaml_path: Path) -> None:
    result = generate_artifacts(contract_path=contract_yaml_path)
    deny = result.claude_deny
    assert any("rm -rf" in entry for entry in deny)
    assert "Bash(git push:*main*)" in deny
    assert "Bash(airflow dags:*)" in deny
    assert "Bash(git push --force:*)" not in deny
    assert "Bash(git reset --hard:*)" not in deny


def test_claude_pr_exits_2() -> None:
    code, body = claude_pretooluse.handle_payload(
        {"tool_input": {"command": _PUSH}}
    )
    assert code == 2
    assert body["permission"] == "deny"


def test_cursor_pr_permission_deny() -> None:
    body = cursor_before_shell.handle_payload({"command": _PUSH})
    assert body["permission"] == "deny"


def test_pr_message_mentions_pull_request() -> None:
    _, claude = claude_pretooluse.handle_payload(
        {"tool_input": {"command": _PUSH}}
    )
    cursor = cursor_before_shell.handle_payload({"command": _PUSH})
    assert "pull request" in claude["message"].lower()
    assert "pull request" in cursor["message"].lower()
