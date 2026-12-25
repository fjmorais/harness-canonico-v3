"""Controle local de admissão. Compartilhe o diretório do pool entre projetos do mesmo host."""

from __future__ import annotations

import json
import os
import sqlite3
import time
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path

from .contracts import digest, require

DEFAULT = json.loads(
    Path(__file__).with_name("default-limits.json").read_text(encoding="utf-8")
)


def limits(root: Path) -> dict:
    path = root / ".harness/factory-limits.json"
    if not path.exists():
        return dict(DEFAULT)
    require(path.resolve() == path, "limites fora da raiz")
    data = json.loads(path.read_text(encoding="utf-8"))
    require(
        isinstance(data, dict) and data.keys() == DEFAULT.keys(), "limites incompletos"
    )
    for key, value in data.items():
        require(
            type(value) is int and 0 < value <= DEFAULT[key], f"limite inválido: {key}"
        )
    return data


def stopped(root: Path, slug: str) -> bool:
    return any(
        (root / ".harness/factory" / name).exists() for name in ("STOP", "STOP-" + slug)
    )


def preflight(root: Path, slug: str) -> None:
    from config.budget_gate.cli import DEFAULT_CONTRACT, _read_view
    from config.budget_gate.contract import BudgetGateContract

    require(not stopped(root, slug), "execução suspensa pelo operador")
    view = _read_view(
        root / ".harness/budget",
        now=datetime.now(timezone.utc),  # noqa: UP017 - Python 3.10 nos destinos
        contract=BudgetGateContract.load(DEFAULT_CONTRACT),
        slug=slug.replace("_", "-"),
    )
    require(not view.hard, "budget-gate esgotado")


def pool_path(root: Path) -> Path:
    configured = os.environ.get("HARNESS_FACTORY_POOL")
    pool = Path(configured) if configured else root / ".harness/factory"
    require(
        pool.is_absolute() and pool.resolve() == pool,
        "pool precisa de caminho absoluto sem links",
    )
    pool.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = pool / "capacity.sqlite3"
    require(not path.is_symlink(), "pool inválido")
    return path


@contextmanager
def slot(root: Path, slug: str, provider: str, token: str, expires: int):
    preflight(root, slug)
    cfg = limits(root)
    project = digest(str(root))
    with closing(sqlite3.connect(pool_path(root), timeout=10)) as db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS slots(token TEXT PRIMARY KEY, project TEXT, slug TEXT, provider TEXT, expires INTEGER, ceiling INTEGER)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS breaker(provider TEXT PRIMARY KEY, failures INTEGER, until_at INTEGER)"
        )
        with db:
            db.execute("BEGIN IMMEDIATE")
            now = int(time.time())
            require(expires > now, "reserva vencida")
            db.execute("DELETE FROM slots WHERE expires<=?", (now,))
            row = db.execute(
                "SELECT until_at FROM breaker WHERE provider=?", (provider,)
            ).fetchone()
            require(not row or row[0] <= now, "provedor em espera após falhas")
            counts = db.execute(
                """SELECT count(*),coalesce(sum(project=?),0),coalesce(sum(project=? AND slug=?),0),
                                coalesce(sum(provider=?),0),min(ceiling) FROM slots""",
                (project, project, slug, provider),
            ).fetchone()
            require(
                counts[0] < min(cfg["global"], counts[4] or cfg["global"]),
                "limite global",
            )
            for key, count in zip(
                ("project", "initiative", "provider"), counts[1:4], strict=True
            ):
                require(count < cfg[key], f"limite {key}")
            db.execute(
                "INSERT INTO slots VALUES (?,?,?,?,?,?)",
                (token, project, slug, provider, expires, cfg["global"]),
            )
        ok = False
        try:
            yield cfg
            ok = True
        finally:
            with db:
                db.execute("BEGIN IMMEDIATE")
                db.execute("DELETE FROM slots WHERE token=?", (token,))
                if ok:
                    db.execute(
                        "DELETE FROM breaker WHERE provider=? AND until_at<=?",
                        (provider, int(time.time())),
                    )
                else:
                    db.execute(
                        """INSERT INTO breaker VALUES (?,1,0)
                                ON CONFLICT(provider) DO UPDATE SET failures=failures+1""",
                        (provider,),
                    )
                    db.execute(
                        "UPDATE breaker SET until_at=?,failures=0 WHERE provider=? AND failures>=?",
                        (int(time.time()) + cfg["cooldown"], provider, cfg["failures"]),
                    )
