"""Reservas e recibos de um executor externo com teto financeiro próprio. Sem rede."""

from __future__ import annotations

import argparse
import json
import secrets
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from pathlib import Path

from .adapters import CLIENTS, platforms
from .contracts import digest, fields, require
from .identity import encode, identities, revoked, verify
from .live_probe import CASES, reserve


def issue(
    root: Path, db: sqlite3.Connection, client: str, scenario: int, meter: str
) -> dict:
    from .qualification import revision

    trust = identities(root)
    require(
        trust.get(meter, {}).get("role") == "meter" and meter not in revoked(root),
        "medidor não autorizado",
    )
    require(client in CLIENTS and scenario in (1, 2), "cenário inválido")
    entry = platforms(root).get(client)
    require(
        entry and entry["network"] == "harness-v3-egress",
        "imagem e rede controlada obrigatórias",
    )
    assert entry is not None
    ticket = {
        "schema": "HarnessMeteredProbe/v1",
        "nonce": secrets.token_hex(24),
        "client": client,
        "scenario": scenario,
        "prompt": CASES[scenario - 1][0],
        "revision": revision(root),
        "image": entry["image"],
        "max_usd_cents": 20,
        "max_calls": 1,
        "expires": int(time.time()) + 900,
        "trust": digest(trust),
        "signers": [meter],
    }
    with db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS tickets(client TEXT,scenario INTEGER,ticket TEXT,body TEXT,signature TEXT,PRIMARY KEY(client,scenario))"
        )
        reserve(db, client, scenario, ticket=ticket)
    return ticket


def validate(root: Path, ticket: dict, body: dict, signature: str) -> float:
    from .qualification import revision

    fields(body, "ticket cost_usd response calls signers trust")
    require(
        body["ticket"] == ticket
        and ticket["revision"] == revision(root)
        and body["signers"] == ticket["signers"]
        and body["trust"] == ticket["trust"]
        and len(body["signers"]) == 1
        and identities(root)[body["signers"][0]]["role"] == "meter",
        "recibo divergente",
    )
    verify(root, body, [signature])
    cost = body["cost_usd"]
    require(
        type(cost) in (float, int)
        and 0 <= cost <= 0.20
        and type(body["calls"]) is int
        and body["calls"] == 1,
        "limite financeiro ou de chamadas inválido",
    )
    require(
        body["response"] == CASES[ticket["scenario"] - 1][1], "resposta não homologada"
    )
    return float(cost)


def receive(root: Path, db: sqlite3.Connection, body: dict, signature: str) -> None:
    ticket = body["ticket"]
    key = (ticket["client"], ticket["scenario"])
    with db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            "SELECT ticket FROM tickets WHERE client=? AND scenario=? AND body IS NULL",
            key,
        ).fetchone()
        require(
            row and json.loads(row[0]) == ticket and ticket["expires"] >= time.time(),
            "reserva ausente, consumida ou vencida",
        )
        cost = validate(root, ticket, body, signature)
        changed = db.execute(
            "UPDATE probes SET status='PASS',cost=? WHERE provider=? AND scenario=? AND status='UNKNOWN'",
            (cost, *key),
        )
        require(changed.rowcount == 1, "reserva não disponível")
        db.execute(
            "UPDATE tickets SET body=?,signature=? WHERE client=? AND scenario=?",
            (encode(body).decode(), signature, *key),
        )


def confirmed(
    root: Path, db: sqlite3.Connection, client: str, scenario: int, cost: float
) -> bool:
    exists = db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='tickets'"
    ).fetchone()
    row = (
        db.execute(
            "SELECT ticket,body,signature FROM tickets WHERE client=? AND scenario=?",
            (client, scenario),
        ).fetchone()
        if exists
        else None
    )
    if not row:
        return client == "claude"
    ticket = json.loads(row[0])
    return bool(
        row[1]
        and ticket["client"] == client
        and ticket["scenario"] == scenario
        and validate(root, ticket, json.loads(row[1]), row[2]) == cost
    )


def main() -> int:
    from .qualification import evidence

    parser = argparse.ArgumentParser()
    choices = parser.add_subparsers(dest="command", required=True)
    send = choices.add_parser("reserve")
    send.add_argument("--client", choices=list(CLIENTS), required=True)
    send.add_argument("--scenario", type=int, choices=(1, 2), required=True)
    send.add_argument("--meter", required=True)
    accept = choices.add_parser("receive")
    accept.add_argument("--receipt", type=Path, required=True)
    accept.add_argument("--signature", type=Path, required=True)
    args = parser.parse_args()
    root = Path.cwd()
    try:
        path = evidence(root).parent / "qualification.sqlite3"
        require(not path.is_symlink(), "caderno inválido")
        with closing(sqlite3.connect(path)) as db:
            if args.command == "reserve":
                sys.stdout.buffer.write(
                    encode(issue(root, db, args.client, args.scenario, args.meter))
                )
            else:
                require(
                    args.receipt.stat().st_size <= 65536
                    and args.signature.stat().st_size <= 8192,
                    "recibo grande demais",
                )
                receive(
                    root,
                    db,
                    json.loads(args.receipt.read_text()),
                    args.signature.read_text(encoding="ascii"),
                )
                print('{"recorded":true}')
        return 0
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        sqlite3.Error,
        subprocess.SubprocessError,
    ) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
