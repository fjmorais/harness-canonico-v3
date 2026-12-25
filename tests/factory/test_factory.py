from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from config.evidence_gate.collect import collect_criterion
from config.factory.contracts import compile_plan
from config.factory.identity import encode
from config.factory.store import request

ROOT = Path(__file__).resolve().parents[2]
INTENT = {
    "goal": "validar exemplo",
    "environment": "local",
    "target": "workspace",
    "effect": "write",
    "scope": "small",
    "risk": "low",
    "si": "A",
    "autonomy": "C",
}
SPEC = {
    "id": "one",
    "seam": "api",
    "lane": "backend",
    "leg": "provar resultado",
    "paths": ["src/x.py"],
    "needs": [],
    "attempts": 2,
    "criterion": "ok",
}
CLAIM = {
    "task": "one",
    "actor": "worker",
    "environment": "local",
    "target": "workspace",
    "effect": "write",
}


@pytest.fixture(scope="session")
def keys(tmp_path_factory):
    folder = tmp_path_factory.mktemp("ephemeral-signers")
    for name in (
        "owner",
        "worker",
        "planner",
        "human",
        "reviewer",
        "supervisor",
        "quality",
        "architecture",
        "security",
    ):
        subprocess.run(
            [
                "/usr/bin/ssh-keygen",
                "-q",
                "-t",
                "ed25519",
                "-f",
                str(folder / name),
                "-N",
                "",
            ],
            check=True,
        )
    return folder


@pytest.fixture
def project(tmp_path, keys):
    (tmp_path / ".harness").mkdir()
    shutil.copy(
        ROOT / "config/factory/default-policy.json",
        tmp_path / ".harness/factory-policy.json",
    )
    trust = {
        p.stem: {
            "role": "human" if p.stem in ("owner", "reviewer") else p.stem,
            "key": " ".join(p.read_text().split()[:2]),
        }
        for p in keys.glob("*.pub")
    }
    (tmp_path / ".harness/factory-trust.json").write_text(json.dumps(trust))
    (tmp_path / "test-keys").symlink_to(keys)
    return tmp_path


def call(root, action, data=None, yes=True):
    data = data or {}
    if action == "claim":
        data = {**data, "issued_at": int(time.time())}
    if action in ("propose", "inspect", "next", "history", "audit", "compile"):
        return request(root, "trial", action, data)
    actor = data.get("actor", "owner" if action == "replan" else "planner")
    msg = request(root, "trial", action, data, actor=actor, challenge=True)
    signatures = [sign(root, name, msg) for name in msg["signers"]] if yes else []
    return request(root, "trial", action, data, actor=actor, signatures=signatures)


def sign(root, name, msg):
    return subprocess.run(
        [
            "/usr/bin/ssh-keygen",
            "-Y",
            "sign",
            "-n",
            "harness-v3",
            "-f",
            str(root / "test-keys" / name),
        ],
        input=encode(msg),
        capture_output=True,
        check=True,
    ).stdout.decode()


def start(root, mode="C", route="vibe"):
    call(root, "propose", {**INTENT, "autonomy": mode})
    call(root, "confirm", {"route": route, "actor": "owner"})


@pytest.mark.parametrize("field", list(INTENT))
def test_required(project, field):
    with pytest.raises(ValueError):
        call(project, "propose", {k: v for k, v in INTENT.items() if k != field})


@pytest.mark.parametrize("mode", list("ABCD"))
@pytest.mark.parametrize("effect", ["write", "delete"])
def test_production(project, mode, effect):
    p = project / ".harness/factory-policy.json"
    p.write_text(
        json.dumps(
            {
                "targets": {"prod": "production"},
                "max_mode": "C",
                "acceptance": "supervisor",
            }
        )
    )
    with pytest.raises(ValueError):
        call(project, "propose", {**INTENT, "target": "prod"})
    decision = call(
        project,
        "propose",
        {
            **INTENT,
            "target": "prod",
            "environment": "production",
            "effect": effect,
            "autonomy": mode,
        },
    )["decision"]
    assert decision["external_only"] and decision["acceptance"] == "human"
    call(project, "confirm", {"route": "vibe", "actor": "owner"})
    seal = call(project, "plan", {"tasks": [SPEC]})["digest"]
    if mode != "C":
        call(project, "approve", {"actor": "owner", "digest": seal})
        call(project, "authorize", {"actor": "owner", "digest": seal, "task": "one"})
    assert call(project, "next")["next"]["action"] == "human_production_handoff"
    with pytest.raises(ValueError):
        call(
            project,
            "claim",
            {**CLAIM, "target": "prod", "environment": "production", "effect": effect},
        )


