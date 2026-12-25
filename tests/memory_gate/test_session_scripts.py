"""Scripts stop e sessionEnd com stdin falso. sessionEnd não chama extract."""

from __future__ import annotations

import importlib.util
import json
from io import StringIO
from pathlib import Path

import pytest

from config.context_builder.active_phase import write_active_phase
from config.memory_gate import extract as extract_mod

REPO_ROOT = Path(__file__).resolve().parents[2]
STOP = REPO_ROOT / ".cursor" / "hooks" / "memory_gate_stop.py"
END = REPO_ROOT / ".cursor" / "hooks" / "memory_gate_session_end.py"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _run(
    monkeypatch: pytest.MonkeyPatch,
    module,
    root: Path,
    payload: dict[str, object],
) -> tuple[int, str]:
    monkeypatch.setenv("HARNESS_HOOK_ROOT", str(root))
    monkeypatch.setattr("sys.stdin", StringIO(json.dumps(payload)))
    stdout = StringIO()
    monkeypatch.setattr("sys.stdout", stdout)
    code = module.main()
    return code, stdout.getvalue()


def test_stop_asks_once_and_hides_prompt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_active_phase(root=tmp_path, phase=1, slug="demo")
    module = _load("memory_gate_stop", STOP)
    code, out = _run(
        monkeypatch,
        module,
        tmp_path,
        {"conversation_id": "conv-9", "prompt": "lição secreta"},
    )
    assert code == 0
    body = json.loads(out)
    assert "--funcionou" in body["followup_message"]
    assert "demo" in body["followup_message"]
    assert "lição secreta" not in out
    code_again, out_again = _run(
        monkeypatch,
        module,
        tmp_path,
        {"conversation_id": "conv-9"},
    )
    assert code_again == 0
    assert json.loads(out_again) == {}


def test_session_end_does_not_call_extract(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    called = {"n": 0}

    def boom(*_args: object, **_kwargs: object) -> None:
        called["n"] += 1
        raise AssertionError("extract chamado")

    monkeypatch.setattr(extract_mod, "extract_lesson", boom)
    write_active_phase(root=tmp_path, phase=1, slug="demo")
    module = _load("memory_gate_session_end", END)
    code, out = _run(
        monkeypatch,
        module,
        tmp_path,
        {
            "session_id": "sess-1",
            "reason": "completed",
            "error_message": "nao-logar-isto",
        },
    )
    assert code == 0
    assert called["n"] == 0
    assert "nao-logar-isto" not in out
    pending = tmp_path / ".harness" / "memory" / "hook-state" / "pending.jsonl"
    line = json.loads(pending.read_text(encoding="utf-8").strip())
    assert line["slug"] == "demo"
    assert line["conversation_id"] == "sess-1"
    assert line["reason"] == "completed"
    assert "funcionou" not in line
    assert "nao-logar-isto" not in json.dumps(line)
