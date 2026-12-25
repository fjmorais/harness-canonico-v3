"""Task 122 — agent eval-judge e call site fail-soft no build."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CLAUDE_AGENT = REPO_ROOT / ".claude" / "agents" / "workflow" / "eval-judge.md"
CURSOR_AGENT = REPO_ROOT / ".cursor" / "agents" / "workflow" / "eval-judge.md"
CLAUDE_BUILD = REPO_ROOT / ".claude" / "agents" / "workflow" / "harness-build.md"
CURSOR_BUILD = REPO_ROOT / ".cursor" / "agents" / "workflow" / "harness-build.md"


def test_eval_judge_packet_and_verdict() -> None:
    text = CLAUDE_AGENT.read_text(encoding="utf-8")
    lowered = text.lower()
    assert "model: inherit" in text
    assert "sessão limpa" in lowered
    assert "diff" in lowered
    assert "rubrica" in lowered
    assert ".claude/projetos/{slug}/eval/judge.md" in text
    assert ".cursor/projetos/{slug}/eval/judge.md" in text
    for verdict in ("aprovado", "ressalvas", "bloqueado"):
        assert verdict in lowered
    assert "não corrige" in lowered
    assert "transcript" in lowered
    assert "handoff" in lowered


def test_harness_build_calls_judge_fail_soft() -> None:
    text = CLAUDE_BUILD.read_text(encoding="utf-8")
    run_at = text.index("python -m config.eval_gate run")
    judge_at = text.index("eval-judge", run_at)
    window = text[run_at : judge_at + 900].lower()
    assert "fail-soft" in window
    assert "diff ausente" in window
    assert "não derruba" in window


def test_eval_judge_mirrored() -> None:
    claude_agent = CLAUDE_AGENT.read_text(encoding="utf-8")
    cursor_agent = CURSOR_AGENT.read_text(encoding="utf-8")
    assert claude_agent == cursor_agent
    claude_build = CLAUDE_BUILD.read_text(encoding="utf-8")
    cursor_build = CURSOR_BUILD.read_text(encoding="utf-8")
    assert "python -m config.eval_gate run" in cursor_build
    assert "eval-judge" in cursor_build
    assert "fail-soft" in cursor_build
    claude_section = _eval_section(claude_build)
    assert claude_section == _eval_section(cursor_build)
    assert "eval-judge" in claude_section


def test_eval_judge_does_not_block_ship() -> None:
    text = CLAUDE_AGENT.read_text(encoding="utf-8")
    lowered = text.lower()
    assert "não bloqueia o ship" in lowered
    assert "via openrouter" not in lowered
    assert "use openrouter" not in lowered
    assert "eval-runner" not in lowered
    assert "adversarial-judge" in lowered


def _eval_section(text: str) -> str:
    start = text.index("## Eval (eval-gate)")
    end = text.index("### 6. Fechar a task", start)
    return text[start:end]
