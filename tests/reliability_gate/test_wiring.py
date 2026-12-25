"""Task 153 — o executor chama a CLI e o guia separa os dois breakers."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
EXECUTORS = (
    REPO_ROOT / ".claude" / "agents" / "dev" / "dev-loop-executor.md",
    REPO_ROOT / ".cursor" / "agents" / "dev" / "dev-loop-executor.md",
)
SECTION = "## Side effect do reliability-gate"


def _section(text: str) -> str:
    assert SECTION in text
    body = text.split(SECTION, 1)[1]
    return body.split("\n## ", 1)[0]


def test_executor_calls_cli_and_stops_on_ask() -> None:
    for path in EXECUTORS:
        section = _section(path.read_text(encoding="utf-8"))
        assert "python -m config.reliability_gate" in section
        assert "hitl" in section
        assert "afk" in section
        assert "ask" in section
        assert "deny" in section
        assert "`pr`" in section or " pr " in section
        assert "pending" in section
        assert "committed" in section


def test_dev_loop_doc_resume_and_breaker() -> None:
    text = (REPO_ROOT / "docs/get-started/DEV-LOOP.md").read_text(encoding="utf-8")
    assert "LEDGER_" in text
    assert "python -m config.reliability_gate" in text
    assert "/validar" in text
    assert "--resume" in text
    assert "não escolhe" in text
    assert "skip" in text
    assert "rerun" in text


def test_progress_breaker_stays_distinct() -> None:
    text = (REPO_ROOT / "docs/get-started/DEV-LOOP.md").read_text(encoding="utf-8")
    assert "circuit_breaker" in text
    assert "ausência de progresso" in text
    assert "/validar" in text
    assert "não substitui" in text
