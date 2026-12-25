"""Migração de layout legado no install-harness (ATUALIZACAO)."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / ".claude/skills/install-harness/scripts/install_harness.py"
LAYOUT_SCRIPT = REPO_ROOT / ".claude/skills/install-harness/scripts/layout_migration.py"
MANIFEST_REL = ".claude/harness-manifest.json"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _install():
    return _load("install_harness_layout_test", SCRIPT)


def _layout():
    return _load("layout_migration_test", LAYOUT_SCRIPT)


def _minimal_manifest() -> dict:
    return {
        "canonical_path": str(REPO_ROOT),
        "installed_at": "2020-01-01",
        "mode": "ATUALIZACAO",
        "artefacts": {},
    }


def test_plan_moves_harness_guide_from_root(tmp_path: Path) -> None:
    layout = _layout()
    target = tmp_path / "filho"
    target.mkdir()
    (target / ".claude").mkdir()
    (target / MANIFEST_REL).write_text(
        json.dumps(_minimal_manifest(), indent=2) + "\n",
        encoding="utf-8",
    )
    (target / "HARNESS-GUIDE.md").write_text("# guia legado\n", encoding="utf-8")

    plan = layout.plan_migrations(target, REPO_ROOT, _minimal_manifest(), mode="ATUALIZACAO")
    moves = [p for p in plan if p["from"] == "HARNESS-GUIDE.md"]
    assert len(moves) == 1
    assert moves[0]["action"] == "MOVE"


def test_apply_moves_guide_to_get_started(tmp_path: Path) -> None:
    layout = _layout()
    install = _install()
    target = tmp_path / "filho"
    target.mkdir()
    (target / ".claude").mkdir()
    manifest = _minimal_manifest()
    (target / MANIFEST_REL).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (target / "HARNESS-GUIDE.md").write_text("# guia legado\n", encoding="utf-8")

    plan = layout.plan_migrations(target, REPO_ROOT, manifest, mode="ATUALIZACAO")
    counts = layout.apply_layout_plan(plan, target)
    assert counts["layout_moved"] == 1
    assert not (target / "HARNESS-GUIDE.md").exists()
    assert (target / "docs" / "get-started" / "HARNESS-GUIDE.md").read_text(encoding="utf-8") == "# guia legado\n"


def test_remove_dup_when_dest_is_canonical(tmp_path: Path) -> None:
    layout = _layout()
    target = tmp_path / "filho"
    target.mkdir()
    (target / ".claude").mkdir()
    manifest = _minimal_manifest()
    (target / MANIFEST_REL).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    canon_guide = REPO_ROOT / "docs" / "get-started" / "HARNESS-GUIDE.md"
    assert canon_guide.is_file()
    text = canon_guide.read_text(encoding="utf-8")
    dest = target / "docs" / "get-started" / "HARNESS-GUIDE.md"
    dest.parent.mkdir(parents=True)
    dest.write_text(text, encoding="utf-8")
    (target / "HARNESS-GUIDE.md").write_text(text, encoding="utf-8")

    plan = layout.plan_migrations(target, REPO_ROOT, manifest, mode="ATUALIZACAO")
    dup = [p for p in plan if p["from"] == "HARNESS-GUIDE.md"][0]
    assert dup["action"] == "REMOVE_DUP"
    layout.apply_layout_plan(plan, target)
    assert not (target / "HARNESS-GUIDE.md").exists()
    assert dest.is_file()


def test_skip_layout_on_novo_mode(tmp_path: Path) -> None:
    layout = _layout()
    target = tmp_path / "filho"
    target.mkdir()
    (target / "HARNESS-GUIDE.md").write_text("x", encoding="utf-8")
    plan = layout.plan_migrations(target, REPO_ROOT, None, mode="NOVO")
    assert plan == []


def test_json_includes_layout_migrations(tmp_path: Path) -> None:
    target = tmp_path / "filho"
    target.mkdir()
    (target / ".claude").mkdir()
    (target / MANIFEST_REL).write_text(
        json.dumps(_minimal_manifest(), indent=2) + "\n",
        encoding="utf-8",
    )
    (target / "HARNESS-GUIDE.md").write_text("# legado\n", encoding="utf-8")

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            str(target),
            "--canonical",
            str(REPO_ROOT),
            "--json",
            "--category-preset",
            "core_only",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    payload = json.loads(proc.stdout)
    assert payload["mode"] == "ATUALIZACAO"
    layout_items = payload.get("layout_migrations") or []
    assert any(i["from"] == "HARNESS-GUIDE.md" for i in layout_items)


def test_skip_layout_migrate_flag(tmp_path: Path) -> None:
    target = tmp_path / "filho"
    target.mkdir()
    (target / ".claude").mkdir()
    (target / MANIFEST_REL).write_text(
        json.dumps(_minimal_manifest(), indent=2) + "\n",
        encoding="utf-8",
    )
    (target / "HARNESS-GUIDE.md").write_text("# legado\n", encoding="utf-8")

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            str(target),
            "--canonical",
            str(REPO_ROOT),
            "--json",
            "--skip-layout-migrate",
            "--category-preset",
            "core_only",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    payload = json.loads(proc.stdout)
    assert payload.get("layout_migrations") == []


def test_yes_applies_layout_move(tmp_path: Path) -> None:
    target = tmp_path / "filho"
    target.mkdir()
    (target / ".claude").mkdir()
    (target / MANIFEST_REL).write_text(
        json.dumps(_minimal_manifest(), indent=2) + "\n",
        encoding="utf-8",
    )
    (target / "HARNESS-GUIDE.md").write_text("# legado\n", encoding="utf-8")

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            str(target),
            "--canonical",
            str(REPO_ROOT),
            "--yes",
            "--category-preset",
            "core_only",
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert not (target / "HARNESS-GUIDE.md").exists()
    assert (target / "docs" / "get-started" / "HARNESS-GUIDE.md").is_file()
    manifest = json.loads((target / MANIFEST_REL).read_text(encoding="utf-8"))
    assert manifest.get("layout_version") == 1
