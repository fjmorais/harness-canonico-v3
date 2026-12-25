"""Integrações extras nascem desligadas e só a pedida entra no arquivo."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from tests.tool_registry.support import manifest

REPO_ROOT = Path(__file__).resolve().parents[2]
CATALOG = REPO_ROOT / "config" / "tool_registry" / "mcp_catalog.json"
PLACEHOLDER = "[POSTGRES_CONNECTION_STRING]"


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "config.tool_registry", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def _servers(path: Path) -> dict[str, object]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    servers = payload["mcpServers"]
    assert isinstance(servers, dict)
    return servers


def test_default_file_starts_off() -> None:
    servers = _servers(REPO_ROOT / ".mcp.json")
    assert servers == {}
    assert PLACEHOLDER not in (REPO_ROOT / ".mcp.json").read_text(encoding="utf-8")


def test_apply_keeps_only_the_requested_extra(tmp_path: Path) -> None:
    dest = tmp_path / ".mcp.json"
    context = _run(["extras-apply", "--tools", "Read,context7", "--dest", str(dest)])
    assert context.returncode == 0
    assert context.stdout.strip() == "ok: extras context7"
    assert PLACEHOLDER not in context.stdout
    assert set(_servers(dest)) == {"context7"}

    postgres = _run(["extras-apply", "--tools", "postgres", "--dest", str(dest)])
    assert postgres.returncode == 0
    assert postgres.stdout.strip() == "ok: extras postgres"
    assert PLACEHOLDER not in postgres.stdout
    assert set(_servers(dest)) == {"postgres"}


def test_apply_can_enable_both_when_both_are_named(tmp_path: Path) -> None:
    dest = tmp_path / ".mcp.json"
    result = _run(["extras-apply", "--tools", "postgres,context7", "--dest", str(dest)])
    assert result.returncode == 0
    assert list(_servers(dest)) == ["context7", "postgres"]


def test_clear_turns_both_off(tmp_path: Path) -> None:
    dest = tmp_path / ".mcp.json"
    _run(["extras-apply", "--tools", "context7,postgres", "--dest", str(dest)])
    cleared = _run(["extras-clear", "--dest", str(dest)])
    assert cleared.returncode == 0
    assert cleared.stdout.strip() == "ok: extras off"
    assert _servers(dest) == {}


def test_dispatch_still_does_not_execute(tmp_path: Path) -> None:
    mounted = manifest(tmp_path, ["context7"])
    result = _run(
        [
            "dispatch",
            "--tool",
            "context7",
            "--args",
            json.dumps({"query": "docs"}),
            "--manifest",
            str(mounted),
        ]
    )
    assert result.returncode == 0
    assert json.loads(result.stdout) == {"ok": True}
    package = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (REPO_ROOT / "config" / "tool_registry").glob("*.py")
    )
    assert "subprocess" not in package
    assert "Popen" not in package


def test_phase_end_clears_the_file_the_editor_reads(tmp_path: Path) -> None:
    rendered = subprocess.run(
        [
            sys.executable,
            "-m",
            "config.context_builder",
            "render",
            "--root",
            str(tmp_path),
            "--slug",
            "alfa",
            "--phase",
            "0",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert rendered.returncode == 0
    assert _servers(tmp_path / ".mcp.json") == {}
    dest = tmp_path / ".mcp.json"
    _run(["extras-apply", "--tools", "context7", "--dest", str(dest)])
    assert set(_servers(dest)) == {"context7"}
    cleared = subprocess.run(
        [
            sys.executable,
            "-m",
            "config.context_builder",
            "clear-phase",
            "--root",
            str(tmp_path),
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert cleared.returncode == 0
    assert _servers(dest) == {}
    assert PLACEHOLDER not in cleared.stdout


def test_render_enables_only_the_extra_named_by_the_phase(tmp_path: Path) -> None:
    contract = tmp_path / "context-builder.yaml"
    phases = []
    for phase_id in range(5):
        tools = ["Read", "context7"] if phase_id == 0 else ["Read"]
        tool_lines = "\n".join(f"      - {name}" for name in tools)
        phases.append(
            f"  {phase_id}:\n"
            "    kb: []\n"
            "    skills: []\n"
            "    tools:\n"
            f"{tool_lines}\n"
            "    sources: []\n"
        )
    contract.write_text("version: 1\nphases:\n" + "".join(phases), encoding="utf-8")
    rendered = subprocess.run(
        [
            sys.executable,
            "-m",
            "config.context_builder",
            "render",
            "--root",
            str(tmp_path),
            "--slug",
            "alfa",
            "--phase",
            "0",
            "--contract",
            str(contract),
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert rendered.returncode == 0, rendered.stderr
    assert set(_servers(tmp_path / ".mcp.json")) == {"context7"}
    assert PLACEHOLDER not in rendered.stdout


def test_catalog_keeps_both_definitions() -> None:
    payload = json.loads(CATALOG.read_text(encoding="utf-8"))
    assert set(payload) == {"context7", "postgres"}
