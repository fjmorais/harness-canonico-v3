"""Adaptadores de linha de comando. Os clientes vivem em imagens administradas."""

from __future__ import annotations

import json
import os
import re
import shutil
from collections.abc import Callable
from pathlib import Path

from .capacity import DEFAULT
from .contracts import fields, require
from .process import container

CLIENTS = {
    "claude": ("claude", "Claude Code", "ANTHROPIC_API_KEY"),
    "cursor": ("cursor-agent", "Cursor", "CURSOR_API_KEY"),
    "codex": ("codex", "Codex", "OPENAI_API_KEY"),
    "copilot": ("copilot", "GitHub Copilot", "COPILOT_GITHUB_TOKEN"),
    "hermes": ("hermes", "Hermes", "OPENROUTER_API_KEY"),
}


def arguments(provider: str, prompt: str) -> list[str]:
    return {
        "claude": [
            "claude",
            "-p",
            "--no-session-persistence",
            "--tools",
            "",
            "--output-format",
            "text",
            prompt,
        ],
        "cursor": [
            "cursor-agent",
            "-p",
            "--mode",
            "ask",
            "--output-format",
            "text",
            prompt,
        ],
        "codex": [
            "codex",
            "exec",
            "--ephemeral",
            "--skip-git-repo-check",
            "--sandbox",
            "read-only",
            prompt,
        ],
        "copilot": ["copilot", "-s", "-p", prompt],
        "hermes": ["hermes", "chat", "-q", prompt],
    }[provider]


def platforms(root: Path) -> dict:
    file = root / ".harness/factory-providers.json"
    require(file.is_file() and file.resolve() == file, "cadastro de provedores ausente")
    providers = json.loads(file.read_text(encoding="utf-8"))
    require(isinstance(providers, dict), "cadastro de provedores inválido")
    for name, entry in providers.items():
        require(name in CLIENTS, "provedor desconhecido")
        fields(entry, "image network")
        require(
            re.fullmatch(r"[a-z0-9][a-z0-9_./:-]*@sha256:[a-f0-9]{64}", entry["image"]),
            "fixe o digest da imagem",
        )
        require(entry["network"] in ("none", "harness-v3-egress"), "rede não permitida")
    return providers


def identify(provider: str, help_text: str) -> bool:
    return CLIENTS[provider][1].lower() in help_text[:4096].lower()


def invoke(
    provider: str,
    entry: dict,
    brief: dict,
    *,
    cfg: dict = DEFAULT,
    cancel: Callable[[], bool] = lambda: False,
) -> dict:
    """O cliente recebe apenas a tarefa e entradas autorizadas. Sem mounts do host."""
    binary, _, credential = CLIENTS[provider]
    docker = shutil.which("docker")
    require(docker, "Docker indisponível")
    network = entry["network"]
    base = [
        str(docker),
        "run",
        "--rm",
        "--pull=never",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--user=65532:65532",
        f"--pids-limit={cfg['pids']}",
        f"--memory={cfg['memory_mb']}m",
        f"--cpus={cfg['cpu']}",
        f"--tmpfs=/tmp:rw,nosuid,nodev,size={cfg['tmp_mb']}m",
        "--workdir=/tmp",
        "-e",
        "HOME=/tmp",
        "--entrypoint",
        binary,
    ]
    image = entry["image"]
    check = container(
        [*base, "--network=none", image, "--help"],
        maximum=cfg["output_bytes"],
        cancel=cancel,
        timeout=25,
    )
    require(
        check.returncode == 0 and identify(provider, check.stdout + check.stderr),
        "cliente não identificado na imagem",
    )
    prompt = (
        "Return only JSON with one key files mapping permitted paths to complete UTF-8 contents. No tools. Task: "
        + json.dumps(brief, ensure_ascii=True)
    )
    require(len(prompt) <= 95000, "contexto grande para o adaptador")
    opts = []
    if network != "none":
        require(
            os.environ.get(credential), "credencial do provedor ausente no executor"
        )
        opts = ["-e", credential]
    command = arguments(provider, prompt)
    result = container(
        [*base, "--network=" + network, *opts, image, *command[1:]],
        maximum=cfg["output_bytes"],
        cancel=cancel,
        timeout=cfg["seconds"],
    )
    require(
        result.returncode == 0 and len(result.stdout) <= 2097152,
        "cliente falhou ou excedeu o limite",
    )
    return json.loads(result.stdout)
