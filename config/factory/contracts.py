"""Contratos e decisões puras da fábrica."""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from graphlib import TopologicalSorter
from pathlib import Path

ROUTES = {
    "vibe": (),
    "dev": ("brief",),
    "sdd": ("requirements", "design"),
    "mesh": ("requirements", "design", "review"),
}
MODES = ("A", "B", "C")
ENVIRONMENTS = ("local", "development", "test", "staging", "production")
ACCEPTANCE = ("human", "supervisor", "panel")


def require(ok: object, message: str) -> None:
    if not ok:
        raise ValueError(message)


def ident(value: str) -> str:
    require(
        isinstance(value, str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,62}", value),
        "id inválido",
    )
    return value


def fields(obj: dict, names: str) -> None:
    require(
        isinstance(obj, dict) and set(obj) == set(names.split()),
        f"campos obrigatórios e exclusivos: {names}",
    )


def digest(data: object) -> str:
    return hashlib.sha256(
        json.dumps(data, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


def policy_for(root: Path) -> dict:
    path = root / ".harness/factory-policy.json"
    require(
        path.is_file() and not path.is_symlink(),
        "cadastro de destinos ausente ou inválido",
    )
    policy: dict = json.loads(path.read_text(encoding="utf-8"))
    fields(policy, "targets max_mode acceptance")
    require(
        policy["max_mode"] in MODES and policy["acceptance"] in ACCEPTANCE,
        "política inválida",
    )
    require(isinstance(policy["targets"], dict), "targets inválidos")
    for target, env in policy["targets"].items():
        ident(target)
        require(env in ENVIRONMENTS, "ambiente inválido na política")
    return policy


def recommend(intent: dict, policy: dict) -> dict:
    fields(intent, "goal environment target effect si risk autonomy scope")
    for key, allowed in {
        "environment": ENVIRONMENTS,
        "effect": ("read", "write", "delete"),
        "si": ("A", "B", "C", "D"),
        "risk": ("low", "medium", "high"),
        "autonomy": (*MODES, "D"),
        "scope": ("small", "task", "project", "cross"),
    }.items():
        require(intent[key] in allowed, f"{key} inválido")
    goal = intent["goal"]
    require(isinstance(goal, str) and 0 < len(goal.strip()) <= 500, "objetivo inválido")
    target = ident(intent["target"])
    env = intent["environment"]
    require(
        policy["targets"].get(target) == env, "ambiente diverge do cadastro do destino"
    )
    risk = intent["risk"]
    if (
        env == "production"
        or intent["effect"] == "delete"
        or intent["si"] in ("C", "D")
    ):
        risk = "high"
    mode = intent["autonomy"]
    if mode == "D":
        mode = {"low": "C", "medium": "B", "high": "A"}[risk]
    mode = min(mode, policy["max_mode"])
    route = {"small": "vibe", "task": "dev", "project": "sdd", "cross": "mesh"}[
        intent["scope"]
    ]
    if risk == "high" and route != "mesh":
        route = "sdd"
    elif risk == "medium" and route == "vibe":
        route = "dev"
    acceptance = "human" if mode == "A" or env == "production" else policy["acceptance"]
    if acceptance == "supervisor" and risk == "high":
        acceptance = "panel"
    return {
        "recommended": route,
        "effective": mode,
        "risk": risk,
        "acceptance": acceptance,
        "external_only": env == "production" and intent["effect"] != "read",
    }


def local_path(root: Path, name: str) -> Path:
    require(isinstance(name, str) and name and len(name) <= 500, "caminho inválido")
    require(not re.search(r"[\\:*?\[\]\x00-\x1f]", name), "caminho não literal")
    parts = name.split("/")
    require(
        all(
            p not in ("", ".", "..") and p.casefold() not in (".git", ".harness")
            for p in parts
        ),
        "caminho reservado ou fora do projeto",
    )
    path = root
    for part in parts:
        path /= part
        require(not path.is_symlink(), "link simbólico fora do contrato")
    return path


def proof(root: Path, name: str) -> str:
    path = local_path(root, name)
    require(
        path.is_file() and 0 < path.stat().st_size <= 2097152,
        "artefato ausente, vazio ou grande",
    )
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compile_plan(root: Path, tasks: list, effect: str) -> dict:
    require(
        isinstance(tasks, list) and 1 <= len(tasks) <= 256,
        "plano deve ter de 1 a 256 tarefas",
    )
    plan: dict[str, dict] = {}
    owners: dict[str, str] = {}
    writers: list[tuple[str, str]] = []
    for task in tasks:
        extras = " runtime" if "runtime" in task else ""
        fields(
            task,
            "id seam lane leg paths needs criterion attempts"
            + extras
            + (" priority" if "priority" in task else ""),
        )
        if "priority" in task:
            require(
                type(task["priority"]) is int and 0 <= task["priority"] <= 9,
                "prioridade inválida",
            )
        if "runtime" in task:
            from .adapters import platforms

            runtime = task["runtime"]
            fields(runtime, "provider inputs check workspace")
            require(runtime["workspace"] in ("snapshot", "git"), "workspace inválido")
            require(
                runtime["provider"] == "local"
                or runtime["provider"] in platforms(root),
                "provedor não configurado",
            )
            require(
                isinstance(runtime["inputs"], list)
                and isinstance(runtime["check"], list)
                and runtime["check"],
                "runtime inválido",
            )
            for file in runtime["inputs"]:
                local_path(root, file)
        key = ident(task["id"])
        require(key not in plan, "id de tarefa duplicado")
        seam, lane = ident(task["seam"]), ident(task["lane"])
        require(owners.setdefault(seam, lane) == lane, "fronteira com duas lanes")
        ident(task["criterion"])
        require(
            isinstance(task["leg"], str) and 0 < len(task["leg"].strip()) <= 500,
            "leg inválida",
        )
        require(
            type(task["attempts"]) is int and 1 <= task["attempts"] <= 5,
            "tentativas inválidas",
        )
        needs = task["needs"]
        require(
            isinstance(needs, list) and len({ident(n) for n in needs}) == len(needs),
            "dependências inválidas",
        )
        paths = task["paths"]
        require(
            isinstance(paths, list) and bool(paths) == (effect != "read"),
            "escopo de escrita incompatível",
        )
        for name in paths:
            require(
                not local_path(root, name).is_dir(),
                "especifique arquivos, não diretórios",
            )
            writers.append((unicodedata.normalize("NFC", name).casefold(), key))
        plan[key] = task
    graph = {k: t["needs"] for k, t in plan.items()}
    ancestors: dict[str, set[str]] = {}
    for key in TopologicalSorter(graph).static_order():
        require(key in plan, "dependência desconhecida")
        ancestors[key] = set(graph[key])
        for previous in graph[key]:
            ancestors[key].update(ancestors[previous])
    for index, (path, key) in enumerate(writers):
        for other, peer in writers[:index]:
            if (
                path == other
                or path.startswith(other + "/")
                or other.startswith(path + "/")
            ):
                require(
                    key in ancestors[peer] or peer in ancestors[key],
                    "conflito de escrita sem dependência",
                )
    return plan


def decompose(root: Path, recipe: dict, effect: str) -> dict:
    """Compila uma receita declarativa e devolve as ondas máximas do DAG."""
    fields(recipe, "seams")
    require(isinstance(recipe["seams"], list), "seams deve ser lista")
    tasks = []
    seen = set()
    for seam in recipe["seams"]:
        fields(seam, "id lane legs")
        name = ident(seam["id"])
        require(
            name not in seen and isinstance(seam["legs"], list) and seam["legs"],
            "seam duplicada ou vazia",
        )
        seen.add(name)
        for leg in seam["legs"]:
            fields(
                leg,
                "id leg paths needs criterion attempts"
                + (" runtime" if "runtime" in leg else "")
                + (" priority" if "priority" in leg else ""),
            )
            tasks.append({**leg, "seam": name, "lane": ident(seam["lane"])})
    plan = compile_plan(root, tasks, effect)
    dag = TopologicalSorter({key: task["needs"] for key, task in plan.items()})
    dag.prepare()
    waves = []
    while dag.is_active():
        wave = sorted(dag.get_ready())
        waves.append(wave)
        dag.done(*wave)
    return {
        "plan": {"tasks": tasks},
        "waves": waves,
        "lineage": digest(recipe),
        "dispatch_authorized": False,
    }
