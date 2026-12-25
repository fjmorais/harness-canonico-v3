"""Testes locais. Nenhum serviço recebe chamadas ou chaves."""

import json
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from datetime import UTC, datetime

import pytest

from config.factory import admin, capacity, process
from config.factory import qualification as q
from config.factory.identity import encode
from config.factory.live_probe import reserve


def test_process_boundaries():
    cmd = [sys.executable, "-c"]
    with pytest.raises(ValueError, match="saída"):
        process.bounded(
            [*cmd, "import sys;sys.stderr.write('a'*1000000)"], maximum=50, timeout=3
        )
    with pytest.raises(subprocess.TimeoutExpired):
        process.bounded([*cmd, "import time;time.sleep(5)"], maximum=50, timeout=0.1)
    flags = iter([False, True])
    with pytest.raises(ValueError, match="interrompida"):
        process.bounded(
            [*cmd, "import time;time.sleep(5)"],
            maximum=50,
            timeout=3,
            cancel=lambda: next(flags),
        )


def test_container_cleanup(monkeypatch):
    commands = []

    def timeout(argv, **kwargs):
        commands.append(argv)
        raise subprocess.TimeoutExpired("docker", 1)

    def mock(argv, **kwargs):
        commands.append(argv)
        return subprocess.CompletedProcess(argv, 0, b"", b"")

    monkeypatch.setattr(process, "bounded", timeout)
    monkeypatch.setattr(subprocess, "run", mock)
    with pytest.raises(subprocess.TimeoutExpired):
        process.container(["docker", "run", "img"], timeout=1, maximum=50)
    name = commands[0][3]
    assert name.startswith("harness-v3-")
    assert commands[1] == ["docker", "rm", "-f", name]
    assert commands[2][-1] == f"name=^/{name}$"


@pytest.mark.parametrize("key", ["global", "project", "initiative", "provider"])
def test_capacity(tmp_path, monkeypatch, key):
    monkeypatch.setenv("HARNESS_FACTORY_POOL", str(tmp_path / "pool"))
    roots = [tmp_path / "one", tmp_path / "two"]
    for root in roots:
        (root / ".harness").mkdir(parents=True)
        (root / ".harness/factory-limits.json").write_text(
            json.dumps({**capacity.DEFAULT, key: 1})
        )
    target = roots[0] if key in ("project", "initiative") else roots[1]
    end = int(time.time()) + 60
    with (
        capacity.slot(roots[0], "demo", "local", "first", end),
        pytest.raises(ValueError, match=key),
        capacity.slot(target, "demo", "local", "second", end),
    ):
        pytest.fail()
    with capacity.slot(target, "demo", "local", "third", end):
        pass


def test_circuit_stop_budget(tmp_path, monkeypatch):
    monkeypatch.delenv("HARNESS_FACTORY_POOL", raising=False)
    for _ in range(capacity.DEFAULT["failures"]):
        with (
            pytest.raises(RuntimeError),
            capacity.slot(tmp_path, "demo", "local", "t", int(time.time()) + 60),
        ):
            raise RuntimeError()
    with (
        pytest.raises(ValueError, match="espera"),
        capacity.slot(tmp_path, "demo", "local", "t", int(time.time()) + 60),
    ):
        pytest.fail()
    (tmp_path / ".harness/factory/STOP-demo").touch()
    with pytest.raises(ValueError, match="suspensa"):
        capacity.preflight(tmp_path, "demo")
    ledger = tmp_path / ".harness/budget/session.json"
    ledger.parent.mkdir()
    ledger.write_text(
        json.dumps({"started_at": datetime.now(UTC).isoformat(), "turns": 999})
    )
    with pytest.raises(ValueError, match="esgotado"):
        capacity.preflight(tmp_path, "other")
    ledger.write_text("{")
    with pytest.raises(ValueError):
        capacity.preflight(tmp_path, "other")


def test_reservations(tmp_path):
    folder = q.evidence(tmp_path)
    with closing(sqlite3.connect(folder.parent / "qualification.sqlite3")) as conn:
        with pytest.raises(ValueError):
            reserve(conn, "unknown", 1)
        for k in q.CLIENTS:
            reserve(conn, k, 1)
            with pytest.raises(ValueError):
                reserve(conn, k, 1)
            reserve(conn, k, 2)
        with pytest.raises(ValueError, match="global"):
            reserve(conn, "claude", 1)
        assert all(row["status"] == "BLOCKED" for row in q.probes(tmp_path).values())
        with conn:
            conn.execute("UPDATE probes SET status='PASS',cost=.20")
            conn.execute("UPDATE probes SET cost=.21 WHERE provider='claude'")
        assert q.probes(tmp_path)["claude"]["status"] == "BLOCKED"


