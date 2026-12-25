"""Área por tentativa e execução de provas sem rede. Sem fallback para shell aberto."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from contextlib import contextmanager
from pathlib import Path

from .contracts import local_path, require
from .process import bounded


@contextmanager
def workspace(root: Path, *, git: bool = False):
    with tempfile.TemporaryDirectory(prefix="factory-") as temp:
        path = Path(temp).resolve() / "work"
        if git:
            # Apenas no checkout do operador e por opção explícita no contrato.
            cmd = ["git", "-c", "core.hooksPath=/dev/null", "-C", str(root), "worktree"]
            subprocess.run(
                [*cmd, "add", "--detach", "--no-checkout", str(path), "HEAD"],
                check=True,
                capture_output=True,
                timeout=30,
            )
        else:
            path.mkdir(mode=0o700)
        try:
            yield path
        finally:
            if git:
                subprocess.run(
                    [*cmd, "remove", "--force", str(path)],
                    check=True,
                    capture_output=True,
                    timeout=30,
                )


def sandbox(path: Path, argv: list[str]) -> list[str]:
    directory = str(path.resolve())
    if sys.platform == "darwin":
        profile = """(version 1)
(deny default)
(import "dyld-support.sb")
(allow file-map-executable (subpath "/usr/lib") (subpath "/System"))
(allow process-exec process-fork sysctl-read file-read-metadata)
(allow file-read* (subpath "/usr") (subpath "/bin") (subpath "/System") (subpath "/Library/Developer") (literal "/dev/null") (literal "/dev/urandom") (subpath WORK))
(allow file-write* (literal "/dev/null"))
(deny file-read* (subpath GIT))
""".replace("GIT", json.dumps(directory + "/.git")).replace(
            "WORK", json.dumps(directory)
        )
        return ["/usr/bin/sandbox-exec", "-p", profile, *argv]
    bwrap = shutil.which("bwrap")
    require(sys.platform == "linux" and bwrap, "sandbox indisponível")
    cmd = [
        str(bwrap),
        "--unshare-all",
        "--die-with-parent",
        "--new-session",
        "--dev",
        "/dev",
        "--proc",
        "/proc",
    ]
    for folder in ("/usr", "/bin", "/lib", "/lib64"):
        if Path(folder).exists():
            cmd.extend(["--ro-bind", folder, folder])
    cmd.extend(["--ro-bind", directory, "/work", "--chdir", "/work"])
    return [*cmd, "--", *argv]


def check(
    path: Path,
    argv: list[str],
    *,
    timeout: int = 60,
    maximum: int = 2097152,
    cancel: Callable[[], bool] = lambda: False,
) -> None:
    require(
        isinstance(argv, list)
        and argv
        and all(isinstance(v, str) and "\0" not in v for v in argv),
        "teste deve ser argv",
    )
    require(
        argv[0]
        in ("/usr/bin/grep", "/usr/bin/cmp", "/usr/bin/python3", "/usr/bin/test"),
        "programa de teste inválido",
    )
    proc = bounded(
        sandbox(path, argv),
        cwd=path,
        env={
            "PATH": "/usr/bin:/bin",
            "HOME": str(path),
            "PYTHONDONTWRITEBYTECODE": "1",
        },
        maximum=maximum,
        timeout=timeout,
        cancel=cancel,
    )
    require(proc.returncode == 0, "teste recusado ou falhou no sandbox")


def snapshot(root: Path, paths: list[str]) -> dict:
    result = {}
    total = 0
    for name in paths:
        file = local_path(root, name)
        parts = [part.casefold() for part in name.split("/")]
        require(
            not any(
                part.startswith(".env")
                or part
                in (
                    ".ssh",
                    ".aws",
                    ".azure",
                    ".kube",
                    "credentials",
                    "id_ed25519",
                    "id_rsa",
                    ".npmrc",
                    ".netrc",
                )
                or part.endswith((".pem", ".key", ".p12", ".pfx"))
                for part in parts
            ),
            "entrada reservada para credenciais",
        )
        require(
            file.is_file() and file.stat().st_nlink == 1,
            "entrada ausente ou compartilhada",
        )
        total += file.stat().st_size
        require(total <= 2097152, "entradas acima do limite")
        content = file.read_text(encoding="utf-8")
        require("PRIVATE KEY-----" not in content, "material privado na entrada")
        result[name] = content
    return result
