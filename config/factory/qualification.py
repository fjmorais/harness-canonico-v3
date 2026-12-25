"""Laboratório local, relatório sanitizado e decisão de prontidão da V3."""

from __future__ import annotations

import argparse
import html
import json
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from pathlib import Path

from .adapters import CLIENTS, platforms
from .contracts import digest, require
from .identity import encode, identities, revoked, verify
from .lab import docker_lab, git_lab, install_lab, native_lab
from .metered import confirmed
from .setup import doctor

CHECKS = (
    "git",
    "native",
    "linux_container",
    "install",
    "configuration",
    "linux_bwrap",
    "multi_agent",
    "production_controls",
    "external_audit",
)
EXTERNAL = ("linux_bwrap", "multi_agent", "production_controls", "external_audit")
VALIDITY = 86400


def revision(root: Path) -> str:
    paths = [
        *sorted((root / "config/factory").glob("*.py")),
        *sorted((root / "config/factory").glob("*.json")),
        *sorted((root / "config/budget_gate").glob("*.py")),
        *sorted((root / "config/evidence_gate").glob("*.py")),
        *sorted((root / ".harness").glob("factory-*.json")),
    ]
    for rel in (
        "install-harness",
        ".claude/skills/install-harness/scripts/install_harness.py",
        ".claude/skills/install-harness/scripts/stack_map.json",
        "config/contracts/budget-gate.yaml",
        "config/contracts/evidence-gate.yaml",
    ):
        if (root / rel).is_file():
            paths.append(root / rel)
    return digest(
        [
            (str(p.relative_to(root)), digest(p.read_text(encoding="utf-8")))
            for p in paths
        ]
    )


def evidence(root: Path) -> Path:
    folder = root / ".harness/factory/qualification"
    require(folder.resolve() == folder, "pasta de provas inválida")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    ignore = folder.parent / ".gitignore"
    require(not ignore.is_symlink(), "proteção de estado inválida")
    ignore.touch(exist_ok=True)
    if not ignore.stat().st_size:
        ignore.write_text("*\n", encoding="utf-8")
    return folder


def probes(root: Path) -> dict:
    path = root / ".harness/factory/qualification.sqlite3"
    clients = {
        key: {"calls": 0, "status": "BLOCKED", "reported_usd": None} for key in CLIENTS
    }
    if path.is_file():
        require(path.resolve() == path, "caderno inválido")
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            for key in clients:
                rows = db.execute(
                    "SELECT status,cost,ts,scenario,cap FROM probes WHERE provider=? ORDER BY scenario",
                    (key,),
                ).fetchall()
                if rows:
                    clients[key] = {
                        "calls": len(rows),
                        "status": "PASS"
                        if [r[3] for r in rows] == [1, 2]
                        and all(
                            r[0] == "PASS"
                            and r[4] == 20
                            and r[1] is not None
                            and 0 <= r[1] <= 0.20
                            and 0 <= time.time() - r[2] <= VALIDITY
                            and confirmed(root, db, key, r[3], r[1])
                            for r in rows
                        )
                        else "BLOCKED",
                        "reported_usd": round(sum(r[1] or 0 for r in rows), 8)
                        if all(r[1] is not None for r in rows)
                        else None,
                    }
    return clients


def run(
    root: Path,
    *,
    git: bool = False,
    native: bool = False,
    image: str = "",
    install: bool = False,
) -> dict:
    checks: dict[str, dict] = {key: {"status": "BLOCKED"} for key in CHECKS}

    def record(key, probe):
        try:
            detail = probe()
            checks[key] = {"status": "PASS", "detail": detail or {}}
        except (ValueError, OSError, subprocess.SubprocessError, sqlite3.Error) as exc:
            checks[key] = {"status": "FAIL", "error": type(exc).__name__}

    if git:
        record("git", git_lab)
    if native:
        record("native", native_lab)
        if sys.platform == "linux":
            checks["linux_bwrap"] = checks["native"]
    if image:
        record("linux_container", lambda: docker_lab(image))
    if install:
        record("install", lambda: install_lab(root))
    try:
        diagnostic = doctor(root)
        checks["configuration"] = {
            "status": "PASS"
            if diagnostic["configured"] and set(platforms(root)) == set(CLIENTS)
            else "BLOCKED",
            "issues": len(diagnostic["issues"]),
            "configured_clients": sorted(platforms(root)),
        }
    except (ValueError, OSError, TypeError):
        checks["configuration"] = {"status": "FAIL"}
    report = {
        "schema": "HarnessQualification/v1",
        "ts": int(time.time()),
        "revision": revision(root),
        "checks": checks,
        "clients": probes(root),
    }
    folder = evidence(root)
    prior = folder / "review.json"
    if prior.is_file() and not prior.is_symlink():
        prior.rename(folder / f"review-{time.time_ns()}.json")
    file = folder / "report.json"
    require(not file.is_symlink(), "relatório inválido")
    if file.is_file():
        file.rename(folder / f"report-{time.time_ns()}.json")
    file.write_bytes(encode(report))
    return report


