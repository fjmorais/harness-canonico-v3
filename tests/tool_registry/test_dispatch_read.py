"""Task 140 — a mounted read tool with valid args exits 0, twice."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
STATE_DIR = REPO_ROOT / ".harness" / "tool-registry"


def _manifest(tmp_path: Path, names: list[str]) -> Path:
    lines = ["tools:"]
    lines.extend(f"  - {name}" for name in names)
    path = tmp_path / "manifest.yaml"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _run(
    manifest: Path, *, tool: str, args: str, escalated: bool = False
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
        str(manifest),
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


def test_read_valid_exits_0(tmp_path: Path) -> None:
    manifest = _manifest(tmp_path, ["Read"])
    proc = _run(manifest, tool="Read", args='{"path":"notes.txt"}')
    assert proc.returncode == 0
    assert json.loads(proc.stdout) == {"ok": True}
    assert "notes.txt" not in proc.stdout


def test_repeat_is_idempotent(tmp_path: Path) -> None:
    manifest = _manifest(tmp_path, ["Read"])
    args = '{"path":"notes.txt"}'
    first = _run(manifest, tool="Read", args=args)
    second = _run(manifest, tool="Read", args=args)
    assert first.returncode == second.returncode == 0
    assert first.stdout == second.stdout
    assert json.loads(first.stdout) == {"ok": True}
    assert not STATE_DIR.exists()
