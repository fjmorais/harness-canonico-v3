"""Scripts de hook com stdin falso. Sem rede e sem Cursor aberto."""

from __future__ import annotations

import importlib.util
import json
from io import StringIO
from pathlib import Path

import pytest

from config.context_builder.active_phase import write_active_phase
from config.contract_path import resolve_contract

REPO_ROOT = Path(__file__).resolve().parents[2]
HOOK = REPO_ROOT / ".cursor" / "hooks" / "context_tools_pretooluse.py"


def _load():
    spec = importlib.util.spec_from_file_location("context_tools_pretooluse", HOOK)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _run(monkeypatch: pytest.MonkeyPatch, root: Path, payload: dict[str, object]) -> tuple[int, str]:
    module = _load()
    monkeypatch.setenv("HARNESS_HOOK_ROOT", str(root))
    monkeypatch.setattr("sys.stdin", StringIO(json.dumps(payload)))
    stdout = StringIO()
    monkeypatch.setattr("sys.stdout", stdout)
    code = module.main()
    return code, stdout.getvalue()


def test_grep_allow_when_phase_absent(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    contract = tmp_path / "config" / "contracts" / "context-builder.yaml"
    contract.parent.mkdir(parents=True)
    contract.write_text(
        (resolve_contract("context-builder.yaml")).read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    code, out = _run(
        monkeypatch,
        tmp_path,
        {"tool_name": "Grep", "tool_input": {"pattern": "segredo-nao-logar"}},
    )
    assert code == 0
    body = json.loads(out)
    assert body == {"permission": "allow"}
    assert "segredo-nao-logar" not in out


def test_phase_one_denies_grep_and_allows_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    contract = tmp_path / "config" / "contracts" / "context-builder.yaml"
    contract.parent.mkdir(parents=True)
    contract.write_text(
        (resolve_contract("context-builder.yaml")).read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    write_active_phase(root=tmp_path, phase=1, slug="demo")
    deny_code, deny_out = _run(
        monkeypatch,
        tmp_path,
        {"tool_name": "Grep", "tool_input": {"pattern": "segredo-nao-logar"}},
    )
    assert deny_code == 0
    denied = json.loads(deny_out)
    assert denied["permission"] == "deny"
    assert "Grep" in denied["user_message"]
    assert "segredo-nao-logar" not in deny_out
    allow_code, allow_out = _run(
        monkeypatch,
        tmp_path,
        {"tool_name": "Read", "tool_input": {"path": "segredo-nao-logar"}},
    )
    assert allow_code == 0
    assert json.loads(allow_out) == {"permission": "allow"}
    assert "segredo-nao-logar" not in allow_out
