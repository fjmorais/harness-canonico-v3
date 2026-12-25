"""Seleção de categorias do install-harness (enabled_categories)."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / ".claude/skills/install-harness/scripts/install_harness.py"
CAT_SCRIPT = REPO_ROOT / ".claude/skills/install-harness/scripts/category_selection.py"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _install():
    return _load("install_harness_test", SCRIPT)


def _cat():
    return _load("category_selection_test", CAT_SCRIPT)


def test_preset_detected_includes_pipeline_dados_by_default(tmp_path: Path) -> None:
    install = _install()
    cat = _cat()
    target = tmp_path / "vazio"
    target.mkdir()
    stack_map = install.load_stack_map(REPO_ROOT)
    signals = install.detect_stack_signals(target, install.collect_keywords(stack_map))
    enabled = cat.resolve_enabled_categories(
        stack_map,
        signals,
        condition_matches=install.condition_matches,
        preset="detected",
    )
    assert "pipeline_dados" in enabled
    assert "foundation" in enabled


def test_core_only_excludes_pipeline_dados(tmp_path: Path) -> None:
    install = _install()
    cat = _cat()
    target = tmp_path / "vazio"
    target.mkdir()
    stack_map = install.load_stack_map(REPO_ROOT)
    signals = install.detect_stack_signals(target, install.collect_keywords(stack_map))
    enabled = cat.resolve_enabled_categories(
        stack_map,
        signals,
        condition_matches=install.condition_matches,
        preset="core_only",
    )
    assert "foundation" in enabled
    assert "pipeline_dados" not in enabled


def test_whitelist_only_named_optionals(tmp_path: Path) -> None:
    install = _install()
    cat = _cat()
    target = tmp_path / "vazio"
    target.mkdir()
    stack_map = install.load_stack_map(REPO_ROOT)
    signals = install.detect_stack_signals(target, install.collect_keywords(stack_map))
    enabled = cat.resolve_enabled_categories(
        stack_map,
        signals,
        condition_matches=install.condition_matches,
        whitelist=frozenset({"langgraph", "rag_vetorial"}),
    )
    assert "langgraph" in enabled
    assert "rag_vetorial" in enabled
    assert "pipeline_dados" not in enabled
    assert "supabase" not in enabled


def test_exclude_pipeline_on_detected_preset(tmp_path: Path) -> None:
    install = _install()
    cat = _cat()
    target = tmp_path / "vazio"
    target.mkdir()
    stack_map = install.load_stack_map(REPO_ROOT)
    signals = install.detect_stack_signals(target, install.collect_keywords(stack_map))
    enabled = cat.resolve_enabled_categories(
        stack_map,
        signals,
        condition_matches=install.condition_matches,
        preset="detected",
        exclude=frozenset({"pipeline_dados"}),
    )
    assert "pipeline_dados" not in enabled


def test_build_plan_all_matches_force_all(tmp_path: Path) -> None:
    install = _install()
    target = tmp_path / "vazio"
    target.mkdir()
    stack_map = install.load_stack_map(REPO_ROOT)
    signals = install.detect_stack_signals(target, install.collect_keywords(stack_map))
    plan_all = install.build_plan(
        target,
        REPO_ROOT,
        stack_map,
        None,
        signals,
        force_all=True,
    )
    cat = _cat()
    enabled = cat.resolve_enabled_categories(
        stack_map,
        signals,
        condition_matches=install.condition_matches,
        preset="all",
    )
    plan_preset = install.build_plan(
        target,
        REPO_ROOT,
        stack_map,
        None,
        signals,
        enabled_categories=enabled,
    )
    paths_all = {i["path"] for i in plan_all if i["action"] != "SKIP_STACK"}
    paths_preset = {i["path"] for i in plan_preset if i["action"] != "SKIP_STACK"}
    assert paths_all == paths_preset


def test_json_includes_category_selection(tmp_path: Path) -> None:
    target = tmp_path / "dest"
    target.mkdir()
    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            str(target),
            "--canonical",
            str(REPO_ROOT),
            "--json",
            "--dry-run",
            "--categories",
            "langgraph",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert "category_selection" in payload
    sel = payload["category_selection"]
    assert "langgraph" in sel["enabled"]
    assert "pipeline_dados" not in sel["enabled"]
    assert any(row["name"] == "langgraph" and row["selected"] for row in sel["category_catalog"])
