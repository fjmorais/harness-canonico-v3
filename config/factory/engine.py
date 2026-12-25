"""Máquina de estados. Só entrega contratos, nunca credenciais ou comandos de shell."""

from __future__ import annotations

from pathlib import Path

from config.evidence_gate.check import check_task
from config.evidence_gate.manifest import load_task_manifest, manifest_path

from .contracts import (
    ROUTES,
    compile_plan,
    digest,
    fields,
    ident,
    proof,
    recommend,
    require,
)
from .environment import detect
from .runner import binding, check_result


def evidence(root: Path, token: str, criterion: str) -> str:
    folder = root / ".harness/evidence-gate"
    manifest = manifest_path(folder, token)
    require(
        manifest.resolve() == manifest
        and manifest.is_file()
        and manifest.stat().st_size <= 2097152,
        "manifesto ausente ou inválido",
    )
    report = check_task(root=folder, task_id=token)
    require(report.ok, "evidence-gate recusou a prova")
    item = load_task_manifest(folder, token).criterion(criterion)
    require(
        not item.waiver_human and item.test_paths and item.exit_code == 0,
        "critério sem teste verde",
    )
    log = folder / "logs" / token / f"{criterion}.log"
    require(
        item.log_path == f"logs/{token}/{criterion}.log"
        and log.resolve() == log
        and log.stat().st_size,
        "log inválido",
    )
    return digest([manifest_path(folder, token).read_text(), log.read_bytes().hex()])


def next_step(s: dict, now: int) -> dict:
    if not s.get("route"):
        return {"action": "confirm"}
    for stage in ROUTES[s["route"]]:
        if stage not in s["artifacts"]:
            return {"action": "record", "stage": stage}
    if not s.get("plan"):
        return {"action": "plan"}
    if not s["approved"]:
        return {"action": "approve"}
    pending = [k for k in s["plan"] if k not in s["authorized"]]
    if pending:
        return {"action": "authorize", "tasks": pending}
    if s["decision"]["external_only"]:
        if "handoff" in s:
            return {"action": "external_only", "ready": []}
        return {"action": "human_production_handoff", "ready": []}
    ready, running, review, parked = [], [], [], []
    for key, task in s["plan"].items():
        job = s["jobs"][key]
        if job.get("accepted"):
            continue
        if job.get("evidence"):
            review.append(key)
        elif job.get("expires", 0) > now:
            running.append(key)
        elif job["round"] >= task["attempts"]:
            parked.append(key)
        elif all(s["jobs"][k].get("accepted") for k in task["needs"]):
            ready.append(key)
    ready.sort(key=lambda key: -s["plan"][key].get("priority", 0))
    action = (
        "claim"
        if ready
        else "accept"
        if review
        else "wait"
        if running
        else "replan"
        if parked and not any(j.get("accepted") for j in s["jobs"].values())
        else "new_intent"
        if parked
        else "settled"
    )
    return {
        "action": action,
        "ready": ready,
        "running": running,
        "review": review,
        "parked": parked,
    }


def check_state(root: Path, s: dict, policy: dict) -> None:
    require(digest(policy) == s["policy"], "política alterada, abra nova intenção")
    require(recommend(s["intent"], policy) == s["decision"], "decisão obsoleta")
    for name, checksum in s["artifacts"].values():
        require(
            proof(root, name) == checksum,
            "artefato de fase alterado, abra nova intenção",
        )
    if "plan" in s:
        require(
            "bindings" in s, "plano legado. Consulte history e abra uma nova intenção"
        )
        require(
            digest(
                [
                    s["intent"],
                    s["route"],
                    s["artifacts"],
                    s["plan"],
                    s["revision"],
                    s["bindings"],
                ]
            )
            == s["seal"],
            "plano alterado",
        )
        for key, job in s["jobs"].items():
            if job.get("evidence"):
                if "runtime" in s["plan"][key]:
                    check_result(root, job, s["plan"][key])
                require(
                    evidence(root, job["token"], s["plan"][key]["criterion"])
                    == job["evidence"],
                    "prova alterada",
                )


