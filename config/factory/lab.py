"""Provas sintéticas. Os diretórios de trabalho têm vida limitada ao cenário."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .contracts import require
from .isolation import check, workspace
from .process import bounded, container


def git_lab() -> None:
    with tempfile.TemporaryDirectory(prefix="hv3-git-") as tmp:
        root = Path(tmp).resolve()
        env = {
            "PATH": os.environ["PATH"],
            "HOME": tmp,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
        }

        def git(*args: str) -> str:
            return subprocess.run(
                ["git", "-c", "core.hooksPath=/dev/null", "-C", tmp, *args],
                capture_output=True,
                text=True,
                check=True,
                timeout=25,
                env=env,
            ).stdout.strip()

        git("init", "-q")
        human = root / "fixture.txt"
        human.write_text("base", encoding="utf-8")
        git("add", "fixture.txt")
        git(
            "-c",
            "user.name=Lab",
            "-c",
            "user.email=lab@example.invalid",
            "commit",
            "-qm",
            "Synthetic lab",
        )
        head = git("rev-parse", "HEAD")
        human.write_text("preserve", encoding="utf-8")
        original = git("status", "--porcelain")
        try:
            with workspace(root, git=True) as a, workspace(root, git=True) as b:
                for area, value in ((a, "left"), (b, "right")):
                    (area / "fixture.txt").write_text(value, encoding="utf-8")
                require(
                    (a / "fixture.txt").read_text() == "left"
                    and (b / "fixture.txt").read_text() == "right",
                    "áreas não independentes",
                )
                require(
                    git("worktree", "list", "--porcelain").count("worktree ") == 3,
                    "worktrees incompletas",
                )
                raise InterruptedError("interrupção simulada")
        except InterruptedError as exc:
            require(str(exc) == "interrupção simulada", "interrupção inesperada")
        require(
            git("worktree", "list", "--porcelain").count("worktree ") == 1,
            "worktree residual",
        )
        require(
            not git("remote")
            and git("rev-parse", "HEAD") == head
            and git("status", "--porcelain") == original
            and human.read_text() == "preserve",
            "estado original alterado",
        )


def native_lab() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp).resolve()
        area = folder / "area"
        area.mkdir()
        (area / "test.txt").write_text("inside")
        neighbor = folder / "neighbor"
        neighbor.write_text("outside")
        check(area, ["/usr/bin/grep", "-q", "inside", "test.txt"])
        try:
            check(area, ["/usr/bin/grep", "-q", "outside", str(neighbor)])
        except ValueError:
            return
        raise ValueError("arquivo externo legível")


def docker_lab(image: str) -> dict:
    docker = shutil.which("docker")
    require(
        docker and image.startswith("sha256:") and len(image) == 71,
        "use o ID local da imagem Linux",
    )
    base = [
        str(docker),
        "run",
        "--rm",
        "--pull=never",
        "--network=none",
        "--read-only",
        "--user=65532:65532",
        "--security-opt=no-new-privileges",
        "--cap-drop=ALL",
        "--tmpfs=/tmp:rw,nosuid,nodev,size=16m",
        "--cpus=1",
        "--pids-limit=32",
        "--memory=128m",
        "--entrypoint=python",
        image,
        "-I",
        "-B",
        "-c",
    ]
    script = """import json,os,socket
from pathlib import Path
cg=Path('/sys/fs/cgroup')
cpu,period=(cg/'cpu.max').read_text().split()
if int(cpu)>int(period) or int((cg/'memory.max').read_text())>134217728 or int((cg/'pids.max').read_text())>32: raise RuntimeError()
if os.getuid()==0 or not os.statvfs('/').f_flag & os.ST_RDONLY: raise RuntimeError()
# O kernel pode expor interfaces de túnel inativas mesmo em --network=none.
for _,name in socket.if_nameindex():
    flags=int((Path('/sys/class/net')/name/'flags').read_text(),16)
    if flags & 1 and not flags & 8: raise RuntimeError('external interface up')
if Path('/proc/net/route').read_text().splitlines()[1:]: raise RuntimeError('unexpected route')
if not os.statvfs('/tmp').f_blocks*os.statvfs('/tmp').f_frsize <= 16777216: raise RuntimeError('tmpfs')
Path('/tmp/probe').write_text('ok')
print(json.dumps({'cpu':1,'memory_mb':128,'pids':32,'network':'none','readonly':True,'tmp_mb':16}))"""
    result = container([*base, script], timeout=20, maximum=4096)
    require(result.returncode == 0, "falha nos limites do contêiner")
    report = json.loads(result.stdout)
    try:
        container([*base, "import time;time.sleep(30)"], timeout=2, maximum=4096)
    except subprocess.TimeoutExpired:
        report["timeout_cleanup"] = True
        return report
    raise ValueError("timeout não comprovado")


def install_lab(root: Path) -> dict:
    launcher = root / "install-harness"
    require(launcher.is_file(), "laboratório de instalação exclusivo do canônico")
    results = {}
    with tempfile.TemporaryDirectory(prefix="hv3-install-") as tmp:
        for scenario in ("new", "existing", "v2"):
            child = Path(tmp) / scenario
            child.mkdir()
            if scenario != "new":
                (child / "config").mkdir()
                (child / "config/domain.py").write_text("CUSTOM=True")
            if scenario == "v2":
                (child / ".claude").mkdir()
                (child / ".claude/harness-manifest.json").write_text(
                    '{"layout_version":1,"artefacts":{"config":{"customized":true}}}'
                )
            env = {
                k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "TMPDIR")
            }
            env.update(HARNESS_CANONICAL=str(root), PYTHONDONTWRITEBYTECODE="1")
            cmd = [str(launcher), str(child), "--yes", "--category-preset", "core_only"]

            def run(argv: list[str], child=child, env=env, scenario=scenario) -> str:
                proc = bounded(argv, cwd=child, timeout=120, maximum=1048576, env=env)
                require(proc.returncode == 0, "falha no cenário " + scenario)
                return proc.stdout

            run(cmd)
            for name in (
                "config/factory/qualification.py",
                "config/factory/admin.py",
                ".harness/factory-limits.json",
                ".harness/factory-revocations.json",
                ".agents/skills/harness-v3/SKILL.md",
                ".github/copilot-instructions.md",
                "docs/harness-v3-qualification.md",
            ):
                require((child / name).is_file(), "artefato ausente: " + name)
            require(
                not (child / ".harness/factory/qualification.sqlite3").exists(),
                "caderno de chamadas propagado",
            )
            limits = child / ".harness/factory-limits.json"
            tuned = {**json.loads(limits.read_text()), "project": 1}
            limits.write_text(json.dumps(tuned))
            intent = {
                "environment": "local",
                "target": "workspace",
                "goal": "synthetic",
                "si": "A",
                "scope": "task",
                "effect": "read",
                "risk": "low",
                "autonomy": "B",
            }
            cli = [sys.executable, "-B", "-m", "config.factory"]
            run([*cli, "propose", "demo", json.dumps(intent)])
            run(cmd)
            require(
                json.loads(run([*cli, "next", "demo"]))["next"]["action"] == "confirm",
                "estado perdido",
            )
            require(
                json.loads(limits.read_text()) == tuned,
                "limites personalizados alterados",
            )
            run([sys.executable, "-B", "-m", "config.factory.admin", "--help"])
            if scenario != "new":
                require(
                    (child / "config/domain.py").read_text() == "CUSTOM=True",
                    "arquivo do projeto alterado",
                )
            results[scenario] = "PASS"
    return results
