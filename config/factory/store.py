"""Uma transação local por pedido. A assinatura é conferida dentro do lock."""

from __future__ import annotations

import json
import secrets
import sqlite3
import time
from contextlib import closing
from pathlib import Path

from .capacity import preflight
from .contracts import decompose, digest, ident, policy_for, require
from .engine import next_step, transition
from .identity import audit, envelope, revoked, verify


def request(
    root: Path,
    slug: str,
    action: str,
    data: dict,
    *,
    actor: str = "",
    cosigner: str | None = None,
    signatures: list[str] | None = None,
    challenge: bool = False,
) -> dict:
    root = root.resolve()
    ident(slug)
    require(isinstance(data, dict), "o pedido deve ser um objeto JSON")
    directory = root / ".harness/factory"
    db = directory / "state.sqlite3"
    require(db.resolve() == db, "estado fora do projeto")
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    ignore = directory / ".gitignore"
    try:
        with ignore.open("x", encoding="utf-8") as f:
            f.write("*\n")
    except FileExistsError:
        require(
            ignore.is_file() and not ignore.is_symlink(), "proteção de estado inválida"
        )
    with closing(sqlite3.connect(db)) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS runs(slug TEXT PRIMARY KEY, body TEXT, checksum TEXT)"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS events(slug TEXT, ts INTEGER, action TEXT, actor TEXT, task TEXT, checksum TEXT)"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS receipts(slug TEXT, event_id INTEGER PRIMARY KEY, message TEXT, signatures TEXT)"
        )

        def read() -> dict:
            row = conn.execute(
                "SELECT body,checksum FROM runs WHERE slug=?", (slug,)
            ).fetchone()
            if not row:
                return {}
            state = json.loads(row[0])
            require(
                isinstance(state, dict) and digest(state) == row[1], "estado corrompido"
            )
            return state

        with conn:
            conn.execute("BEGIN IMMEDIATE")
            state = read()
            before = json.loads(json.dumps(state))
            now = int(time.time())
            if action in ("execute", "accept", "reject", "handoff") and not challenge:
                audit(root, conn, slug, state)
            if action in ("audit", "compile"):
                require(
                    state and not challenge, "iniciativa ausente ou consulta inválida"
                )
                if action == "compile":
                    return decompose(root, data, state["intent"]["effect"])
                return {"verified": audit(root, conn, slug, state)}
            if action == "history":
                require(
                    state and not challenge, "iniciativa ausente ou consulta inválida"
                )
                rows = conn.execute(
                    "SELECT ts,action,actor,task,checksum FROM events WHERE slug=? ORDER BY rowid",
                    (slug,),
                )
                return {"events": list(rows)}
            if action in ("claim", "execute"):
                preflight(root, slug)
                denied = revoked(root)
                if denied:
                    participants = {
                        actor
                        for row in conn.execute(
                            "SELECT message FROM receipts WHERE slug=?", (slug,)
                        )
                        for actor in json.loads(row[0])["signers"]
                    }
                    require(
                        not denied.intersection(participants),
                        "iniciativa suspensa por revogação",
                    )
            public = action in ("next", "inspect", "propose")
            require(not public or not challenge, "ação sem assinatura")
            # A transição é especulativa até a verificação. Nada é gravado em caso de falha.
            approvals: list[dict] = []
            result = transition(
                root, state, policy_for(root), action, data, now, approvals
            )
            message = None
            if action == "propose":
                state["run_id"] = secrets.token_hex(24)
            if not public:
                actor = actor or data.get("actor", "")
                message = envelope(
                    root, slug, action, data, before, state, actor, cosigner
                )
                message["human_approvals"] = approvals
                if challenge:
                    return message
                verify(root, message, signatures or [])
                state["trust"] = message["trust"]
                if action == "claim":
                    result["contract"]["authorization"] = {
                        "message": message,
                        "signatures": signatures,
                    }
            if action not in ("next", "inspect"):
                checksum = digest(state)
                conn.execute(
                    "INSERT OR REPLACE INTO runs VALUES (?,?,?)",
                    (slug, json.dumps(state), checksum),
                )
                event = conn.execute(
                    "INSERT INTO events VALUES (?,?,?,?,?,?)",
                    (
                        slug,
                        now,
                        action,
                        actor if message else None,
                        data.get("task"),
                        checksum,
                    ),
                )
                if message:
                    conn.execute(
                        "INSERT INTO receipts VALUES (?,?,?,?)",
                        (
                            slug,
                            event.lastrowid,
                            json.dumps(message),
                            json.dumps(signatures),
                        ),
                    )
            response = {
                "slug": slug,
                "next": next_step(state, now),
                "decision": state["decision"],
                **result,
            }
    if action == "execute":
        from .runner import execute

        response.update(execute(root, slug, data))
    return response
