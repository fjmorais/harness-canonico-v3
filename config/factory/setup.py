"""Pré-voo dos projetos instalados e ativação explícita de identidades."""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

from .adapters import CLIENTS, platforms
from .capacity import limits
from .contracts import policy_for, require
from .identity import identities, revoked


def validate_seed(name: str, body: str) -> None:
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory).resolve()
        (root / ".harness").mkdir()
        validator = {
            "factory-trust.json": identities,
            "factory-policy.json": policy_for,
            "factory-limits.json": limits,
            "factory-revocations.json": revoked,
            "factory-providers.json": platforms,
        }[name]
        (root / ".harness" / name).write_text(body, encoding="utf-8")
        validator(root)


def configure(root: Path) -> dict:
    trust = root / ".harness/factory-trust.json"
    require(
        trust.resolve() == trust
        and trust.is_file()
        and json.loads(trust.read_text(encoding="utf-8")) == {},
        "cadastro já ativo ou ausente. Preserve identidades existentes",
    )
    print(
        "Cadastro inicial. Use apenas arquivos públicos .pub. Enter para concluir.",
        file=sys.stderr,
    )
    entries = {}
    while True:
        print("Identificador do ator: ", file=sys.stderr, end="", flush=True)
        name = input().strip()
        if not name:
            break
        require(name not in entries, "ator repetido")
        print(
            "Papel (human, planner, worker, supervisor, quality, architecture, security, auditor, meter): ",
            file=sys.stderr,
            end="",
            flush=True,
        )
        role = input().strip()
        print("Arquivo público Ed25519 (.pub): ", file=sys.stderr, end="", flush=True)
        path = Path(input().strip()).expanduser()
        require(
            path.suffix == ".pub" and path.stat().st_size < 8192, "informe arquivo .pub"
        )
        entries[name] = {
            "role": role,
            "key": " ".join(path.read_text(encoding="utf-8").split()[:2]),
        }
    body = json.dumps(entries, indent=2) + "\n"
    validate_seed(trust.name, body)
    print(body, file=sys.stderr)
    print(
        "Digite CADASTRAR para confirmar estes papéis e chaves públicas.",
        file=sys.stderr,
    )
    require(input() == "CADASTRAR", "cancelado")
    require(json.loads(trust.read_text(encoding="utf-8")) == {}, "cadastro mudou")
    trust.write_text(body, encoding="utf-8")
    return doctor(root)


def doctor(root: Path) -> dict:
    policy = policy_for(root)
    providers = platforms(root)
    issues = []
    try:
        trust = identities(root)
    except (OSError, ValueError, TypeError) as exc:
        issues.append(str(exc))
        trust = {}
    denied = revoked(root)
    limits(root)
    roles = [x["role"] for name, x in trust.items() if name not in denied]
    needed = {"human", "planner", "worker"}
    if policy["acceptance"] == "supervisor":
        needed.add("supervisor")
    if policy["acceptance"] in ("panel", "supervisor"):
        needed.update(("security", "architecture", "quality"))
    if needed.difference(roles):
        issues.append("papéis ausentes: " + ", ".join(sorted(needed.difference(roles))))
    if not Path("/usr/bin/ssh-keygen").is_file():
        issues.append("OpenSSH ausente")
    sandbox = "/usr/bin/sandbox-exec" if sys.platform == "darwin" else "bwrap"
    if not shutil.which(sandbox):
        issues.append("sandbox ausente")
    if providers and not shutil.which("docker"):
        issues.append("Docker ausente")
    for filename in (
        "AGENTS.md",
        ".github/copilot-instructions.md",
        "docs/harness-v3.md",
        ".claude/skills/harness-v3/SKILL.md",
        ".cursor/skills/harness-v3/SKILL.md",
    ):
        file = root / filename
        if not file.is_file() or "config.factory" not in file.read_text(
            encoding="utf-8"
        ):
            issues.append(f"integrar orientação V3 em {filename}")
    return {
        "version": 3,
        "configured": not issues,
        "issues": issues,
        "targets": policy["targets"],
        "clients": {
            k: {
                "configured": k in providers,
                "binary_on_host": bool(shutil.which(v[0])),
            }
            for k, v in CLIENTS.items()
        },
    }
