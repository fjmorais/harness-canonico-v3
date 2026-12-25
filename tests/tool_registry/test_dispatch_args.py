"""Task 142 — arguments that break the published schema."""

from __future__ import annotations

from pathlib import Path

from config.tool_registry.schema import ArgumentSchema
from tests.tool_registry.support import (
    SENTINEL,
    contract,
    dumps,
    error_body,
    example_object,
    manifest,
    run_cli,
)


def test_missing_required_field(tmp_path: Path) -> None:
    entry = contract().tools["Read"]
    field = entry.schema.required[0]
    payload = example_object(entry.schema)
    del payload[field]
    proc = run_cli(manifest(tmp_path, ["Read"]), tool="Read", args=dumps(payload))
    assert proc.returncode == 2
    error = error_body(proc.stdout)["error"]
    assert isinstance(error, dict)
    assert error["type"] == "schema_violation"
    assert field in str(error["message"])


def test_wrong_type_and_extra_key(tmp_path: Path) -> None:
    entry = contract().tools["Read"]
    field = entry.schema.required[0]
    child = entry.schema.fields[field]
    wrong = example_object(entry.schema)
    wrong[field] = _wrong_type(child)
    mounted = manifest(tmp_path, ["Read"])
    wrong_proc = run_cli(mounted, tool="Read", args=dumps(wrong))
    assert wrong_proc.returncode == 2
    wrong_error = error_body(wrong_proc.stdout)["error"]
    assert isinstance(wrong_error, dict)
    assert wrong_error["type"] == "schema_violation"
    assert field in str(wrong_error["message"])

    extra = example_object(entry.schema)
    extra["injected"] = SENTINEL
    extra_proc = run_cli(mounted, tool="Read", args=dumps(extra))
    assert extra_proc.returncode == 2
    extra_error = error_body(extra_proc.stdout)["error"]
    assert isinstance(extra_error, dict)
    assert extra_error["type"] == "schema_violation"
    assert "injected" in str(extra_error["message"])
    assert SENTINEL not in extra_proc.stdout


def test_invalid_json_omits_body(tmp_path: Path) -> None:
    body = "NOT_JSON_SENTINEL_zz"
    proc = run_cli(manifest(tmp_path, ["Read"]), tool="Read", args=body)
    assert proc.returncode == 2
    error = error_body(proc.stdout)["error"]
    assert isinstance(error, dict)
    assert error["type"] == "schema_violation"
    assert body not in proc.stdout


def _wrong_type(schema: ArgumentSchema) -> object:
    if schema.type_name == "string":
        return 1
    return "wrong-type"