def test_report_blocked_and_export(tmp_path, monkeypatch):
    root = tmp_path / "demo"
    root.mkdir()
    monkeypatch.chdir(root)
    report = q.run(root)
    assert q.gate(root, report)["status"] == "BLOCKED"
    dest = tmp_path / "export.json"
    monkeypatch.setattr(
        sys, "argv", ["qualification", "export", "--destination", str(dest)]
    )
    assert q.main() == 0 and json.loads(dest.read_text()) == report
    assert q.main() == 2
    report["clients"]["claude"]["status"] = "PASS"
    with pytest.raises(ValueError, match="divergentes"):
        q.gate(root, report)
    report["ts"] -= q.VALIDITY + 1
    with pytest.raises(ValueError, match="vencido"):
        q.gate(root, report)


def test_independent_gate_synthetic(tmp_path, monkeypatch):
    folder = q.evidence(tmp_path)
    key = tmp_path / "signer"
    subprocess.run(
        ["/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-f", str(key), "-N", ""],
        check=True,
    )
    public = " ".join(key.with_suffix(".pub").read_text().split()[:2])
    admin.save(
        tmp_path, "factory-trust.json", {"judge": {"role": "auditor", "key": public}}
    )
    report = q.run(tmp_path)
    # A assinatura é real e efêmera. Os indicadores dos provedores são simulados.
    clients = {
        k: {"calls": 2, "reported_usd": 0.20, "status": "PASS"} for k in q.CLIENTS
    }
    monkeypatch.setattr(q, "probes", lambda root: clients)
    report["clients"] = clients
    for name in q.CHECKS:
        if name not in q.EXTERNAL:
            report["checks"][name] = {"status": "PASS"}
    proofs = {}
    for name in q.EXTERNAL:
        proof = {
            "check": name,
            "report": q.digest(report),
            "reference": "synthetic",
            "status": "PASS",
        }
        (folder / (name + ".json")).write_bytes(encode(proof))
        proofs[name] = q.digest(proof)
    assert q.gate(tmp_path, report)["status"] == "BLOCKED"
    msg = q.review_message(tmp_path, report, "judge", "APPROVED", proofs)
    sig = subprocess.run(
        ["/usr/bin/ssh-keygen", "-Y", "sign", "-n", "harness-v3", "-f", str(key)],
        input=encode(msg),
        capture_output=True,
        check=True,
    ).stdout.decode()
    (folder / "review.json").write_bytes(
        encode(
            {
                "actor": "judge",
                "decision": "APPROVED",
                "proofs": proofs,
                "signature": sig,
            }
        )
    )
    result = q.gate(tmp_path, report)
    assert (
        result["status"] == "AWAITING_HUMAN_RELEASE"
        and not result["production_authorized"]
    )
    report["ts"] -= 1
    with pytest.raises(ValueError):
        q.gate(tmp_path, report)
    report["ts"] += 1
    (folder / "external_audit.json").write_text("{}")
    with pytest.raises(ValueError):
        q.gate(tmp_path, report)


def test_metered_receipt(tmp_path):
    from config.factory import metered

    folder = q.evidence(tmp_path)
    key = tmp_path / "meter"
    subprocess.run(
        ["/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-f", str(key), "-N", ""],
        check=True,
    )
    public = " ".join(key.with_suffix(".pub").read_text().split()[:2])
    admin.save(
        tmp_path, "factory-trust.json", {"meter": {"role": "meter", "key": public}}
    )
    admin.save(
        tmp_path,
        "factory-providers.json",
        {
            "codex": {
                "image": "example.invalid/synthetic@sha256:" + "a" * 64,
                "network": "harness-v3-egress",
            }
        },
    )

    def sign(body):
        return subprocess.run(
            ["/usr/bin/ssh-keygen", "-Y", "sign", "-n", "harness-v3", "-f", str(key)],
            input=encode(body),
            capture_output=True,
            check=True,
        ).stdout.decode()

    with closing(sqlite3.connect(folder.parent / "qualification.sqlite3")) as db:
        for scenario in (1, 2):
            ticket = metered.issue(tmp_path, db, "codex", scenario, "meter")
            with pytest.raises(ValueError):
                metered.issue(tmp_path, db, "codex", scenario, "meter")
            body = {
                "ticket": ticket,
                "cost_usd": 0.02,
                "calls": 1,
                "signers": ["meter"],
                "trust": ticket["trust"],
                "response": metered.CASES[scenario - 1][1],
            }
            for patch in ({"cost_usd": 0.21}, {"calls": 2}, {"response": {}}):
                bad = {**body, **patch}
                with pytest.raises(ValueError):
                    metered.receive(tmp_path, db, bad, sign(bad))
            metered.receive(tmp_path, db, body, sign(body))
            with pytest.raises(ValueError):
                metered.receive(tmp_path, db, body, sign(body))
        assert q.probes(tmp_path)["codex"] == {
            "status": "PASS",
            "calls": 2,
            "reported_usd": 0.04,
        }
        with db:
            db.execute("UPDATE probes SET cost=.01")
        assert q.probes(tmp_path)["codex"]["status"] == "BLOCKED"