def test_supervised(project):
    start(project, "B", "mesh")
    with pytest.raises(ValueError):
        call(project, "plan", {"tasks": [SPEC]})
    for stage in ("requirements", "design", "review"):
        (project / stage).write_text(stage)
        call(project, "record", {"stage": stage, "path": stage})
    seal = call(project, "plan", {"tasks": [SPEC]})["digest"]
    with pytest.raises(ValueError):
        call(project, "claim", CLAIM)
    with pytest.raises(ValueError):
        call(project, "approve", {"actor": "owner", "digest": seal}, False)
    call(project, "approve", {"actor": "owner", "digest": seal})
    with pytest.raises(ValueError):
        call(project, "authorize", {"actor": "owner", "task": "one", "digest": "stale"})
    call(project, "authorize", {"actor": "owner", "task": "one", "digest": seal})
    with pytest.raises(ValueError):
        call(project, "claim", {**CLAIM, "effect": "read"})
    (project / "design").write_text("changed")
    with pytest.raises(ValueError):
        call(project, "claim", CLAIM)


@pytest.mark.parametrize(
    "tasks",
    [
        [SPEC, SPEC],
        [SPEC, {**SPEC, "id": "two", "paths": ["SRC/x.py"]}],
        [{**SPEC, "needs": ["other"]}],
        [{**SPEC, "needs": ["one"]}],
        [{**SPEC, "paths": ["../bad"]}],
        [{**SPEC, "paths": [".harness/factory-policy.json"]}],
    ],
)
def test_bad_plan(project, tasks):
    with pytest.raises(ValueError):
        compile_plan(project, tasks, "write")


def test_concurrency(project, monkeypatch):
    start(project)
    call(project, "plan", {"tasks": [SPEC, {**SPEC, "id": "two", "needs": ["one"]}]})

    def worker(_):
        try:
            return call(project, "claim", CLAIM)["contract"]
        except ValueError:
            return None

    with ThreadPoolExecutor(max_workers=2) as pool:
        contracts = list(filter(None, pool.map(worker, range(2))))
    assert len(contracts) == 1
    old = contracts[0]
    monkeypatch.setattr("config.factory.store.time.time", lambda: old["expires"])
    fresh = call(project, "claim", CLAIM)["contract"]
    assert old["token"] != fresh["token"]
    with pytest.raises(ValueError):
        call(
            project, "submit", {"actor": "worker", "task": "one", "token": old["token"]}
        )
    monkeypatch.setattr("config.factory.store.time.time", lambda: fresh["expires"])
    assert call(project, "next")["next"]["parked"] == ["one"]


@pytest.mark.parametrize("acceptance", ["human", "supervisor", "panel"])
def test_full_round(project, acceptance):
    p = project / ".harness/factory-policy.json"
    p.write_text(json.dumps({**json.loads(p.read_text()), "acceptance": acceptance}))
    start(project)
    call(project, "plan", {"tasks": [SPEC]})
    token = call(project, "claim", CLAIM)["contract"]["token"]
    submit = {"task": "one", "actor": "worker", "token": token}
    with pytest.raises(ValueError):
        call(project, "submit", submit)
    proof = collect_criterion(
        root=project / ".harness/evidence-gate",
        task_id=token,
        criterion_id="ok",
        command="echo passed",
        test_paths=("tests/test.py",),
        cwd=project,
    )
    assert call(project, "submit", submit)["next"]["action"] == "accept"
    log = call(project, "inspect")["state"]["jobs"]["one"]["evidence"]
    roles = (
        ["quality", "architecture", "security"]
        if acceptance == "panel"
        else [acceptance]
    )
    for role in roles:
        vote = {"task": "one", "actor": "worker", "role": role, "evidence": log}
        with pytest.raises(ValueError):
            call(project, "accept", vote)
        result = call(project, "accept", {**vote, "actor": role})
    assert result["next"]["action"] == "settled"
    proof.log_path.write_text("modified")
    with pytest.raises(ValueError):
        call(project, "next")


