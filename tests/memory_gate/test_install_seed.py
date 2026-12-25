"""Task 104 — seed KEEP do store na foundation do install."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
INSTALL_SCRIPT = (
    REPO_ROOT
    / ".claude"
    / "skills"
    / "install-harness"
    / "scripts"
    / "install_harness.py"
)
SEED_TEMPLATE = REPO_ROOT / "config" / "memory_gate" / "templates" / "memory"


def _load_install_module():
    spec = importlib.util.spec_from_file_location("install_harness", INSTALL_SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_stack_map_foundation_includes_memory_seed() -> None:
    for rel in (
        ".claude/skills/install-harness/scripts/stack_map.json",
        ".cursor/skills/install-harness/scripts/stack_map.json",
    ):
        stack = json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
        foundation = next(c for c in stack["categories"] if c["name"] == "foundation")
        paths = {item["path"]: item for item in foundation["artifacts"]}
        assert "memory-gate.yaml" not in paths
        seed = paths[".harness/memory"]
        assert seed.get("seed") is True
        assert seed.get("from") == "config/memory_gate/templates/memory"


def test_first_install_copies_seed(tmp_path: Path) -> None:
    assert (SEED_TEMPLATE / "sessions.jsonl").is_file()
    assert (SEED_TEMPLATE / "MEMORY.md").is_file()
    target = tmp_path / "filho-memory"
    target.mkdir()
    (target / "pyproject.toml").write_text(
        "[project]\nname='memory-child'\n", encoding="utf-8"
    )
    proc = subprocess.run(
        [
            sys.executable,
            str(INSTALL_SCRIPT),
            str(target),
            "--canonical",
            str(REPO_ROOT),
            "--yes",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr or proc.stdout
    sessions = target / ".harness" / "memory" / "sessions.jsonl"
    semantic = target / ".harness" / "memory" / "MEMORY.md"
    assert sessions.is_file()
    assert semantic.is_file()
    assert sessions.read_text(encoding="utf-8").strip() == ""
    assert "Funcionou" in semantic.read_text(encoding="utf-8")
    assert (target / "config" / "contracts" / "memory-gate.yaml").is_file()
    assert not (target / "memory-gate.yaml").exists()


def test_reinstall_keeps_existing_store(tmp_path: Path) -> None:
    target = tmp_path / "filho-memory-keep"
    target.mkdir()
    (target / "pyproject.toml").write_text(
        "[project]\nname='memory-keep'\n", encoding="utf-8"
    )
    common = [
        sys.executable,
        str(INSTALL_SCRIPT),
        str(target),
        "--canonical",
        str(REPO_ROOT),
        "--yes",
    ]
    first = subprocess.run(
        common, cwd=REPO_ROOT, capture_output=True, text=True, check=False
    )
    assert first.returncode == 0, first.stderr or first.stdout
    semantic = target / ".harness" / "memory" / "MEMORY.md"
    semantic.write_text(
        semantic.read_text(encoding="utf-8") + "\n# CUSTOM\n", encoding="utf-8"
    )

    install = _load_install_module()
    stack_map = install.load_stack_map(REPO_ROOT)
    signals = install.detect_stack_signals(target, install.collect_keywords(stack_map))
    manifest = json.loads(
        (target / ".claude" / "harness-manifest.json").read_text(encoding="utf-8")
    )
    plan = install.build_plan(target, REPO_ROOT, stack_map, manifest, signals)
    seed_items = [item for item in plan if item["path"] == ".harness/memory"]
    assert len(seed_items) == 1
    assert seed_items[0]["action"] == "KEEP"
    assert seed_items[0].get("seed") is True

    second = subprocess.run(
        common, cwd=REPO_ROOT, capture_output=True, text=True, check=False
    )
    assert second.returncode == 0, second.stderr or second.stdout
    assert "# CUSTOM" in semantic.read_text(encoding="utf-8")
