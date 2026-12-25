"""Task 143 — write tools need the caller flag; read tools ignore it."""

from __future__ import annotations

from pathlib import Path

from tests.tool_registry.support import (
    SENTINEL,
    contract,
    dumps,
    error_body,
    example_object,
    manifest,
    run_cli,
)


def test_write_without_flag_is_permission(tmp_path: Path) -> None:
    entry = contract().tools["Write"]
    payload = example_object(entry.schema)
    string_fields = [
        name
        for name, child in entry.schema.fields.items()
        if child.type_name == "string"
    ]
    payload[string_fields[0]] = SENTINEL
    proc = run_cli(manifest(tmp_path, ["Write"]), tool="Write", args=dumps(payload))
    assert proc.returncode == 2
    error = error_body(proc.stdout)["error"]
    assert isinstance(error, dict)
    assert error["type"] == "permission"
    assert "Write" in str(error["message"])
    assert "permission" in str(error["message"])
    assert "field 'escalated'" in str(error["message"])
    assert SENTINEL not in proc.stdout


def test_write_with_flag_exits_0(tmp_path: Path) -> None:
    entry = contract().tools["Write"]
    proc = run_cli(
        manifest(tmp_path, ["Write"]),
        tool="Write",
        args=dumps(example_object(entry.schema)),
        escalated=True,
    )
    assert proc.returncode == 0
    assert error_body(proc.stdout) == {"ok": True}


def test_read_ignores_escalated_flag(tmp_path: Path) -> None:
    entry = contract().tools["Read"]
    proc = run_cli(
        manifest(tmp_path, ["Read"]),
        tool="Read",
        args=dumps(example_object(entry.schema)),
        escalated=True,
    )
    assert proc.returncode == 0
    assert error_body(proc.stdout) == {"ok": True}
