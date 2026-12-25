"""Funções de shell para agentes em worktrees: entrega pela V3 e conferência antes do merge."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from config.factory.identity import encode
from config.factory.store import request

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/v3-orca.sh"
SLUG = "orca"
INTENT = {
    "goal": "entregar pela worktree",
    "environment": "local",
    "target": "workspace",
    "effect": "write",
    "scope": "small",
    "risk": "low",
    "si": "A",
    "autonomy": "C",
}
TASK = {
    "id": "doc",
    "seam": "docs",
    "lane": "writers",
    "leg": "criar guia",
    "paths": ["guia.md"],
    "needs": [],
    "attempts": 2,
    "criterion": "conteudo",
    "runtime": {
        "provider": "local",
        "inputs": [],
        "workspace": "snapshot",
        "check": ["/usr/bin/grep", "-q", "Exemplo", "guia.md"],
    },
}


@pytest.fixture
def coordinator(tmp_path: Path) -> tuple[Path, Path]:
    root = tmp_path / "principal"
    keys = tmp_path / "chaves"
    (root / ".harness").mkdir(parents=True)
    keys.mkdir()
    shutil.copy(
        ROOT / "config/factory/default-policy.json",
        root / ".harness/factory-policy.json",
    )
    roles = {
        "owner": "human",
        "planner": "planner",
        "worker": "worker",
        "reviewer": "human",
    }
    trust = {}
    for name, role in roles.items():
        subprocess.run(
            [
                "/usr/bin/ssh-keygen",
                "-q",
                "-t",
                "ed25519",
                "-N",
                "",
                "-f",
                str(keys / name),
            ],
            check=True,
        )
        trust[name] = {
            "role": role,
            "key": " ".join((keys / f"{name}.pub").read_text().split()[:2]),
        }
    (root / ".harness/factory-trust.json").write_text(json.dumps(trust))
    return root, keys


def signed(root: Path, keys: Path, action: str, data: dict, actor: str) -> dict:
    msg = request(root, SLUG, action, data, actor=actor, challenge=True)
    signatures = [
        subprocess.run(
            [
                "/usr/bin/ssh-keygen",
                "-Y",
                "sign",
                "-n",
                "harness-v3",
                "-f",
                str(keys / name),
            ],
            input=encode(msg),
            capture_output=True,
            check=True,
        ).stdout.decode()
        for name in msg["signers"]
    ]
    return request(root, SLUG, action, data, actor=actor, signatures=signatures)


def shell(
    name: str, command: str, cwd: Path, root: Path
) -> subprocess.CompletedProcess[str]:
    env = {
        **os.environ,
        "HARNESS_ROOT": str(root),
        "HARNESS_SLUG": SLUG,
        "PYTHONPATH": str(ROOT),
        "PATH": f"{Path(sys.executable).parent}:{os.environ.get('PATH', '')}",
    }
    return subprocess.run(
        [name, "-c", f"source {SCRIPT} && {command}"],
        check=False,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )


@pytest.mark.parametrize("name", ["bash", "zsh"])
def test_worker_delivers_from_worktree_and_conformance_check(
    coordinator: tuple[Path, Path], tmp_path: Path, name: str
) -> None:
    if not shutil.which(name):
        pytest.skip(f"{name} ausente neste host; o outro shell cobre as funções")
    root, keys = coordinator
    request(root, SLUG, "propose", INTENT)
    signed(root, keys, "confirm", {"actor": "owner", "route": "vibe"}, "owner")
    signed(root, keys, "plan", {"tasks": [TASK]}, "planner")

    worktree = tmp_path / "worktree"
    worktree.mkdir()
    (worktree / "guia.md").write_text("Exemplo de uso\n")
    key = keys / "worker"

    before = shell(name, "v3_conferir doc", worktree, root)
    assert before.returncode == 1

    delivered = shell(name, f"v3_entregar doc worker {key}", worktree, root)
    assert delivered.returncode == 0, delivered.stdout + delivered.stderr
    state = request(root, SLUG, "inspect", {})["state"]
    job = state["jobs"]["doc"]
    assert job["evidence"] and job["workers"] == ["worker"]

    signed(
        root,
        keys,
        "accept",
        {
            "actor": "reviewer",
            "role": "human",
            "task": "doc",
            "evidence": job["evidence"],
        },
        "reviewer",
    )
    assert shell(name, "v3_conferir doc", worktree, root).returncode == 0

    (worktree / "guia.md").write_text("Exemplo alterado depois do aceite\n")
    tampered = shell(name, "v3_conferir doc", worktree, root)
    assert tampered.returncode == 1
    assert json.loads(tampered.stdout)["divergentes"] == ["guia.md"]


def test_delivery_refuses_files_outside_task_paths(
    coordinator: tuple[Path, Path], tmp_path: Path
) -> None:
    root, keys = coordinator
    request(root, SLUG, "propose", INTENT)
    signed(root, keys, "confirm", {"actor": "owner", "route": "vibe"}, "owner")
    signed(root, keys, "plan", {"tasks": [TASK]}, "planner")
    worktree = tmp_path / "vazia"
    worktree.mkdir()
    result = shell("bash", f"v3_entregar doc worker {keys / 'worker'}", worktree, root)
    assert result.returncode != 0
    assert "guia.md" in result.stderr
    assert request(root, SLUG, "next", {})["next"]["ready"] == ["doc"]


# Caso de uso dos guias de agentes (Orca, Grok Build e Hermes): textkit-01.
TEXTKIT_PLAN = {
    "tasks": [
        {
            "id": "slug",
            "seam": "slug",
            "lane": "lib",
            "leg": "Implementar slugify com teste",
            "paths": ["textkit/slug.py", "tests/test_slug.py"],
            "needs": [],
            "criterion": "slug-ok",
            "attempts": 2,
            "runtime": {
                "provider": "local",
                "inputs": [],
                "workspace": "snapshot",
                "check": ["/usr/bin/python3", "-m", "unittest", "tests/test_slug.py"],
            },
        },
        {
            "id": "palavras",
            "seam": "palavras",
            "lane": "lib",
            "leg": "Implementar contar_palavras com teste",
            "paths": ["textkit/palavras.py", "tests/test_palavras.py"],
            "needs": [],
            "criterion": "palavras-ok",
            "attempts": 2,
            "runtime": {
                "provider": "local",
                "inputs": [],
                "workspace": "snapshot",
                "check": [
                    "/usr/bin/python3",
                    "-m",
                    "unittest",
                    "tests/test_palavras.py",
                ],
            },
        },
        {
            "id": "leia-me",
            "seam": "docs",
            "lane": "docs",
            "leg": "Documentar o uso do textkit",
            "paths": ["docs/textkit.md"],
            "needs": ["slug", "palavras"],
            "criterion": "leia-me-ok",
            "attempts": 2,
            "runtime": {
                "provider": "local",
                "inputs": [],
                "workspace": "snapshot",
                "check": ["/usr/bin/grep", "-q", "contar_palavras", "docs/textkit.md"],
            },
        },
    ]
}
TEXTKIT_FILES = {
    "slug": {
        "textkit/slug.py": (
            "import re\nimport unicodedata\n\n\ndef slugify(texto):\n"
            '    sem_acento = unicodedata.normalize("NFKD", texto)'
            '.encode("ascii", "ignore").decode()\n'
            '    return re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")\n'
        ),
        "tests/test_slug.py": (
            "import unittest\n\nfrom textkit.slug import slugify\n\n\n"
            "class SlugTest(unittest.TestCase):\n"
            "    def test_acentos_e_espacos(self):\n"
            '        self.assertEqual(slugify("Olá, Mundo Grande!"), "ola-mundo-grande")\n'
        ),
    },
    "palavras": {
        "textkit/palavras.py": "def contar_palavras(texto):\n    return len(texto.split())\n",
        "tests/test_palavras.py": (
            "import unittest\n\nfrom textkit.palavras import contar_palavras\n\n\n"
            "class PalavrasTest(unittest.TestCase):\n"
            "    def test_conta(self):\n"
            '        self.assertEqual(contar_palavras("  um  dois três "), 3)\n'
        ),
    },
    "leia-me": {
        "docs/textkit.md": "# textkit\n\n`slugify` e `contar_palavras`.\n",
    },
}
GUIDES = ("harness-v3-orca.md", "harness-v3-grok-build.md", "harness-v3-hermes.md")


@pytest.mark.parametrize("guide", GUIDES)
def test_guides_carry_the_verified_textkit_plan(guide: str) -> None:
    text = (ROOT / "docs" / guide).read_text(encoding="utf-8")
    blocks = [part.split("```", 1)[0] for part in text.split("```json\n")[1:]]
    plans = [
        json.loads(b) for b in blocks if '"id": "leia-me"' in b or '"id":"leia-me"' in b
    ]
    assert plans == [TEXTKIT_PLAN]


def test_textkit_use_case_end_to_end(
    coordinator: tuple[Path, Path], tmp_path: Path
) -> None:
    if not Path("/usr/bin/python3").exists():
        pytest.skip("a prova do caso de uso usa /usr/bin/python3, ausente neste host")
    root, keys = coordinator
    intent = {**INTENT, "goal": "criar o pacote textkit", "scope": "project"}
    assert request(root, SLUG, "propose", intent)["decision"]["recommended"] == "sdd"
    signed(root, keys, "confirm", {"actor": "owner", "route": "sdd"}, "owner")
    for stage in ("requirements", "design"):
        doc = root / "docs/textkit-01" / f"{stage}.md"
        doc.parent.mkdir(parents=True, exist_ok=True)
        doc.write_text(f"# {stage}\n")
        record = {"stage": stage, "path": f"docs/textkit-01/{stage}.md"}
        signed(root, keys, "record", record, "planner")
    planned = signed(root, keys, "plan", TEXTKIT_PLAN, "planner")
    assert planned["next"]["ready"] == ["slug", "palavras"]

    for task in ("slug", "palavras", "leia-me"):
        worktree = tmp_path / f"wt-{task}"
        for name, content in TEXTKIT_FILES[task].items():
            (worktree / name).parent.mkdir(parents=True, exist_ok=True)
            (worktree / name).write_text(content, encoding="utf-8")
        delivered = shell(
            "bash", f"v3_entregar {task} worker {keys / 'worker'}", worktree, root
        )
        assert delivered.returncode == 0, delivered.stdout + delivered.stderr
        evidence = request(root, SLUG, "inspect", {})["state"]["jobs"][task]["evidence"]
        accept = {
            "actor": "reviewer",
            "role": "human",
            "task": task,
            "evidence": evidence,
        }
        signed(root, keys, "accept", accept, "reviewer")
        assert shell("bash", f"v3_conferir {task}", worktree, root).returncode == 0
        if task == "palavras":
            assert request(root, SLUG, "next", {})["next"]["ready"] == ["leia-me"]

    assert request(root, SLUG, "next", {})["next"]["action"] == "settled"
    assert request(root, SLUG, "audit", {})["verified"] > 0


AGENT = ROOT / "scripts/v3-agente"


def agent(
    args: list[str], cwd: Path, root: Path, keys: Path
) -> subprocess.CompletedProcess[str]:
    env = {
        **os.environ,
        "HARNESS_ROOT": str(root),
        "HARNESS_SLUG": SLUG,
        "HARNESS_AGENT_KEYS": str(keys),
        "PYTHONPATH": str(ROOT),
        "PATH": f"{Path(sys.executable).parent}:{os.environ.get('PATH', '')}",
    }
    return subprocess.run(
        [str(AGENT), *args],
        check=False,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )


def test_agent_command_is_executable() -> None:
    assert os.access(AGENT, os.X_OK)


def test_agent_command_plans_and_delivers_without_source(
    coordinator: tuple[Path, Path], tmp_path: Path
) -> None:
    root, keys = coordinator
    intent = {**INTENT, "goal": "criar o pacote textkit", "scope": "project"}
    request(root, SLUG, "propose", intent)
    signed(root, keys, "confirm", {"actor": "owner", "route": "sdd"}, "owner")
    for stage in ("requirements", "design"):
        doc = root / "docs/textkit-01" / f"{stage}.md"
        doc.parent.mkdir(parents=True, exist_ok=True)
        doc.write_text(f"# {stage}\n")
        done = agent(
            ["registrar", "planner", stage, f"docs/textkit-01/{stage}.md"],
            root,
            root,
            keys,
        )
        assert done.returncode == 0, done.stdout + done.stderr
    plan = tmp_path / "plano.json"
    plan.write_text(json.dumps(TEXTKIT_PLAN))
    planned = agent(["planejar", "planner", str(plan)], tmp_path, root, keys)
    assert planned.returncode == 0, planned.stdout + planned.stderr
    nxt = json.loads(agent(["next"], root, root, keys).stdout)
    assert nxt["next"]["ready"] == ["slug", "palavras"]

    worktree = tmp_path / "wt-slug"
    for name, content in TEXTKIT_FILES["slug"].items():
        (worktree / name).parent.mkdir(parents=True, exist_ok=True)
        (worktree / name).write_text(content, encoding="utf-8")
    if Path("/usr/bin/python3").exists():
        delivered = agent(["entregar", "slug", "worker"], worktree, root, keys)
        assert delivered.returncode == 0, delivered.stdout + delivered.stderr
        assert agent(["conferir", "slug"], worktree, root, keys).returncode == 1
        evidence = request(root, SLUG, "inspect", {})["state"]["jobs"]["slug"][
            "evidence"
        ]
        accept = {
            "actor": "reviewer",
            "role": "human",
            "task": "slug",
            "evidence": evidence,
        }
        signed(root, keys, "accept", accept, "reviewer")
        assert agent(["conferir", "slug"], worktree, root, keys).returncode == 0


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (["accept", "slug"], "uso:"),
        (["confirm"], "uso:"),
        (["entregar", "slug", "../owner"], "ator inválido"),
        (["entregar", "slug", "ninguem"], "chave ausente"),
        (["planejar", "planner", "nao-existe.json"], "arquivo ausente"),
        (["registrar", "planner"], "uso:"),
    ],
)
def test_agent_command_refuses_human_operations_and_bad_input(
    coordinator: tuple[Path, Path], tmp_path: Path, args: list[str], message: str
) -> None:
    root, keys = coordinator
    result = agent(args, tmp_path, root, keys)
    assert result.returncode == 2
    assert message in result.stderr
