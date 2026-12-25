"""Task 102 — prefetch devolve só o slug, no máximo 20 linhas."""

from __future__ import annotations

import contextlib
import json
from io import StringIO
from pathlib import Path

from pytest import CaptureFixture

from config.memory_gate.cli import main
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = resolve_contract("memory-gate.yaml")


def _prefetch(store: Path, slug: str) -> tuple[int, str]:
    stdout = StringIO()
    with contextlib.redirect_stdout(stdout):
        code = main(
            [
                "prefetch",
                "--contract",
                str(CONTRACT),
                "--store",
                str(store),
                "--slug",
                slug,
            ]
        )
    return code, stdout.getvalue()


def _write_store(store: Path, sessions: str, semantic: str) -> None:
    store.mkdir(parents=True)
    (store / "sessions.jsonl").write_text(sessions, encoding="utf-8")
    (store / "MEMORY.md").write_text(semantic, encoding="utf-8")


def test_prefetch_filters_by_slug(tmp_path: Path) -> None:
    store = tmp_path / "memory"
    line_a = json.dumps(
        {
            "ts": "2026-10-01T00:00:00+00:00",
            "slug": "alpha",
            "funcionou": "linha-alpha",
            "falhou": "a",
            "nao_repetir": "a",
        },
        separators=(",", ":"),
    )
    line_b = json.dumps(
        {
            "ts": "2026-10-02T00:00:00+00:00",
            "slug": "beta",
            "funcionou": "linha-beta",
            "falhou": "b",
            "nao_repetir": "b",
        },
        separators=(",", ":"),
    )
    semantic = (
        "## alpha — 2026-10-01\n"
        "- Funcionou: bloco-alpha\n"
        "- Falhou: a\n"
        "- Não repetir: a\n"
        "\n"
        "## beta — 2026-10-02\n"
        "- Funcionou: bloco-beta\n"
        "- Falhou: b\n"
        "- Não repetir: b\n"
    )
    _write_store(store, line_a + "\n" + line_b + "\n", semantic)
    code, stdout = _prefetch(store, "alpha")
    assert code == 0
    assert "bloco-alpha" in stdout
    assert "linha-alpha" in stdout
    assert "bloco-beta" not in stdout
    assert "linha-beta" not in stdout


def test_prefetch_limits_to_twenty_lines(tmp_path: Path) -> None:
    store = tmp_path / "memory"
    lines = []
    for index in range(25):
        lines.append(
            json.dumps(
                {
                    "ts": f"2026-10-01T00:00:{index:02d}+00:00",
                    "slug": "alpha",
                    "funcionou": f"episodio-{index:02d}",
                    "falhou": "x",
                    "nao_repetir": "x",
                },
                separators=(",", ":"),
            )
        )
    _write_store(
        store,
        "\n".join(lines) + "\n",
        "## alpha — 2026-10-01\n- Funcionou: unico\n",
    )
    code, stdout = _prefetch(store, "alpha")
    assert code == 0
    assert "episodio-00" not in stdout
    assert "episodio-04" not in stdout
    assert "episodio-05" in stdout
    assert "episodio-24" in stdout
    returned = [line for line in stdout.splitlines() if line.startswith("{")]
    assert len(returned) == 20


def test_prefetch_missing_store_exits_zero(
    tmp_path: Path, capsys: CaptureFixture[str]
) -> None:
    missing = tmp_path / "nao-existe"
    code, stdout = _prefetch(missing, "alpha")
    assert code == 0
    assert stdout.strip() == ""
    captured = capsys.readouterr()
    assert "WARN" in captured.err
