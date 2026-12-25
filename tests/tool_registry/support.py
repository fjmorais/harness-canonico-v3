"""Helpers for the tool-registry CLI tests."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from config.tool_registry.cli import main
from config.tool_registry.contract import ToolRegistryContract
from config.tool_registry.schema import ArgumentSchema
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = resolve_contract("tool-registry.yaml")
SENTINEL = "SENTINEL_ARG_VALUE_9f3a"


def manifest(tmp_path: Path, names: list[str]) -> Path:
    lines = ["tools:", *(f"  - {name}" for name in names)]
    path = tmp_path / "manifest.yaml"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def run_cli(
    manifest_path: Path,
    *,
    tool: str,
    args: str,
    escalated: bool = False,
) -> subprocess.CompletedProcess[str]:
    command = [
        sys.executable,
        "-m",
        "config.tool_registry",
        "dispatch",
        "--tool",
        tool,
        "--args",
        args,
        "--manifest",
        str(manifest_path),
    ]
    if escalated:
        command.append("--escalated")
    return subprocess.run(
        command,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def run_main(
    manifest_path: Path,
    *,
    tool: str,
    args: str,
    escalated: bool = False,
) -> int:
    argv = [
        "dispatch",
        "--tool",
        tool,
        "--args",
        args,
        "--manifest",
        str(manifest_path),
    ]
    if escalated:
        argv.append("--escalated")
    return main(argv)


def contract() -> ToolRegistryContract:
    return ToolRegistryContract.load(CONTRACT_PATH)


def example_object(schema: ArgumentSchema) -> dict[str, object]:
    payload: dict[str, object] = {}
    for name in schema.required:
        payload[name] = _sample(schema.fields[name])
    return payload


def dumps(payload: object) -> str:
    return json.dumps(payload)


def error_body(stdout: str) -> dict[str, object]:
    parsed = json.loads(stdout)
    if not isinstance(parsed, dict):
        raise AssertionError("stdout must be one JSON object")
    return parsed


def _sample(schema: ArgumentSchema) -> object:
    if schema.type_name == "string":
        return "value"
    if schema.type_name == "number":
        return 1
    if schema.type_name == "boolean":
        return True
    if schema.type_name == "array":
        return []
    return example_object(schema)
