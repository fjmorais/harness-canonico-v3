"""Aprovação, dispensa, dado pessoal e leitura só do que foi aprovado."""

from __future__ import annotations

import contextlib
from io import StringIO
from pathlib import Path

from config.memory_gate.cli import main
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = resolve_contract("memory-gate.yaml")


def _run(argv: list[str]) -> tuple[int, str, str]:
    stdout, stderr = StringIO(), StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = main(argv)
    return code, stdout.getvalue(), stderr.getvalue()


def _extract(
    store: Path, run_id: str, *, funcionou: str = "ok", extra: list[str] | None = None
) -> tuple[int, str, str]:
    argv = [
        "extract",
        "--contract",
        str(CONTRACT),
        "--store",
        str(store),
        "--slug",
        "alpha",
        "--run-id",
        run_id,
        "--funcionou",
        funcionou,
        "--falhou",
        "nada",
        "--nao-repetir",
        "nao repetir",
        *(extra or []),
    ]
    return _run(argv)


def test_personal_data_blocks_without_writing(tmp_path: Path) -> None:
    store = tmp_path / "memory"
    code, _out, err = _extract(store, "run-pii", funcionou="pessoa@example.com")
    assert code == 1
    assert "dado pessoal bloqueado" in err
    assert not (store / "sessions.jsonl").exists()


def test_personal_data_exception_stays_pending(tmp_path: Path) -> None:
    store = tmp_path / "memory"
    code, _out, err = _extract(
        store,
        "run-ex",
        funcionou="pessoa@example.com",
        extra=["--excecao-pii", "pessoa autorizou o registro"],
    )
    assert code == 0, err
    pending, out, err_pending = _run(
        ["pendencias", "--contract", str(CONTRACT), "--store", str(store)]
    )
    assert pending == 0, err_pending
    assert "run-ex" in out
    prefetch, body, _err = _run(
        [
            "prefetch",
            "--contract",
            str(CONTRACT),
            "--store",
            str(store),
            "--slug",
            "alpha",
        ]
    )
    assert prefetch == 0
    assert body == ""


def test_prefetch_returns_only_approved(tmp_path: Path) -> None:
    store = tmp_path / "memory"
    assert _extract(store, "run-ok", funcionou="visivel")[0] == 0
    hidden, _out, _err = _run(
        [
            "prefetch",
            "--contract",
            str(CONTRACT),
            "--store",
            str(store),
            "--slug",
            "alpha",
        ]
    )
    assert hidden == 0
    assert (
        _run(
            [
                "aprovar",
                "--contract",
                str(CONTRACT),
                "--store",
                str(store),
                "--run-id",
                "run-ok",
            ]
        )[0]
        == 0
    )
    code, body, err = _run(
        [
            "prefetch",
            "--contract",
            str(CONTRACT),
            "--store",
            str(store),
            "--slug",
            "alpha",
        ]
    )
    assert code == 0, err
    assert "visivel" in body


def test_dispense_is_recorded_and_not_read(tmp_path: Path) -> None:
    store = tmp_path / "memory"
    code, _out, err = _run(
        [
            "dispensar",
            "--contract",
            str(CONTRACT),
            "--store",
            str(store),
            "--slug",
            "alpha",
            "--run-id",
            "run-skip",
            "--motivo",
            "nada a guardar",
        ]
    )
    assert code == 0, err
    code_again, _out_again, err_again = _run(
        [
            "dispensar",
            "--contract",
            str(CONTRACT),
            "--store",
            str(store),
            "--slug",
            "alpha",
            "--run-id",
            "run-skip",
            "--motivo",
            "nada a guardar",
        ]
    )
    assert code_again == 0, err_again
    lines = [
        line
        for line in (store / "sessions.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(lines) == 1
    prefetch, body, _err = _run(
        [
            "prefetch",
            "--contract",
            str(CONTRACT),
            "--store",
            str(store),
            "--slug",
            "alpha",
        ]
    )
    assert prefetch == 0
    assert "nada a guardar" not in body
