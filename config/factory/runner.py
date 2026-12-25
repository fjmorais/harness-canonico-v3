"""Executa uma reserva autenticada e produz uma proposta separada do checkout."""

from __future__ import annotations

import json
import time
from pathlib import Path

from config.evidence_gate.manifest import (
    CriterionEvidence,
    TaskManifest,
    save_task_manifest,
)

from .adapters import invoke, platforms
from .capacity import limits, slot, stopped
from .contracts import digest, fields, local_path, require
from .environment import detect
from .isolation import check, snapshot, workspace


def binding(root: Path, spec: dict) -> dict:
    runtime = spec["runtime"]
    provider = runtime["provider"]
    entry = {} if provider == "local" else platforms(root)[provider]
    return {
        "provider": entry,
        "inputs": digest(snapshot(root, runtime["inputs"])),
        "limits": limits(root),
    }


def output_path(root: Path, token: str) -> Path:
    path = root / ".harness/factory/results" / token / "proposal.json"
    require(path.resolve() == path, "saída fora do projeto")
    return path


def validate_output(spec: dict, proposal: dict) -> dict:
    fields(proposal, "files")
    files = proposal["files"]
    require(
        isinstance(files, dict) and set(files) == set(spec["paths"]),
        "proposta fora do escopo",
    )
    require(
        all(isinstance(content, str) for content in files.values())
        and len(json.dumps(files)) <= 2097152,
        "arquivos inválidos ou acima do limite",
    )
    return files


def execute(root: Path, slug: str, data: dict) -> dict:
    from .store import request

    state = request(root, slug, "inspect", {})["state"]
    request(root, slug, "audit", {})
    task = data["task"]
    spec = state["plan"][task]
    intent = state["intent"]
    detect(intent, dispatch=True)
    require(
        intent["environment"] != "production", "sem conexão produtiva pelo executor"
    )
    require(intent["effect"] != "delete", "exclusão segue procedimento externo")
    job = state["jobs"][task]
    token = job["token"]
    require(
        token == data["token"]
        and job["expires"] > time.time()
        and job["execution"] == digest(data),
        "execução sem autorização atual",
    )
    runtime = spec["runtime"]
    provider = runtime["provider"]
    with slot(root, slug, provider, token, job["expires"]) as cfg:
        return run_isolated(root, slug, task, token, data, state, spec, cfg)


def run_isolated(
    root: Path,
    slug: str,
    task: str,
    token: str,
    data: dict,
    state: dict,
    spec: dict,
    cfg: dict,
) -> dict:
    from .store import request

    runtime = spec["runtime"]
    provider = runtime["provider"]

    def cancelled() -> bool:
        return stopped(root, slug) or time.time() >= state["jobs"][task]["expires"]

    inputs = snapshot(root, runtime["inputs"])
    bound = state["bindings"][task]
    require(
        bound == binding(root, spec) and digest(inputs) == bound["inputs"],
        "entradas ou provedor alterados",
    )
    output = output_path(root, token)
    output.parent.mkdir(mode=0o700, parents=True, exist_ok=False)
    if provider == "local":
        proposal = data["proposal"]
    else:
        require(data["proposal"] is None, "provedor externo não recebe proposta local")
        proposal = invoke(
            provider,
            bound["provider"],
            {"leg": spec["leg"], "paths": spec["paths"], "inputs": inputs},
            cfg=cfg,
            cancel=cancelled,
        )
    files = validate_output(spec, proposal)
    with workspace(root, git=runtime["workspace"] == "git") as area:
        for name, content in {**inputs, **files}.items():
            path = local_path(area, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        check(
            area,
            runtime["check"],
            timeout=cfg["check_seconds"],
            maximum=cfg["output_bytes"],
            cancel=cancelled,
        )
    current = request(root, slug, "inspect", {})["state"]["jobs"][task]
    require(
        current["token"] == token and current["expires"] > time.time(),
        "reserva vencida",
    )
    require(not cancelled(), "reserva cancelada")
    output.write_text(json.dumps(proposal, ensure_ascii=False), encoding="utf-8")
    folder = root / ".harness/evidence-gate"
    criterion = spec["criterion"]
    rel = f"logs/{token}/{criterion}.log"
    log = folder / rel
    require(
        log.resolve() == log and (folder / "tasks").resolve() == folder / "tasks",
        "prova fora do projeto",
    )
    log.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "output": digest(proposal),
        "execution": digest(data),
        "spec": digest(spec),
    }
    log.write_text(json.dumps(record), encoding="utf-8")
    item = CriterionEvidence(
        criterion,
        "factory isolated check",
        tuple(spec["paths"] or runtime["inputs"] or [criterion]),
        0,
        rel,
    )
    save_task_manifest(folder, TaskManifest(token, (item,)))
    return {"proposal": str(output.relative_to(root)), **record}


def check_result(root: Path, job: dict, spec: dict) -> None:
    token = job["token"]
    output = output_path(root, token)
    require(
        "execution" in job and output.is_file() and output.stat().st_size <= 2097152,
        "resultado isolado ausente",
    )
    proposal = json.loads(output.read_text(encoding="utf-8"))
    validate_output(spec, proposal)
    log = root / ".harness/evidence-gate/logs" / token / (spec["criterion"] + ".log")
    require(
        json.loads(log.read_text(encoding="utf-8"))
        == {
            "output": digest(proposal),
            "execution": job["execution"],
            "spec": digest(spec),
        },
        "proposta diverge da prova",
    )