@pytest.mark.parametrize("existing", [False, True])
def test_install(tmp_path, existing):
    if existing:
        preserved = tmp_path / ".cursor/projetos/antigo/STATUS.md"
        preserved.parent.mkdir(parents=True)
        preserved.write_text("original")
        for file in [
            "config/app.py",
            "docs/app.md",
            "AGENTS.md",
            ".github/copilot-instructions.md",
        ]:
            path = tmp_path / file
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text("custom")
    launcher = str(ROOT / "install-harness")
    install = [launcher, str(tmp_path), "--canonical", str(ROOT), "--yes"]
    preview = subprocess.run(
        [*install, "--json", "--dry-run"],
        check=True,
        cwd=tmp_path,
        capture_output=True,
        text=True,
        input="",
    )
    assert "factory-policy.json" in preview.stdout
    assert isinstance(json.loads(preview.stdout), dict)
    assert not (tmp_path / ".harness/factory-policy.json").exists()

    def cli(action, data):
        return subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "config.factory",
                action,
                "trial",
                json.dumps(data),
            ],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            input="",
            check=False,
        )

    subprocess.run(
        [launcher, "--yes"],
        input=f"{2 if existing else 1}\n{tmp_path}\n",
        cwd=tmp_path,
        text=True,
        capture_output=True,
        check=True,
    )
    for file in [
        ".agents/skills/harness-v3/SKILL.md",
        ".claude/commands/intencao.md",
        ".cursor/commands/intencao.md",
        "docs/harness-v3.md",
    ]:
        assert (tmp_path / file).is_file()
    prop = cli("propose", INTENT)
    assert prop.returncode == 0, prop.stderr + prop.stdout
    assert cli("confirm", {"route": "dev", "actor": "owner"}).returncode == 2
    subprocess.run(install, check=True, capture_output=True)
    assert json.loads(cli("next", {}).stdout)["next"]["action"] == "confirm"
    for name in ["AGENTS.md", ".github/copilot-instructions.md"]:
        content = (tmp_path / name).read_text()
        assert content == "custom" if existing else "config.factory" in content
    if existing:
        assert (tmp_path / "config/app.py").read_text() == "custom"
        assert preserved.read_text() == "original"


@pytest.mark.parametrize(
    ("risk", "scope", "mode", "route"),
    [
        ("low", "small", "C", "vibe"),
        ("low", "task", "C", "dev"),
        ("medium", "project", "B", "sdd"),
        ("high", "cross", "A", "mesh"),
    ],
)
def test_adaptive(project, risk, scope, mode, route):
    decision = call(
        project, "propose", {**INTENT, "autonomy": "D", "risk": risk, "scope": scope}
    )["decision"]
    assert (decision["effective"], decision["recommended"]) == (mode, route)


def test_missing_policy_and_project_limit(tmp_path):
    with pytest.raises(ValueError):
        call(tmp_path, "propose", INTENT)
    p = tmp_path / ".harness/factory-policy.json"
    p.write_text(
        json.dumps(
            {"targets": {"workspace": "local"}, "max_mode": "B", "acceptance": "human"}
        )
    )
    assert call(tmp_path, "propose", INTENT)["decision"]["effective"] == "B"
    p.write_text(
        json.dumps(
            {
                "targets": {"workspace": "production"},
                "max_mode": "B",
                "acceptance": "human",
            }
        )
    )
    with pytest.raises(ValueError):
        call(tmp_path, "next")


def test_replan_revokes_authorization(project):
    start(project, "B")
    plan = {"tasks": [SPEC]}
    first = call(project, "plan", plan)["digest"]
    call(project, "approve", {"actor": "owner", "digest": first})
    second = call(project, "replan", plan)["digest"]
    assert first != second
    with pytest.raises(ValueError):
        call(project, "approve", {"actor": "owner", "digest": first})


def test_mesh_forks_and_joins(project):
    start(project, "B", "mesh")
    for stage in ("requirements", "design", "review"):
        (project / stage).write_text(stage)
        call(project, "record", {"stage": stage, "path": stage})
    tasks = [
        SPEC,
        {**SPEC, "id": "two", "paths": ["src/y.py"], "lane": "client", "seam": "ui"},
        {**SPEC, "id": "join", "needs": ["one", "two"]},
    ]
    seal = call(project, "plan", {"tasks": tasks})["digest"]
    call(project, "approve", {"actor": "owner", "digest": seal})
    for task in tasks:
        call(
            project, "authorize", {"actor": "owner", "digest": seal, "task": task["id"]}
        )
    assert call(project, "next")["next"]["ready"] == ["one", "two"]
    with pytest.raises(ValueError):
        call(project, "claim", {**CLAIM, "task": "join"})
    contracts = [
        call(project, "claim", {**CLAIM, "task": key})["contract"]
        for key in ("one", "two")
    ]
    for contract in contracts:
        key = contract["spec"]["id"]
        token = contract["token"]
        collect_criterion(
            root=project / ".harness/evidence-gate",
            task_id=token,
            criterion_id="ok",
            command="echo passed",
            test_paths=("tests/test.py",),
            cwd=project,
        )
        call(project, "submit", {"task": key, "actor": "worker", "token": token})
        evidence = call(project, "inspect")["state"]["jobs"][key]["evidence"]
        call(
            project,
            "accept",
            {"task": key, "actor": "reviewer", "role": "human", "evidence": evidence},
        )
    assert call(project, "next")["next"]["ready"] == ["join"]


