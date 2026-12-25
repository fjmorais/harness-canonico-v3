"""Task 103 — teto do episódio com corte de cauda. MEMORY.md permanece."""

from __future__ import annotations

from pathlib import Path

from pytest import CaptureFixture

from config.memory_gate.cli import main

MAX_BYTES = 280


def _contract(directory: Path) -> Path:
    path = directory / "memory-gate.yaml"
    path.write_text(
        "version: 1\n"
        "limits:\n"
        f"  max_episode_bytes: {MAX_BYTES}\n"
        "  prefetch_max_lines: 20\n"
        "lesson:\n"
        "  required_fields:\n"
        "    - ts\n"
        "    - slug\n"
        "    - funcionou\n"
        "    - falhou\n"
        "    - nao_repetir\n"
        "paths:\n"
        "  sessions_file: sessions.jsonl\n"
        "  semantic_file: MEMORY.md\n",
        encoding="utf-8",
    )
    return path


def _append(store: Path, contract: Path, marker: str) -> int:
    return main(
        [
            "append",
            "--contract",
            str(contract),
            "--store",
            str(store),
            "--slug",
            "memory-gate",
            "--funcionou",
            marker,
            "--falhou",
            "cap",
            "--nao-repetir",
            "keep-tail",
        ]
    )


def test_append_over_cap_keeps_tail(
    tmp_path: Path, capsys: CaptureFixture[str]
) -> None:
    store = tmp_path / "memory"
    contract = _contract(tmp_path)
    assert _append(store, contract, "marker-first") == 0
    assert _append(store, contract, "marker-mid") == 0
    code = _append(store, contract, "marker-last")
    assert code == 0
    captured = capsys.readouterr()
    assert "keep-tail" in captured.err
    sessions = (store / "sessions.jsonl").read_bytes()
    assert len(sessions) <= MAX_BYTES
    text = sessions.decode("utf-8")
    assert "marker-last" in text
    assert "marker-first" not in text


def test_cap_does_not_trim_semantic_file(tmp_path: Path) -> None:
    store = tmp_path / "memory"
    store.mkdir()
    semantic = store / "MEMORY.md"
    original = (
        "## memory-gate — 2026-01-01\n"
        "- Funcionou: bloco antigo que o teto nao apaga\n"
        "- Falhou: nada\n"
        "- Não repetir: nao rotacionar markdown\n"
    )
    semantic.write_text(original, encoding="utf-8")
    contract = _contract(tmp_path)
    assert _append(store, contract, "marker-first") == 0
    assert _append(store, contract, "marker-mid") == 0
    assert _append(store, contract, "marker-last") == 0
    assert semantic.read_text(encoding="utf-8") == original
    assert len((store / "sessions.jsonl").read_bytes()) <= MAX_BYTES
