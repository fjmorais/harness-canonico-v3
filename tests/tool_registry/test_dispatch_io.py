"""Task 145 — retryable is only an OSError on a path that exists."""

from __future__ import annotations

from pathlib import Path

import pytest

from config.tool_registry.cli import main
from tests.tool_registry.support import CONTRACT_PATH, error_body, manifest, run_cli


def test_oserror_on_existing_file_is_retryable(tmp_path: Path) -> None:
    directory = tmp_path / "manifest-dir"
    directory.mkdir()
    proc = run_cli(directory, tool="Read", args='{"path":"notes.txt"}')
    assert proc.returncode == 1
    error = error_body(proc.stdout)["error"]
    assert isinstance(error, dict)
    assert error["type"] == "retryable"


def test_missing_file_is_not_retryable(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    missing = tmp_path / "missing.yaml"
    proc = run_cli(missing, tool="Read", args='{"path":"notes.txt"}')
    assert proc.returncode == 2
    error = error_body(proc.stdout)["error"]
    assert isinstance(error, dict)
    assert error["type"] == "schema_violation"

    monkeypatch.setattr(
        "config.tool_registry.cli.DEFAULT_CONTRACT",
        tmp_path / "missing-contract.yaml",
    )
    mounted = manifest(tmp_path, ["Read"])
    code = main(
        [
            "dispatch",
            "--tool",
            "Read",
            "--args",
            '{"path":"notes.txt"}',
            "--manifest",
            str(mounted),
        ]
    )
    out = capsys.readouterr().out
    assert code == 2
    missing_contract = error_body(out)["error"]
    assert isinstance(missing_contract, dict)
    assert missing_contract["type"] == "schema_violation"


def test_invalid_content_is_schema_violation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    broken = tmp_path / "broken.yaml"
    broken.write_text("this is not yaml\n", encoding="utf-8")
    proc = run_cli(broken, tool="Read", args='{"path":"notes.txt"}')
    assert proc.returncode == 2
    broken_error = error_body(proc.stdout)["error"]
    assert isinstance(broken_error, dict)
    assert broken_error["type"] == "schema_violation"

    hidden = "#/hidden-sentinel"
    text = CONTRACT_PATH.read_text(encoding="utf-8")
    text = text.replace(
        "    schema:\n",
        f'    schema:\n      $ref: "{hidden}"\n',
        1,
    )
    bad_contract = tmp_path / "bad-contract.yaml"
    bad_contract.write_text(text, encoding="utf-8")
    monkeypatch.setattr(
        "config.tool_registry.cli.DEFAULT_CONTRACT",
        bad_contract,
    )
    code = main(
        [
            "dispatch",
            "--tool",
            "Read",
            "--args",
            '{"path":"notes.txt"}',
            "--manifest",
            str(manifest(tmp_path, ["Read"])),
        ]
    )
    out = capsys.readouterr().out
    assert code == 2
    assert hidden not in out
    keyword_error = error_body(out)["error"]
    assert isinstance(keyword_error, dict)
    assert keyword_error["type"] == "schema_violation"


def test_manifest_without_tools_is_schema_violation(tmp_path: Path) -> None:
    path = tmp_path / "no-tools.yaml"
    path.write_text("phase: 3\n", encoding="utf-8")
    proc = run_cli(path, tool="Read", args='{"path":"notes.txt"}')
    assert proc.returncode == 2
    error = error_body(proc.stdout)["error"]
    assert isinstance(error, dict)
    assert error["type"] == "schema_violation"
    assert "field 'tools'" in str(error["message"])