def transition(
    root: Path,
    s: dict,
    policy: dict,
    action: str,
    data: dict,
    now: int,
    approvals: list[dict],
) -> dict:
    if action == "propose":
        require(not s, "iniciativa existente")
        s.update(
            intent=data,
            policy=digest(policy),
            decision=recommend(data, policy),
            artifacts={},
            revision=0,
        )
        detect(data)
        return {}
    require(s, "iniciativa ausente")
    check_state(root, s, policy)
    intent, decision = s["intent"], s["decision"]
    mode = decision["effective"]
    step = next_step(s, now)
    if action == "next":
        fields(data, "")
        return {}
    if action == "inspect":
        fields(data, "")
        return {"state": s}

    def approve(subject: dict) -> None:
        approvals.append(subject)

    if action == "confirm":
        fields(data, "route actor")
        require(
            step["action"] == action and data["route"] in ROUTES,
            "rota inválida ou já confirmada",
        )
        ident(data["actor"])
        approve(data)
        s.update(route=data["route"], owner=data["actor"])
        return {}
    require(s.get("route"), "confirme a intenção primeiro")
    if action == "record":
        fields(data, "stage path")
        require(
            step.get("stage") == data["stage"] and step["action"] == "record",
            "fase fora de ordem",
        )
        checksum = proof(root, data["path"])
        require(
            all(checksum != h for _, h in s["artifacts"].values()),
            "fase exige artefato próprio",
        )
        if mode == "A":
            approve({**data, "digest": checksum})
        s["artifacts"][data["stage"]] = [data["path"], checksum]
        return {}
    if action in ("plan", "replan"):
        fields(data, "tasks")
        if action == "replan":
            require(
                "jobs" in s
                and step["action"] not in ("settled", "external_only")
                and not step.get("running"),
                "replanejamento indisponível",
            )
            require(
                not any(
                    j.get("accepted") or j.get("evidence") for j in s["jobs"].values()
                ),
                "preserve entregas já submetidas, abra intenção para o restante",
            )
            approve({"old": s["seal"], "new": data})
        else:
            require(step["action"] == "plan", "plano fora de fase")
        plan = compile_plan(root, data["tasks"], intent["effect"])
        s["revision"] += 1
        s["bindings"] = {k: binding(root, t) for k, t in plan.items() if "runtime" in t}
        seal = digest(
            [intent, s["route"], s["artifacts"], plan, s["revision"], s["bindings"]]
        )
        auto = mode == "C"
        s.update(
            plan=plan,
            seal=seal,
            approved="policy" if auto else None,
            authorized={k: "policy" for k in plan} if auto else {},
            jobs={k: {"round": 0, "votes": {}, "workers": []} for k in plan},
        )
        return {"schema": "HarnessTaskPlan/v1", "digest": seal}
    require("plan" in s, "plano ausente")
    if action in ("approve", "authorize"):
        fields(data, "actor digest" + (" task" if action == "authorize" else ""))
        require(
            step["action"] == action and data["digest"] == s["seal"],
            "aprovação fora de fase ou obsoleta",
        )
        actor = ident(data["actor"])
        if action == "approve":
            approve({"actor": actor, "plan": s["plan"]})
            s["approved"] = actor
        else:
            key = ident(data["task"])
            require(key in step["tasks"], "tarefa já autorizada ou desconhecida")
            approve({"actor": actor, "task": s["plan"][key]})
            s["authorized"][key] = actor
        return {}
    require(
        s["approved"] and len(s["authorized"]) == len(s["plan"]), "faltam autorizações"
    )
    if action == "handoff":
        fields(data, "actor digest operation resource ticket")
        require(
            step["action"] == "human_production_handoff"
            and data["digest"] == s["seal"],
            "encaminhamento indisponível ou revisão obsoleta",
        )
        require(data["operation"] == intent["effect"], "efeito divergente")
        for k in ("resource", "ticket", "actor"):
            ident(data[k])
        approve(data)
        s["handoff"] = data
        return {"dispatch_authorized": False}
    key, actor = ident(data["task"]), ident(data["actor"])
    job, spec = s["jobs"][key], s["plan"][key]
    if action == "claim":
        fields(data, "task actor environment target effect issued_at")
        require(
            type(data["issued_at"]) is int and now - 120 <= data["issued_at"] <= now,
            "hora de reserva fora da janela de 120 segundos",
        )
        require(key in step.get("ready", []), "tarefa indisponível para despacho")
        require(
            all(data[k] == intent[k] for k in ("environment", "target", "effect")),
            "destino ou efeito divergente",
        )
        require(not decision["external_only"], "produção exige ação humana externa")
        detect(intent, dispatch=True)
        compile_plan(root, list(s["plan"].values()), intent["effect"])
        if mode == "A":
            approve(data)
        token = "r" + digest([s["run_id"], s["seal"], key, job["round"], data])[:32]
        job.update(
            token=token,
            worker=actor,
            expires=data["issued_at"] + 900,
            round=job["round"] + 1,
        )
        job.pop("execution", None)
        job["workers"].append(actor)
        return {
            "contract": {
                "schema": "HarnessTaskSpec/v1",
                "intent": intent,
                "spec": spec,
                "digest": s["seal"],
                "token": token,
                "expires": job["expires"],
                "round": job["round"],
            }
        }
    if action in ("execute", "release"):
        fields(
            data,
            "task actor token proposal" if action == "execute" else "task actor token",
        )
        require(
            key in step.get("running", [])
            and actor == job["worker"]
            and data["token"] == job["token"],
            "reserva inválida",
        )
        if action == "release":
            job["expires"] = 0
            return {}
        require(
            "runtime" in spec and "execution" not in job,
            "contrato sem runtime ou execução repetida",
        )
        require(
            intent["environment"] != "production" and intent["effect"] != "delete",
            "operação fora do executor",
        )
        detect(intent, dispatch=True)
        require(
            binding(root, spec) == s["bindings"][key], "entrada alterada desde o plano"
        )
        job["execution"] = digest(data)
        return {}
    if action == "submit":
        fields(data, "task actor token")
        require(
            key in step.get("running", [])
            and actor == job["worker"]
            and data["token"] == job["token"],
            "reserva inválida ou vencida",
        )
        if "runtime" in spec:
            check_result(root, job, spec)
        job["evidence"] = evidence(root, job["token"], spec["criterion"])
        job["expires"] = 0
        return {}
    if action in ("accept", "reject"):
        fields(data, "task actor role evidence")
        require(
            key in step.get("review", []) and job["evidence"] == data["evidence"],
            "prova não está em revisão",
        )
        require(
            actor not in job["workers"] and actor not in job["votes"].values(),
            "revisor deve ser independente",
        )
        roles = {
            "human": ["human"],
            "supervisor": ["supervisor"],
            "panel": ["quality", "security", "architecture"],
        }[decision["acceptance"]]
        role = data["role"]
        require(
            role in roles and role not in job["votes"], "papel inválido ou repetido"
        )
        if role == "human":
            approve({**data, "spec": spec, "proof_id": job["token"]})
        if action == "reject":
            job.pop("evidence")
            job["votes"] = {}
        else:
            job["votes"][role] = actor
            job["accepted"] = len(job["votes"]) == len(roles)
        return {}
    raise ValueError("ação inválida")
