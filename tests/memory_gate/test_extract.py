"""Task 101 — extract chama append e acrescenta o bloco semântico."""

from __future__ import annotations

import json
from pathlib import Path

from config.memory_gate.cli import main
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = resolve_contract("memory-gate.yaml")


def _invoke(store: Path, *extra: str, run_id: str = "run-1") -> int:
    return main(
        [
            "extract",
            "--contract",
            str(CONTRACT),
            "--store",
            str(store),
            "--slug",
            "memory-gate",
            "--run-id",
            run_id,
            *extra,
        ]
    )


def test_extract_appends_lesson_line(tmp_path: Path) -> None:
    store = tmp_path / "memory"
    code = _invoke(
        store,
        "--funcionou",
        "o extract gravou",
        "--falhou",
        "sem modelo",
        "--nao-repetir",
        "nao abrir segundo escritor",
    )
    assert code == 0
    lines = [
        line
        for line in (store / "sessions.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(lines) == 1
    payload = json.loads(lines[0])
    assert payload["slug"] == "memory-gate"
    assert payload["status"] == "pending"
    assert payload["run_id"] == "run-1"
    assert payload["funcionou"] == "o extract gravou"
    assert not (store / "MEMORY.md").exists()


def test_extract_appends_semantic_block(tmp_path: Path) -> None:
    store = tmp_path / "memory"
    code = _invoke(
        store,
        "--funcionou",
        "bloco visivel",
        "--falhou",
        "markdown nao girou",
        "--nao-repetir",
        "nao deduplicar",
    )
    assert code == 0
    assert (
        main(
            [
                "aprovar",
                "--contract",
                str(CONTRACT),
                "--store",
                str(store),
                "--run-id",
                "run-1",
            ]
        )
        == 0
    )
    text = (store / "MEMORY.md").read_text(encoding="utf-8")
    assert "## memory-gate — " in text
    assert "- Funcionou: bloco visivel" in text
    assert "- Falhou: markdown nao girou" in text
    assert "- Não repetir: nao deduplicar" in text


def test_same_run_id_does_not_duplicate(tmp_path: Path) -> None:
    store = tmp_path / "memory"
    args = (
        "--funcionou",
        "primeira",
        "--falhou",
        "segunda chamada repete",
        "--nao-repetir",
        "sem chave de idempotencia",
    )
    assert _invoke(store, *args, run_id="run-unico") == 0
    assert _invoke(store, *args, run_id="run-unico") == 0
    sessions = (store / "sessions.jsonl").read_text(encoding="utf-8")
    assert len([line for line in sessions.splitlines() if line.strip()]) == 1
    assert (
        main(
            [
                "aprovar",
                "--contract",
                str(CONTRACT),
                "--store",
                str(store),
                "--run-id",
                "run-unico",
            ]
        )
        == 0
    )
    assert (
        main(
            [
                "aprovar",
                "--contract",
                str(CONTRACT),
                "--store",
                str(store),
                "--run-id",
                "run-unico",
            ]
        )
        == 0
    )
    semantic = (store / "MEMORY.md").read_text(encoding="utf-8")
    assert semantic.count("## memory-gate — ") == 1