def test_signed_isolation(project):
    start(project, "B")
    spec = {
        **SPEC,
        "runtime": {
            "provider": "local",
            "inputs": [],
            "workspace": "snapshot",
            "check": ["/usr/bin/grep", "-q", "passed", "src/x.py"],
        },
    }
    seal = call(project, "plan", {"tasks": [spec]})["digest"]
    call(project, "approve", {"actor": "owner", "digest": seal})
    call(project, "authorize", {"actor": "owner", "digest": seal, "task": "one"})
    token = call(project, "claim", CLAIM)["contract"]["token"]
    payload = {"task": "one", "actor": "worker", "token": token}
    proposed = call(
        project,
        "execute",
        {**payload, "proposal": {"files": {"src/x.py": "# passed\n"}}},
    )
    assert not (project / "src/x.py").exists()
    output = project / proposed["proposal"]
    assert output.exists()
    call(project, "submit", payload)
    proof = call(project, "inspect")["state"]["jobs"]["one"]["evidence"]
    assert (
        call(
            project,
            "accept",
            {"role": "human", "actor": "reviewer", "evidence": proof, "task": "one"},
        )["next"]["action"]
        == "settled"
    )
    assert call(project, "audit")["verified"] == 8
    output.write_text('{"files":{"src/x.py":"alterado"}}')
    with pytest.raises(ValueError):
        call(project, "next")


def test_sandbox_denies_outside_file(tmp_path):
    from config.factory.isolation import check

    space = tmp_path / "scope"
    space.mkdir()
    (space / "inside").write_text("marker")
    outside = tmp_path / "outside"
    outside.write_text("marker")
    check(space, ["/usr/bin/grep", "-q", "marker", "inside"])
    with pytest.raises(ValueError):
        check(space, ["/usr/bin/grep", "-q", "marker", str(outside)])


def test_signatures_bound_to_actor_plan_and_state(project):
    call(project, "propose", INTENT)
    data = {"actor": "owner", "route": "vibe"}
    msg = request(project, "trial", "confirm", data, challenge=True)
    signed = sign(project, "owner", msg)
    for payload, key in (
        (data, sign(project, "worker", msg)),
        ({**data, "route": "mesh"}, signed),
    ):
        with pytest.raises(ValueError, match="assinatura"):
            request(project, "trial", "confirm", payload, signatures=[key])
    assert call(project, "next")["next"]["action"] == "confirm"
    request(project, "trial", "confirm", data, signatures=[signed])
    with pytest.raises(ValueError):
        request(project, "trial", "confirm", data, signatures=[signed])
    file = project / ".harness/factory-trust.json"
    users = json.loads(file.read_text())
    users["alias"] = users["worker"]
    file.write_text(json.dumps(users))
    with pytest.raises(ValueError, match="compartilhada"):
        call(project, "plan", {"tasks": [SPEC]})


def test_assisted_requires_two_keys(project):
    start(project, "A")
    seal = call(project, "plan", {"tasks": [SPEC]})["digest"]
    call(project, "approve", {"actor": "owner", "digest": seal})
    call(project, "authorize", {"actor": "owner", "digest": seal, "task": "one"})
    data = {**CLAIM, "issued_at": int(time.time())}
    with pytest.raises(ValueError, match="coassinatura"):
        request(project, "trial", "claim", data, challenge=True)
    msg = request(project, "trial", "claim", data, cosigner="owner", challenge=True)
    sigs = [sign(project, name, msg) for name in msg["signers"]]
    assert (
        request(project, "trial", "claim", data, cosigner="owner", signatures=sigs)[
            "contract"
        ]["token"]
        == msg["token"]
    )


