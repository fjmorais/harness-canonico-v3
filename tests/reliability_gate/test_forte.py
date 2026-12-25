"""Pipeline e fluxo perguntam quando o passo ficou no meio."""

from __future__ import annotations

from pathlib import Path

from config.reliability_gate.paths import ledger_path_for_prompt, ledger_path_for_scope
from tests.reliability_gate.support import (
    CONTRACT_PATH,
    RAW_COMMAND,
    effect_args,
    json_stdout,
    ledger_lines,
    run_cli,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
SECRET = "token = 'super-secret-value'"


def test_ledgers_do_not_share_a_file() -> None:
    dev = ledger_path_for_prompt("PROMPT_DEMO.md")
    pipeline = ledger_path_for_scope("pipeline", project="demo")
    fluxo = ledger_path_for_scope("fluxo", project="demo")
    assert len({dev.name, pipeline.name, fluxo.name}) == 3
    assert pipeline.name.startswith("LEDGER_PIPELINE_")
    assert fluxo.name.startswith("LEDGER_FLUXO_")


def test_pipeline_and_flow_ask_until_a_person_chooses(tmp_path: Path) -> None:
    pipeline = tmp_path / "LEDGER_PIPELINE_demo.jsonl"
    fluxo = tmp_path / "LEDGER_FLUXO_demo.jsonl"
    opened = _check("pipeline", "etapa-1", pipeline)
    assert opened.returncode == 0
    assert json_stdout(opened.stdout) == {"ok": True, "action": "run"}
    again = _check("pipeline", "etapa-1", pipeline)
    assert again.returncode == 2
    assert json_stdout(again.stdout)["reason"] == "pending"
    assert json_stdout(again.stdout)["action"] == "ask"

    flow = _check("fluxo", "fase-3", fluxo)
    assert flow.returncode == 0
    paused = _check("fluxo", "fase-3", fluxo)
    assert paused.returncode == 2
    assert json_stdout(paused.stdout)["reason"] == "pending"
    assert pipeline.resolve() != fluxo.resolve()
    assert "etapa-1" not in fluxo.read_text(encoding="utf-8")

    skipped = _verb("skip", "pipeline", "etapa-1", pipeline)
    assert skipped.returncode == 0
    assert json_stdout(skipped.stdout)["action"] == "skip"
    repeated = _verb("rerun", "fluxo", "fase-3", fluxo)
    assert repeated.returncode == 0
    resumed = _check("fluxo", "fase-3", fluxo)
    assert resumed.returncode == 0
    assert json_stdout(resumed.stdout)["action"] == "run"


def test_command_text_never_lands_in_the_new_ledgers(tmp_path: Path) -> None:
    ledger = tmp_path / "LEDGER_PIPELINE_demo.jsonl"
    refused = _check("pipeline", "etapa-1", ledger, command=RAW_COMMAND)
    assert refused.returncode == 2
    assert json_stdout(refused.stdout)["reason"] == "io"
    assert not ledger.exists()
    assert RAW_COMMAND not in refused.stdout
    assert SECRET not in refused.stderr

    accepted = _check("pipeline", "etapa-1", ledger)
    assert accepted.returncode == 0
    text = ledger.read_text(encoding="utf-8")
    assert RAW_COMMAND not in text
    assert SECRET not in text
    assert "command" not in ledger_lines(ledger)[-1]
    package = REPO_ROOT / "config" / "reliability_gate"
    source = "\n".join(
        path.read_text(encoding="utf-8") for path in package.glob("*.py")
    )
    assert "agent_policies" not in source


def test_validar_breaker_stays_on_the_dev_ledger(tmp_path: Path) -> None:
    dev = tmp_path / "LEDGER_DEMO.jsonl"
    pipeline = tmp_path / "LEDGER_PIPELINE_demo.jsonl"
    for _ in range(3):
        proc = run_cli(
            "record",
            "--breaker",
            "fail",
            "--prompt",
            "PROMPT_DEMO.md",
            "--task-line",
            "- [ ] wipe the scratch dir",
            "--ledger",
            str(dev),
            "--contract",
            str(CONTRACT_PATH),
        )
        assert proc.returncode == 0
    blocked = run_cli("check", *effect_args(dev))
    assert json_stdout(blocked.stdout)["reason"] == "breaker"

    ignored = run_cli(
        "record",
        "--breaker",
        "fail",
        "--scope",
        "pipeline",
        "--project",
        "demo",
        "--stage",
        "etapa-1",
        "--ledger",
        str(pipeline),
        "--contract",
        str(CONTRACT_PATH),
    )
    assert ignored.returncode == 2
    assert not pipeline.exists()
    still = run_cli("check", *effect_args(dev))
    assert json_stdout(still.stdout)["reason"] == "breaker"
    fresh = _check("pipeline", "etapa-1", pipeline)
    assert json_stdout(fresh.stdout)["action"] == "run"


def test_flow_and_pipeline_call_sites_are_mirrored() -> None:
    pairs = (
        (
            REPO_ROOT / ".claude/agents/workflow/harness-build.md",
            REPO_ROOT / ".cursor/agents/workflow/harness-build.md",
            "--scope fluxo",
        ),
        (
            REPO_ROOT / ".claude/agents/data-engineering/pipeline-architect.md",
            REPO_ROOT / ".cursor/agents/data-engineering/pipeline-architect.md",
            "--scope pipeline",
        ),
    )
    for claude, cursor, flag in pairs:
        left = claude.read_text(encoding="utf-8")
        right = cursor.read_text(encoding="utf-8")
        assert left == right
        assert flag in left
        assert "não escolhe" in left
        assert "--command" in left


def _check(
    scope: str,
    stage: str,
    ledger: Path,
    *,
    command: str = "",
) -> object:
    args = [
        "check",
        "--scope",
        scope,
        "--project",
        "demo",
        "--stage",
        stage,
        "--pattern-id",
        "ask.shell.rm",
        "--ledger",
        str(ledger),
        "--contract",
        str(CONTRACT_PATH),
    ]
    if command:
        args.extend(["--command", command])
    return run_cli(*args)


def _verb(verb: str, scope: str, stage: str, ledger: Path) -> object:
    return run_cli(
        verb,
        "--scope",
        scope,
        "--project",
        "demo",
        "--stage",
        stage,
        "--pattern-id",
        "ask.shell.rm",
        "--ledger",
        str(ledger),
        "--contract",
        str(CONTRACT_PATH),
    )
