"""Task 146 — one refusal per call, first defect wins."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.tool_registry.support import (
    contract,
    dumps,
    error_body,
    manifest,
    run_cli,
    run_main,
)

CAP = 2_097_152


def test_file_defect_wins_over_later_args(tmp_path: Path) -> None:
    sentinel = "ORDER_ARGS_BODY_SENTINEL"
    proc = run_cli(tmp_path / "missing.yaml", tool="Read", args=sentinel)
    assert proc.returncode == 2
    error = error_body(proc.stdout)["error"]
    assert isinstance(error, dict)
    assert error["type"] == "schema_violation"
    assert "field 'manifest'" in str(error["message"])
    assert "field 'args'" not in str(error["message"])
    assert sentinel not in proc.stdout


def test_size_wins_over_parse(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    prefix = "SIZE_WINS_PREFIX_zz"
    raw = prefix + ("x" * (CAP + 1 - len(prefix.encode("utf-8"))))
    assert len(raw.encode("utf-8")) == CAP + 1
    code = run_main(manifest(tmp_path, ["Read"]), tool="Read", args=raw)
    out = capsys.readouterr().out
    assert code == 2
    error = error_body(out)["error"]
    assert isinstance(error, dict)
    assert error["type"] == "schema_violation"
    assert "2097152" in str(error["message"])
    assert prefix not in out


def test_unknown_name_wins_over_mount_and_permission(tmp_path: Path) -> None:
    proc = run_cli(
        manifest(tmp_path, ["Read"]),
        tool="GhostWrite",
        args=dumps({"command": "x"}),
    )
    assert proc.returncode == 2
    error = error_body(proc.stdout)["error"]
    assert isinstance(error, dict)
    assert error["type"] == "schema_violation"
    assert "field 'tool'" in str(error["message"])
    assert "field 'tools'" not in str(error["message"])
    assert "field 'escalated'" not in str(error["message"])


def test_bad_args_win_over_permission(tmp_path: Path) -> None:
    entry = contract().tools["Write"]
    proc = run_cli(manifest(tmp_path, ["Write"]), tool="Write", args="{}")
    assert proc.returncode == 2
    error = error_body(proc.stdout)["error"]
    assert isinstance(error, dict)
    assert error["type"] == "schema_violation"
    assert any(field in str(error["message"]) for field in entry.schema.required)
    assert "field 'escalated'" not in str(error["message"])