def review_message(
    root: Path, report: dict, actor: str, decision: str, proofs: dict
) -> dict:
    trust = identities(root)
    require(
        actor in trust
        and trust[actor]["role"] == "auditor"
        and actor not in revoked(root),
        "auditor independente exigido",
    )
    require(
        decision in ("APPROVED", "APPROVED_WITH_RESTRICTIONS", "REJECTED", "BLOCKED"),
        "parecer inválido",
    )
    require(
        isinstance(proofs, dict) and set(proofs) <= set(EXTERNAL),
        "prova externa inválida",
    )
    for key, sha in proofs.items():
        require(
            isinstance(sha, str)
            and len(sha) == 64
            and all(c in "0123456789abcdef" for c in sha),
            "digest inválido",
        )
        file = evidence(root) / f"{key}.json"
        require(
            file.is_file() and not file.is_symlink() and file.stat().st_size <= 2097152,
            "prova externa ausente",
        )
        obj = json.loads(file.read_text(encoding="utf-8"))
        require(
            digest(obj) == sha
            and obj["report"] == digest(report)
            and obj["check"] == key
            and obj["status"] == "PASS"
            and obj["reference"],
            "prova não corresponde ao relatório",
        )
    return {
        "schema": "HarnessIndependentReview/v1",
        "report": digest(report),
        "decision": decision,
        "signers": [actor],
        "trust": digest(trust),
        "evidence": proofs,
    }


def gate(root: Path, report: dict) -> dict:
    require(
        report["schema"] == "HarnessQualification/v1", "versão de relatório inválida"
    )
    require(
        0 <= time.time() - report["ts"] <= VALIDITY
        and report["revision"] == revision(root),
        "relatório vencido ou versão alterada",
    )
    checks = {k: report["checks"][k]["status"] for k in CHECKS}
    current = probes(root)
    require(report["clients"] == current, "provas dos clientes divergentes ou vencidas")
    checks.update({k: current[k]["status"] for k in CLIENTS})
    require(
        sum(c["calls"] for c in current.values()) <= 10
        and sum(c["reported_usd"] or 0 for c in current.values()) <= 2,
        "limites da rodada excedidos",
    )
    checks["independent"] = "BLOCKED"
    file = evidence(root) / "review.json"
    require(not file.is_symlink(), "parecer inválido")
    if file.is_file():
        obj = json.loads(file.read_text(encoding="utf-8"))
        msg = review_message(root, report, obj["actor"], obj["decision"], obj["proofs"])
        verify(root, msg, [obj["signature"]])
        checks["independent"] = (
            "PASS" if msg["decision"] == "APPROVED" else msg["decision"]
        )
        for key in obj["proofs"]:
            if checks[key] == "BLOCKED":
                checks[key] = "PASS"
    ready = all(v == "PASS" for v in checks.values())
    return {
        "status": "AWAITING_HUMAN_RELEASE" if ready else "BLOCKED",
        "checks": checks,
        "production_authorized": False,
        "report": digest(report),
    }


