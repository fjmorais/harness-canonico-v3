"""Administração local. Não imprime chaves ou variáveis de autenticação."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .adapters import CLIENTS, platforms
from .capacity import limits
from .contracts import digest, ident, policy_for, require
from .identity import identities, revoked
from .setup import validate_seed


def save(root: Path, name: str, value: object) -> None:
    target = root / ".harness" / name
    require(target.resolve() == target, "destino inválido")
    body = json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    validate_seed(name, body)
    with tempfile.NamedTemporaryFile(
        mode="w", dir=target.parent, encoding="utf-8", delete=False
    ) as handle:
        handle.write(body)
    os.replace(handle.name, target)


def providers(root: Path, pull: bool) -> dict:
    configured = platforms(root)
    result = {}
    docker = shutil.which("docker")
    for key, (binary, _, env) in CLIENTS.items():
        item = {
            "host": bool(shutil.which(binary)),
            "credential": bool(os.getenv(env)),
            "image_ready": False,
        }
        if key in configured and docker:
            image = configured[key]["image"]
            if pull:
                subprocess.run(
                    [docker, "pull", image],
                    check=True,
                    timeout=300,
                    capture_output=True,
                )
            item["image_ready"] = (
                subprocess.run(
                    [docker, "image", "inspect", image],
                    check=False,
                    timeout=15,
                    capture_output=True,
                ).returncode
                == 0
            )
        result[key] = item
    return result


def change_limits(root: Path) -> None:
    cfg = limits(root)
    policy = policy_for(root)
    for key in ("max_mode", "acceptance"):
        new = input(f"{key} [{policy[key]}] ").strip()
        if new:
            policy[key] = new
    for key, old in cfg.items():
        new = input(f"{key} [{old}] ").strip()
        if new:
            cfg[key] = int(new)
    validate_seed("factory-policy.json", json.dumps(policy))
    validate_seed("factory-limits.json", json.dumps(cfg))
    require(
        input("Digite APLICAR para salvar e revisar iniciativas em andamento. ")
        == "APLICAR",
        "cancelado",
    )
    save(root, "factory-limits.json", cfg)
    save(root, "factory-policy.json", policy)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action", choices=("providers", "limits", "revoke", "rotate", "stop", "resume")
    )
    parser.add_argument("--pull", action="store_true")
    parser.add_argument("--actor")
    parser.add_argument("--new-actor")
    parser.add_argument("--public-key", type=Path)
    parser.add_argument("--slug")
    args = parser.parse_args()
    root = Path.cwd()
    try:
        if args.action == "providers":
            print(json.dumps(providers(root, args.pull), indent=2))
        elif args.action == "limits":
            change_limits(root)
        elif args.action in ("stop", "resume"):
            path = (
                root
                / ".harness/factory"
                / ("STOP-" + ident(args.slug) if args.slug else "STOP")
            )
            require(path.resolve() == path, "sinal inválido")
            path.parent.mkdir(exist_ok=True, parents=True)
            if args.action == "stop":
                path.touch()
            else:
                path.unlink(missing_ok=True)
        else:
            trust = identities(root)
            require(args.actor in trust, "ator não cadastrado")
            denied = revoked(root)
            denied.add(args.actor)
            if args.action == "rotate":
                prior = json.dumps(trust, sort_keys=True)
                archive = (
                    root / ".harness/factory/trust-history" / (digest(trust) + ".json")
                )
                require(archive.resolve() == archive, "histórico de confiança inválido")
                new = ident(args.new_actor)
                path = args.public_key
                require(
                    path
                    and path.suffix == ".pub"
                    and new not in trust
                    and new not in denied,
                    "forneça novo ator e chave .pub",
                )
                trust[new] = {
                    "role": trust[args.actor]["role"],
                    "key": " ".join(path.read_text().split()[:2]),
                }
                validate_seed("factory-trust.json", json.dumps(trust))
                archive.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                if archive.exists():
                    require(
                        json.loads(archive.read_text()) == json.loads(prior),
                        "histórico divergente",
                    )
                else:
                    with archive.open("x", encoding="utf-8") as handle:
                        handle.write(prior)
            save(root, "factory-revocations.json", sorted(denied))
            if args.action == "rotate":
                save(root, "factory-trust.json", trust)
        return 0
    except (
        EOFError,
        ValueError,
        OSError,
        TypeError,
        subprocess.SubprocessError,
    ) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
