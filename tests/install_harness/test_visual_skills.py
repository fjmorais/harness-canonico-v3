"""Dev workflow copia visual-explainer e make-slide-bootcamp-style."""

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
    REPO_ROOT / ".claude" / "skills" / "install-harness" / "scripts" / "stack_map.json",
    REPO_ROOT / ".cursor" / "skills" / "install-harness" / "scripts" / "stack_map.json",
)
VISUAL_PATHS = (
    ".claude/skills/visual-explainer",
    ".claude/commands/visual-explainer",
    ".claude/skills/make-slide-bootcamp-style",
)


def test_dev_workflow_declara_as_duas_skills_visuais() -> None:
    texts = [path.read_text(encoding="utf-8") for path in STACK_MAPS]
    assert texts[0] == texts[1]
    for text in texts:
        stack = json.loads(text)
        category = next(item for item in stack["categories"] if item["name"] == "dev_workflow")
        assert category["condition"]["type"] == "always"
        paths = {item["path"]: item for item in category["artifacts"]}
        for rel in VISUAL_PATHS:
            assert paths[rel]["kind"] == "copy"


def test_install_copia_e_espelha_as_skills_visuais(tmp_path: Path) -> None:
    target = tmp_path / "filho-visual"
    target.mkdir()
    (target / "pyproject.toml").write_text("[project]\nname='visual'\n", encoding="utf-8")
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
    for runtime in (".claude", ".cursor"):
        assert (target / runtime / "skills" / "make-slide-bootcamp-style" / "SKILL.md").is_file()
        assert (target / runtime / "skills" / "visual-explainer" / "SKILL.md").is_file()
        assert (target / runtime / "commands" / "visual-explainer" / "generate-slides.md").is_file()
