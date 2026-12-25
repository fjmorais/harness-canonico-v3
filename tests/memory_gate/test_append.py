"""Task 100 — append é a única escrita da linha de episódio."""

from __future__ import annotations

import json
from pathlib import Path

from config.memory_gate.cli import main
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = resolve_contract("memory-gate.yaml")


def _invoke(store: Path, *extra: str) -> int:
    return main(
        [
            "append",
            "--contract",
            str(CONTRACT),
            "--store",
            str(store),
            *extra,
        ]
    )


def test_append_writes_lesson_line(tmp_path: Path) -> None:
    store = tmp_path / "memory"
    code = _invoke(
        store,
        "--slug",
        "memory-gate",
        "--funcionou",
        "o loader passou",
        "--falhou",
        "nada nesta fatia",
        "--nao-repetir",
        "nao gravar markdown aqui",
    )
    assert code == 0
    sessions = store / "sessions.jsonl"
    lines = [
        line
        for line in sessions.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(lines) == 1
    payload = json.loads(lines[0])
    assert payload["slug"] == "memory-gate"
    assert payload["funcionou"] == "o loader passou"
    assert payload["falhou"] == "nada nesta fatia"
    assert payload["nao_repetir"] == "nao gravar markdown aqui"
    assert "T" in payload["ts"]
    datetime_ok = payload["ts"]
    assert datetime_ok.endswith("+00:00") or datetime_ok.endswith("Z")


def test_append_requires_slug(tmp_path: Path) -> None:
    store = tmp_path / "memory"
    store.mkdir()
    sessions = store / "sessions.jsonl"
    sessions.write_text("", encoding="utf-8")
    code = _invoke(
        store,
        "--slug",
        "   ",
        "--funcionou",
        "x",
        "--falhou",
        "y",
        "--nao-repetir",
        "z",
    )
    assert code != 0
    assert sessions.read_text(encoding="utf-8") == ""


def test_append_leaves_semantic_file_unchanged(tmp_path: Path) -> None:
    store = tmp_path / "memory"
    store.mkdir()
    semantic = store / "MEMORY.md"
    original = "## outro — 2026-01-01\n- Funcionou: intacto\n"
    semantic.write_text(original, encoding="utf-8")
    code = _invoke(
        store,
        "--slug",
        "memory-gate",
        "--funcionou",
        "linha nova",
        "--falhou",
        "sem bloco",
        "--nao-repetir",
        "nao mexer no markdown",
    )
    assert code == 0
    assert semantic.read_text(encoding="utf-8") == original
    assert (store / "sessions.jsonl").is_file()
