"""Cliente do protocolo JSON do Harness V3."""

from __future__ import annotations

import argparse
import json
import sqlite3
import subprocess
import sys
from pathlib import Path

from .identity import encode
from .setup import configure, doctor
from .store import request


def main() -> int:
    parser = argparse.ArgumentParser(description="Harness V3 — coordenador local")
    parser.add_argument(
        "action",
        choices=[
            "doctor",
            "configure",
            "propose",
            "confirm",
            "record",
            "plan",
            "replan",
            "approve",
            "authorize",
            "claim",
            "submit",
            "execute",
            "release",
            "accept",
            "reject",
            "next",
            "inspect",
            "history",
            "audit",
            "compile",
            "handoff",
        ],
    )
    parser.add_argument("slug", nargs="?")
    parser.add_argument(
        "payload", nargs="?", default="{}", help="JSON, @arquivo.json ou - para stdin"
    )
    parser.add_argument("--actor", default="")
    parser.add_argument("--cosigner")
    parser.add_argument(
        "--challenge",
        action="store_true",
        help="imprime o documento exato a assinar sem fazer a transição",
    )
    parser.add_argument("--signature", type=Path, action="append", default=[])
    args = parser.parse_args()
    try:
        if args.action in ("doctor", "configure"):
            result = (doctor if args.action == "doctor" else configure)(Path.cwd())
            print(json.dumps(result, ensure_ascii=False))
            return 0 if result["configured"] else 1
        if not args.slug:
            parser.error("slug obrigatório")
        raw = args.payload
        if raw == "-":
            raw = sys.stdin.read()
        elif raw.startswith("@"):
            raw = Path(raw[1:]).read_text(encoding="utf-8")
        data = json.loads(raw)
        result = request(
            Path.cwd(),
            args.slug,
            args.action,
            data,
            actor=args.actor,
            cosigner=args.cosigner,
            signatures=[p.read_text(encoding="ascii") for p in args.signature],
            challenge=args.challenge,
        )
        if args.challenge:
            sys.stdout.buffer.write(encode(result))
            return 0
        print(json.dumps({"ok": True, **result}, ensure_ascii=False))
        return 0
    except (
        EOFError,
        ValueError,
        TypeError,
        KeyError,
        OSError,
        sqlite3.Error,
        RecursionError,
        subprocess.SubprocessError,
    ) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
