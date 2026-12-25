"""Task 115 — foundation copia contrato, pacote e skill, sem seed."""

from __future__ import annotations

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
STACK_MAPS = (
    ".claude/skills/install-harness/scripts/stack_map.json",
    ".cursor/skills/install-harness/scripts/stack_map.json",
)


def _foundation(rel: str) -> dict[str, dict]:
    stack = json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
    foundation = next(item for item in stack["categories"] if item["name"] == "foundation")
    return {item["path"]: item for item in foundation["artifacts"]}


def test_foundation_includes_contract_package_and_skill() -> None:
    assert (REPO_ROOT / "config" / "context_builder" / "cli.py").is_file()
    for rel in STACK_MAPS:
        paths = _foundation(rel)
        assert "context-builder.yaml" not in paths
        assert paths["config"]["kind"] == "copy"
        assert paths[".claude/skills/context-handoff"]["kind"] == "copy"


def test_foundation_has_no_context_seed() -> None:
    for rel in STACK_MAPS:
        paths = _foundation(rel)
        assert ".harness/context-builder" not in paths
        assert ".harness/context" not in paths
        for path, item in paths.items():
            if "context-builder" in path or path.endswith("context-handoff"):
                assert item.get("seed") is not True


def test_install_copies_context_builder(tmp_path: Path) -> None:
    target = tmp_path / "filho-context"
    target.mkdir()
    (target / "pyproject.toml").write_text(
        "[project]\nname='context-child'\n",
        encoding="utf-8",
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
    assert (target / "config" / "contracts" / "context-builder.yaml").is_file()
    assert not (target / "context-builder.yaml").exists()
    assert (target / "config" / "context_builder" / "cli.py").is_file()
    skill = target / ".claude" / "skills" / "context-handoff" / "SKILL.md"
    assert skill.is_file()
    assert not (target / ".harness" / "context-builder").exists()
    assert not (target / ".harness" / "context").exists()

    handoff = target / ".claude" / "projetos" / "demo" / "HANDOFF.md"
    handoff.parent.mkdir(parents=True, exist_ok=True)
    handoff.write_text("CUSTOM-HANDOFF\n", encoding="utf-8")
    second = subprocess.run(
        common, cwd=REPO_ROOT, capture_output=True, text=True, check=False
    )
    assert second.returncode == 0, second.stderr or second.stdout
    assert handoff.read_text(encoding="utf-8") == "CUSTOM-HANDOFF\n"
