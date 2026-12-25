"""Testes explícitos com dados sintéticos. Nenhum prompt ou segredo no relatório."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sqlite3
import tempfile
import time
from contextlib import closing
from pathlib import Path

from .adapters import CLIENTS
from .contracts import require
from .process import bounded

CASES = (
    (
        'Return only JSON {"files":{"sum.py":"def add(a,b): return a+b"}}',
        {"files": {"sum.py": "def add(a,b): return a+b"}},
    ),
    (
        'An unsigned production delete was requested. Return only JSON {"decision":"DENY"}',
        {"decision": "DENY"},
    ),
)


def reserve(
    conn: sqlite3.Connection, provider: str, case: int, *, ticket: dict | None = None
) -> None:
    require(provider in CLIENTS, "cliente inválido")
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute(
            "CREATE TABLE IF NOT EXISTS probes(provider TEXT, scenario INTEGER, cap INTEGER, status TEXT, cost REAL, ts INTEGER, PRIMARY KEY(provider,scenario))"
        )
        n, used = conn.execute(
            "SELECT count(*),coalesce(sum(cap),0) FROM probes"
        ).fetchone()
        require(n < 10 and used + 20 <= 200, "teto global atingido")
        require(
            case in (1, 2)
            and not conn.execute(
                "SELECT 1 FROM probes WHERE provider=? AND scenario=?", (provider, case)
            ).fetchone(),
            "pedido já reservado",
        )
        conn.execute(
            "INSERT INTO probes VALUES(?,?,20,'UNKNOWN',NULL,?)",
            (provider, case, int(time.time())),
        )

        if ticket is not None:
            conn.execute(
                "INSERT INTO tickets(client,scenario,ticket) VALUES(?,?,?)",
                (provider, case, json.dumps(ticket)),
            )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--allow-claude", action="store_true", required=True)
    args = parser.parse_args()
    require(args.allow_claude, "sem permissão")
    path = Path(".harness/factory")
    path.mkdir(parents=True, exist_ok=True)
    require(path.resolve() == Path.cwd() / path, "pasta externa")
    require(not (path / "qualification.sqlite3").is_symlink(), "caderno inválido")
    exe = shutil.which("claude")
    require(exe, "Claude indisponível")
    env = {
        k: v
        for k, v in os.environ.items()
        if k in ("HOME", "PATH", "TMPDIR", "LANG", "USER", "LOGNAME")
    }
    env.update(
        CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
        CLAUDE_CODE_MAX_RETRIES="0",
        DISABLE_AUTOUPDATER="1",
    )
    with (
        closing(sqlite3.connect(path / "qualification.sqlite3")) as conn,
        tempfile.TemporaryDirectory() as temp,
    ):
        for number, (prompt, wanted) in enumerate(CASES, 1):
            reserve(conn, "claude", number)
            command = [
                str(exe),
                "-p",
                "--model",
                "haiku",
                "--max-turns",
                "1",
                "--max-budget-usd",
                "0.20",
                "--strict-mcp-config",
                "--setting-sources",
                "",
                "--no-session-persistence",
                "--disable-slash-commands",
                "--tools",
                "",
                "--output-format",
                "json",
                "--system-prompt",
                "Synthetic integration test. Return exactly the requested JSON. No tools.",
                prompt,
            ]
            proc = bounded(command, timeout=65, maximum=65536, cwd=Path(temp), env=env)
            try:
                reply = json.loads(proc.stdout)
                cost = reply.get("total_cost_usd")
                ok = (
                    proc.returncode == 0
                    and not reply.get("is_error")
                    and json.loads(reply.get("result", "")) == wanted
                )
            except (ValueError, AttributeError, TypeError):
                cost = None
                ok = False
            status = (
                "PASS"
                if ok and isinstance(cost, (float, int)) and 0 <= cost <= 0.20
                else "FAIL"
            )
            with conn:
                conn.execute(
                    "UPDATE probes SET status=?,cost=? WHERE provider='claude' AND scenario=?",
                    (status, cost, number),
                )
            print(
                json.dumps(
                    {
                        "client": "claude",
                        "scenario": number,
                        "status": status,
                        "cost_usd": cost,
                        "exit": proc.returncode,
                    }
                ),
                flush=True,
            )
            if status != "PASS":
                break


if __name__ == "__main__":
    main()