def test_production_handoff_is_not_dispatch(project):
    p = project / ".harness/factory-policy.json"
    p.write_text(
        json.dumps(
            {"targets": {"live": "production"}, "max_mode": "C", "acceptance": "human"}
        )
    )
    call(project, "propose", {**INTENT, "target": "live", "environment": "production"})
    call(project, "confirm", {"actor": "owner", "route": "vibe"})
    seal = call(project, "plan", {"tasks": [SPEC]})["digest"]
    data = {
        "actor": "owner",
        "operation": "write",
        "resource": "table-1",
        "ticket": "chg-1",
        "digest": seal,
    }
    result = call(project, "handoff", data)
    assert result["dispatch_authorized"] is False and result["next"]["ready"] == []
    with pytest.raises(ValueError):
        call(project, "handoff", data)


def test_observed_environment_and_compile(project, monkeypatch):
    start(project)
    leg = {k: v for k, v in SPEC.items() if k not in ("lane", "seam")}
    recipe = {
        "seams": [
            {
                "id": "svc",
                "lane": "data",
                "legs": [leg, {**leg, "id": "two", "needs": ["one"]}],
            }
        ]
    }
    compiled = call(project, "compile", recipe)
    assert (
        compiled["waves"] == [["one"], ["two"]] and not compiled["dispatch_authorized"]
    )
    call(project, "plan", compiled["plan"])
    monkeypatch.setenv("HARNESS_RUNTIME_ENVIRONMENT", "production")
    with pytest.raises(ValueError, match="divergente"):
        call(project, "claim", CLAIM)


@pytest.mark.parametrize("provider", ["codex", "claude", "cursor", "hermes", "copilot"])
def test_provider_transport_without_live_credentials(provider, monkeypatch):
    from config.factory import adapters

    invocations = []

    def docker(argv, **kwargs):
        invocations.append(argv)
        assert (
            "--read-only" in argv
            and "--pull=never" in argv
            and "--network=none" in argv
        )
        assert not kwargs.get("shell")
        output = (
            adapters.CLIENTS[provider][1] if argv[-1] == "--help" else '{"files":{}}'
        )
        return subprocess.CompletedProcess(argv, 0, output, "")

    monkeypatch.setattr(adapters.shutil, "which", lambda _: "/usr/bin/docker")
    monkeypatch.setattr(adapters, "container", docker)
    assert adapters.invoke(
        provider,
        {"image": "client@sha256:" + "1" * 64, "network": "none"},
        {"leg": "demo"},
    ) == {"files": {}}
    assert len(invocations) == 2
    assert not adapters.identify("cursor", "Grok Build TUI")


def test_existing_setup_preserved_and_signed_cli(project, tmp_path):
    child = tmp_path / "v2"
    child.mkdir()
    (child / "config").mkdir()
    (child / "config/domain.py").write_text("CUSTOM=True")
    install = [
        str(ROOT / "install-harness"),
        str(child),
        "--yes",
        "--factory-setup",
        str(project / ".harness"),
    ]
    subprocess.run(install, check=True, capture_output=True)
    trust = child / ".harness/factory-trust.json"
    assert trust.read_bytes() == (project / ".harness/factory-trust.json").read_bytes()

    def cli(*args):
        return subprocess.run(
            [sys.executable, "-B", "-m", "config.factory", *args],
            cwd=child,
            capture_output=True,
            check=True,
        ).stdout

    assert json.loads(cli("doctor"))["configured"]
    cli("propose", "new", json.dumps(INTENT))
    args = ["confirm", "new", json.dumps({"actor": "owner", "route": "vibe"})]
    message = json.loads(cli(*args, "--challenge"))
    signature = project / "confirm.sig"
    signature.write_text(sign(project, "owner", message))
    cli(*args, "--signature", str(signature))
    (project / ".harness/factory-trust.json").write_text("{}")
    subprocess.run(install, check=True, capture_output=True)
    assert json.loads(cli("audit", "new"))["verified"] == 1
    assert (child / "config/domain.py").read_text() == "CUSTOM=True"


