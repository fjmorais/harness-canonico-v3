"""Task 141 — unknown names and tools outside the mounted list."""

from __future__ import annotations

import json
from pathlib import Path

from tests.tool_registry.support import SENTINEL, dumps, error_body, manifest, run_cli


def test_unknown_tool_is_schema_violation(tmp_path: Path) -> None:
    mounted = manifest(tmp_path, ["Read"])
    proc = run_cli(
        mounted,
        tool="NotInCatalog",
        args=dumps({"path": SENTINEL}),
    )
    assert proc.returncode == 2
    error = error_body(proc.stdout)["error"]
    assert isinstance(error, dict)
    assert error["type"] == "schema_violation"
    assert error["type"] != "retryable"


def test_tool_outside_mount_is_schema_violation(tmp_path: Path) -> None:
    mounted = manifest(tmp_path, ["Write"])
    proc = run_cli(mounted, tool="Read", args=dumps({"path": "notes.txt"}))
    assert proc.returncode == 2
    error = error_body(proc.stdout)["error"]
    assert isinstance(error, dict)
    assert error["type"] == "schema_violation"
    assert "field 'tools'" in str(error["message"])
    assert "Read" in str(error["message"])


def test_name_error_omits_argument_value(tmp_path: Path) -> None:
    mounted = manifest(tmp_path, ["Read"])
    proc = run_cli(
        mounted,
        tool="NotInCatalog",
        args=dumps({"path": SENTINEL}),
    )
    error = error_body(proc.stdout)["error"]
    assert isinstance(error, dict)
    message = str(error["message"])
    assert "NotInCatalog" in message
    assert "schema_violation" in message
    assert "field 'tool'" in message
    assert SENTINEL not in proc.stdout
    assert json.loads(proc.stdout)["ok"] is False