def dashboard(root: Path, report: dict, result: dict) -> None:
    labels = {
        "git": "Git e worktrees",
        "native": "Sandbox nativo",
        "linux_container": "Contêiner Linux",
        "install": "Instalação e migração",
        "configuration": "Configuração",
        "linux_bwrap": "Linux com Bubblewrap",
        "multi_agent": "Execução multiagente real",
        "production_controls": "Controles externos de produção",
        "external_audit": "Auditoria externa",
        "independent": "Revisão independente",
    }
    rows = []
    for key, status in result["checks"].items():
        client = report["clients"].get(key)
        info = f"{client['calls']} / 2 chamadas" if client else ""
        rows.append(
            f'<tr><td>{html.escape(labels.get(key, key.title()))}</td><td>{info}</td><td class="{"ok" if status == "PASS" else "pending"}">{html.escape(status)}</td></tr>'
        )
    count = sum(v["calls"] for v in report["clients"].values())
    cost = sum(v["reported_usd"] or 0 for v in report["clients"].values())
    page = f"""<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Homologação · Harness V3</title><style>body{{background:#111c28;color:#eef4ff;font:16px system-ui;margin:auto;max-width:880px;padding:5vw}}h1{{font-size:clamp(32px,5vw,58px);letter-spacing:-.04em;margin:.25em 0}}small,td:nth-child(2){{color:#abc0d5}}table{{width:100%;border-collapse:collapse;margin:2em 0}}td{{padding:.8em .25em;border-bottom:1px solid #33495e}}td:last-child{{text-align:right;font-weight:650}}.ok{{color:#68e8ba}}.pending{{color:#ffcd80}}code{{overflow-wrap:anywhere}}</style>
<small>HARNESS V3 / HOMOLOGAÇÃO LOCAL</small><h1>{"Revisão humana pendente" if result["status"] != "BLOCKED" else "Liberação bloqueada"}</h1>
<p>{count} de 10 chamadas · US$ {cost:.7f} reportados · teto de US$ 2</p>
<table>{"".join(rows)}</table><p>Este relatório não autoriza operações em produção. Revalide a versão e o prazo de 24 horas na CLI.</p><small><code>{result["report"]}</code></small></html>"""
    file = evidence(root) / "index.html"
    require(not file.is_symlink(), "painel inválido")
    file.write_text(page, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action", choices=["run", "gate", "export", "review", "dashboard"]
    )
    parser.add_argument("--git", action="store_true")
    parser.add_argument("--native", action="store_true")
    parser.add_argument("--install", action="store_true")
    parser.add_argument("--linux-image", default="")
    parser.add_argument("--destination", type=Path)
    parser.add_argument("--actor")
    parser.add_argument("--decision", default="BLOCKED")
    parser.add_argument("--proofs", type=Path)
    parser.add_argument("--signature", type=Path)
    args = parser.parse_args()
    root = Path.cwd()
    try:
        folder = evidence(root)
        if args.action == "run":
            report = run(
                root,
                git=args.git,
                native=args.native,
                image=args.linux_image,
                install=args.install,
            )
        else:
            source = folder / "report.json"
            require(
                source.is_file()
                and not source.is_symlink()
                and source.stat().st_size <= 2097152,
                "relatório inválido ou ausente",
            )
            report = json.loads(source.read_text(encoding="utf-8"))
        if args.action == "export":
            gate(root, report)
            require(
                set(report) == {"schema", "ts", "revision", "clients", "checks"}
                and set(report["checks"]) == set(CHECKS),
                "campos extras no relatório",
            )
            for key, item in report["checks"].items():
                require(
                    item["status"] in ("PASS", "BLOCKED", "FAIL")
                    and set(item)
                    <= {"status", "issues", "configured_clients", "error", "detail"},
                    "check inválido",
                )
                require(
                    set(item.get("configured_clients", [])) <= set(CLIENTS)
                    and type(item.get("issues", 0)) is int
                    and item.get("error", "")
                    in (
                        "",
                        "ValueError",
                        "PermissionError",
                        "FileNotFoundError",
                        "OSError",
                        "TimeoutExpired",
                        "CalledProcessError",
                        "OperationalError",
                        "RuntimeError",
                        "JSONDecodeError",
                    ),
                    "dados inesperados",
                )
                item_detail = item.get("detail", {})
                allowed = (
                    {"new", "existing", "v2"}
                    if key == "install"
                    else {
                        "cpu",
                        "memory_mb",
                        "pids",
                        "network",
                        "readonly",
                        "tmp_mb",
                        "timeout_cleanup",
                    }
                    if key == "linux_container"
                    else set()
                )
                require(
                    set(item_detail) <= allowed
                    and all(
                        type(v) in (int, bool) or v in ("PASS", "none")
                        for v in item_detail.values()
                    ),
                    "detalhe inválido",
                )
            require(
                args.destination
                and args.destination.parent.is_dir()
                and root not in args.destination.resolve().parents,
                "use arquivo novo fora do projeto",
            )
            with args.destination.open("xb") as handle:
                handle.write(encode(report))
            print(digest(report))
            return 0
        if args.action == "review":
            proofs = json.loads(args.proofs.read_text()) if args.proofs else {}
            msg = review_message(root, report, args.actor, args.decision, proofs)
            if not args.signature:
                sys.stdout.buffer.write(encode(msg))
                return 0
            sig = args.signature.read_text(encoding="ascii")
            verify(root, msg, [sig])
            review = folder / "review.json"
            require(not review.is_symlink(), "parecer inválido")
            review.write_bytes(
                encode(
                    {
                        "actor": args.actor,
                        "decision": args.decision,
                        "proofs": proofs,
                        "signature": sig,
                    }
                )
            )
        result = gate(root, report)
        dashboard(root, report, result)
        print(json.dumps(result, ensure_ascii=False))
        return int(result["status"] == "BLOCKED")
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        sqlite3.Error,
        subprocess.SubprocessError,
    ) as exc:
        print(
            json.dumps(
                {"status": "BLOCKED", "error": str(exc), "production_authorized": False}
            )
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