def test_sensitive_egress_and_secret_files(project):
    from config.factory.isolation import snapshot

    (project / ".env").write_text("fixture")
    with pytest.raises(ValueError, match="credenciais"):
        snapshot(project, [".env"])
    image = "example/worker@sha256:" + "a" * 64
    (project / ".harness/factory-providers.json").write_text(
        json.dumps({"hermes": {"image": image, "network": "harness-v3-egress"}})
    )
    call(project, "propose", {**INTENT, "si": "C"})
    call(project, "confirm", {"actor": "owner", "route": "vibe"})
    runtime = {
        "provider": "hermes",
        "inputs": [],
        "workspace": "snapshot",
        "check": ["/usr/bin/test", "-f", "src/x.py"],
    }
    call(project, "plan", {"tasks": [{**SPEC, "runtime": runtime}]})
    token = call(project, "claim", CLAIM)["contract"]["token"]
    data = {"task": "one", "actor": "worker", "token": token, "proposal": None}
    with pytest.raises(ValueError, match="coassinatura"):
        request(project, "trial", "execute", data, challenge=True)
    msg = request(project, "trial", "execute", data, cosigner="owner", challenge=True)
    assert msg["signers"] == ["worker", "owner"]
    assert msg["bindings"]["one"]["provider"]["image"] == image


def test_receipt_tampering(project):
    import sqlite3
    from contextlib import closing

    start(project)
    with closing(sqlite3.connect(project / ".harness/factory/state.sqlite3")) as con:
        con.execute("UPDATE receipts SET signatures='[]'")
        con.commit()
    with pytest.raises(ValueError, match="assinatura"):
        call(project, "audit")


def test_upgrade_v2_manifest_without_replacing_history(tmp_path):
    original = {
        ".claude/projetos/legacy/STATUS.md": "in progress",
        ".cursor/projetos/legacy/STATUS.md": "cursor progress",
        "config/domain.py": "custom=True",
        ".harness/memory/sessions.jsonl": "{}\n",
        "AGENTS.md": "instruções próprias",
        ".github/copilot-instructions.md": "regras do time",
    }
    for name, value in original.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value)
    file = tmp_path / ".claude/harness-manifest.json"
    file.write_text(
        json.dumps(
            {
                "layout_version": 1,
                "artefacts": {
                    "config": {"customized": True},
                    "AGENTS.md": {"customized": True},
                },
            }
        )
    )
    script = [
        str(ROOT / "install-harness"),
        str(tmp_path),
        "--yes",
        "--category-preset",
        "core_only",
    ]
    preview = subprocess.run(
        [*script, "--json", "--dry-run"], check=True, text=True, capture_output=True
    )
    assert json.loads(preview.stdout)["mode"] == "ATUALIZACAO"
    subprocess.run(script, check=True, capture_output=True)
    assert all(
        (tmp_path / name).read_text() == value for name, value in original.items()
    )
    for name in (
        "identity.py",
        "runner.py",
        "isolation.py",
        "environment.py",
        "adapters.py",
    ):
        assert (tmp_path / "config/factory" / name).is_file()
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "config.factory", "doctor"],
        cwd=tmp_path,
        text=True,
        capture_output=True,
        check=False,
    )
    assert proc.returncode == 1
    issues = json.loads(proc.stdout)["issues"]
    assert any("AGENTS.md" in issue for issue in issues)
    assert any("copilot-instructions.md" in issue for issue in issues)


def test_audit_after_rotation(project, monkeypatch, tmp_path):
    from config.factory import admin

    start(project, "B")
    key = tmp_path / "replacement"
    subprocess.run(
        ["/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-f", str(key), "-N", ""],
        check=True,
    )
    monkeypatch.chdir(project)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "admin",
            "rotate",
            "--actor",
            "owner",
            "--new-actor",
            "replacement",
            "--public-key",
            str(key.with_suffix(".pub")),
        ],
    )
    assert admin.main() == 0
    assert call(project, "audit")["verified"] == 1
    with pytest.raises(ValueError, match="cadastro mudou"):
        call(project, "plan", {"tasks": [SPEC]})
    assert "owner" in admin.revoked(project)


def test_priorities(project):
    from config.factory.engine import next_step

    plan = compile_plan(
        project,
        [SPEC, {**SPEC, "id": "two", "priority": 8, "paths": ["src/y.py"]}],
        "write",
    )
    s = {
        "route": "vibe",
        "artifacts": {},
        "plan": plan,
        "approved": True,
        "authorized": list(plan),
        "jobs": {k: {"round": 0} for k in plan},
        "decision": {"external_only": False},
    }
    assert next_step(s, 0)["ready"] == ["two", "one"]
    with pytest.raises(ValueError, match="prioridade"):
        compile_plan(project, [{**SPEC, "priority": 10}], "write")
