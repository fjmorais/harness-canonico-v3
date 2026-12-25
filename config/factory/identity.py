"""Verificação de assinaturas destacadas OpenSSH. Nenhuma chave privada no coordenador."""

from __future__ import annotations

import base64
import json
import subprocess
import tempfile
from pathlib import Path

from .contracts import digest, fields, ident, require

ROLES = {
    "human",
    "auditor",
    "meter",
    "planner",
    "worker",
    "supervisor",
    "quality",
    "architecture",
    "security",
}


def identities(root: Path) -> dict:
    path = root / ".harness/factory-trust.json"
    require(
        path.is_file() and path.resolve() == path, "cadastro de identidades ausente"
    )
    trust = json.loads(path.read_text(encoding="utf-8"))
    require(
        isinstance(trust, dict) and trust,
        "cadastre chaves públicas em factory-trust.json",
    )
    seen = set()
    for name, entry in trust.items():
        ident(name)
        fields(entry, "role key")
        require(entry["role"] in ROLES, "papel inválido")
        key = entry["key"]
        require(
            isinstance(key, str) and key.startswith("ssh-ed25519 "),
            "use chave pública ssh-ed25519 sem comentário",
        )
        raw = base64.b64decode(key[12:], validate=True)
        require(
            len(raw) == 51
            and raw.startswith(b"\x00\x00\x00\x0bssh-ed25519\x00\x00\x00\x20")
            and raw not in seen,
            "chave inválida ou compartilhada entre atores",
        )
        seen.add(raw)
    return trust


def revoked(root: Path) -> set[str]:
    file = root / ".harness/factory-revocations.json"
    if not file.exists():
        return set()
    require(file.resolve() == file, "revogações fora da raiz")
    data = json.loads(file.read_text(encoding="utf-8"))
    require(isinstance(data, list), "revogações inválidas")
    return {ident(item) for item in data}


def envelope(
    root: Path,
    slug: str,
    action: str,
    data: dict,
    before: dict,
    after: dict,
    actor: str,
    cosigner: str | None,
) -> dict:
    trust = identities(root)
    mode = before["decision"]["effective"]
    roles = {
        "claim": "worker",
        "execute": "worker",
        "release": "worker",
        "submit": "worker",
        "plan": "planner",
        "record": "human" if mode == "A" else "planner",
        "accept": data.get("role"),
        "reject": data.get("role"),
    }
    role = roles.get(action, "human")
    require(
        before.get("run_id"),
        "estado legado sem assinatura, preserve o histórico e abra nova intenção",
    )
    require(
        ident(actor) in trust
        and trust[actor]["role"] == role
        and data.get("actor", actor) == actor,
        "ator não autorizado para a operação",
    )
    required = [actor]
    remote_sensitive = (
        action == "execute"
        and before["intent"]["si"] in ("C", "D")
        and before["bindings"][data["task"]]["provider"].get("network")
        == "harness-v3-egress"
    )
    if (action == "claim" and mode == "A") or remote_sensitive:
        require(
            cosigner and trust.get(cosigner, {}).get("role") == "human",
            "operação exige coassinatura humana",
        )
        required.append(str(cosigner))
    else:
        require(not cosigner, "coassinatura não prevista")
    require(not revoked(root).intersection(required), "identidade revogada")
    if before.get("trust"):
        require(before["trust"] == digest(trust), "cadastro mudou, abra nova intenção")
    task = data.get("task")
    job = after.get("jobs", {}).get(task, {})

    return {
        "schema": "HarnessApproval/v1",
        "slug": slug,
        "run": before["run_id"],
        "project": digest(str(root)),
        "signers": required,
        "trust": digest(trust),
        "action": action,
        "request": {**data, "proposal": digest(data["proposal"])}
        if action == "execute"
        else data,
        "bindings": after.get("bindings"),
        "intent": before["intent"],
        "policy": before["policy"],
        "decision": before["decision"],
        "route": after.get("route"),
        "artifacts": after["artifacts"],
        "plan_digest": after.get("seal"),
        "scope": after.get("plan", {}).get(task) if task else after.get("plan"),
        "previous": digest(before),
        "result": digest({**after, "trust": digest(trust)}),
        "token": job.get("token"),
        "expires": job.get("expires"),
        "round": job.get("round"),
        "proof": job.get("evidence"),
    }


def encode(message: dict) -> bytes:
    return (
        json.dumps(message, ensure_ascii=True, sort_keys=True, indent=2) + "\n"
    ).encode()


def verify(
    root: Path, message: dict, signatures: list[str], *, historical: bool = False
) -> None:
    trust = identities(root)
    if historical and message["trust"] != digest(trust):
        checksum = message["trust"]
        require(
            isinstance(checksum, str)
            and len(checksum) == 64
            and all(c in "0123456789abcdef" for c in checksum),
            "histórico inválido",
        )
        archive = root / ".harness/factory/trust-history" / (checksum + ".json")
        require(archive.is_file() and archive.resolve() == archive, "histórico ausente")
        old = json.loads(archive.read_text(encoding="utf-8"))
        require(
            isinstance(old, dict) and all(trust.get(k) == v for k, v in old.items()),
            "identidades históricas divergentes",
        )
        trust = old
    if not historical:
        require(
            not revoked(root).intersection(message["signers"]), "identidade revogada"
        )
    require(message["trust"] == digest(trust), "cadastro mudou")
    require(
        bool(message["signers"]) and len(signatures) == len(message["signers"]),
        "assinatura obrigatória, gere --challenge",
    )
    with tempfile.TemporaryDirectory() as tmp:
        allowed = Path(tmp) / "allowed"
        sig = Path(tmp) / "signature"
        for actor, signature in zip(message["signers"], signatures, strict=True):
            require(0 < len(signature) <= 8192, "assinatura inválida")
            allowed.write_text(
                actor + " " + trust[actor]["key"] + "\n", encoding="ascii"
            )
            sig.write_text(signature, encoding="ascii")
            proc = subprocess.run(
                [
                    "/usr/bin/ssh-keygen",
                    "-Y",
                    "verify",
                    "-f",
                    str(allowed),
                    "-I",
                    actor,
                    "-n",
                    "harness-v3",
                    "-s",
                    str(sig),
                ],
                input=encode(message),
                capture_output=True,
                check=False,
                timeout=10,
            )
            require(proc.returncode == 0, "assinatura inválida ou decisão obsoleta")


def audit(root: Path, conn, slug: str, state: dict) -> int:
    """Confere cadeia de recibos antes de enviar trabalho ao executor."""
    rows = conn.execute(
        """SELECT e.action,e.checksum,r.message,r.signatures
        FROM events e LEFT JOIN receipts r ON r.event_id=e.rowid AND r.slug=e.slug
        WHERE e.slug=? ORDER BY e.rowid""",
        (slug,),
    )
    last = None
    count = 0
    for action, checksum, body, sigs in rows:
        if last is None:
            require(action == "propose", "início de trilha ausente")
        else:
            require(body and sigs, "recibo ausente")
            msg = json.loads(body)
            require(
                msg["slug"] == slug
                and msg["run"] == state["run_id"]
                and msg["project"] == digest(str(root))
                and msg["action"] == action
                and msg["previous"] == last
                and msg["result"] == checksum,
                "recibo fora de sequência",
            )
            verify(root, msg, json.loads(sigs), historical=True)
            count += 1
        last = checksum
    require(last == digest(state), "estado sem recibo correspondente")
    return count
