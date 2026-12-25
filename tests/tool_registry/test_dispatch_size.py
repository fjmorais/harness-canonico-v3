"""Task 144 — UTF-8 byte cap of --args lives in this kernel."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.tool_registry.support import REPO_ROOT, error_body, manifest, run_main

CAP = 2_097_152
PREFIX = "DISTINCT_BODY_PREFIX_zz"


def test_size_at_cap_is_not_a_size_refusal(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    raw = _sized(CAP)
    assert len(raw.encode("utf-8")) == CAP
    code = run_main(manifest(tmp_path, ["Read"]), tool="Read", args=raw)
    out = capsys.readouterr().out
    assert code == 0
    assert error_body(out) == {"ok": True}
    source = "\n".join(
        path.read_text(encoding="utf-8")
        for path in (REPO_ROOT / "config" / "tool_registry").glob("*.py")
    )
    assert "config.evidence_gate" not in source
    assert "config.fluxo_events" not in source
    assert "2_097_152" in source


def test_size_over_cap_is_schema_violation(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    raw = _sized(CAP + 1)
    assert len(raw.encode("utf-8")) == CAP + 1
    code = run_main(manifest(tmp_path, ["Read"]), tool="Read", args=raw)
    out = capsys.readouterr().out
    assert code == 2
    error = error_body(out)["error"]
    assert isinstance(error, dict)
    assert error["type"] == "schema_violation"
    assert "2097152" in str(error["message"])


def test_over_cap_omits_body(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    raw = _sized(CAP + 1, prefix=PREFIX)
    assert PREFIX in raw
    code = run_main(manifest(tmp_path, ["Read"]), tool="Read", args=raw)
    out = capsys.readouterr().out
    assert code == 2
    assert PREFIX not in out


def _sized(nbytes: int, prefix: str = "") -> str:
    head = '{"path":"' + prefix
    tail = '"}'
    pad = nbytes - len(head.encode("utf-8")) - len(tail.encode("utf-8"))
    if pad < 0:
        raise AssertionError("prefix does not fit in the sized payload")
    return head + ("a" * pad) + tail
