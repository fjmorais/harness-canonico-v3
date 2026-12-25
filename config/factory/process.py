"""Subprocessos com leitura limitada, prazo monotônico e cancelamento."""

from __future__ import annotations

import os
import selectors
import signal
import subprocess
import time
from collections.abc import Callable
from pathlib import Path

from .contracts import require


def bounded(
    argv: list[str],
    *,
    timeout: float,
    maximum: int,
    cancel: Callable[[], bool] = lambda: False,
    cwd: Path | None = None,
    env: dict | None = None,
) -> subprocess.CompletedProcess:
    end = time.monotonic() + timeout
    require(not cancel(), "execução suspensa")
    chunks = [bytearray(), bytearray()]
    with (
        subprocess.Popen(
            argv,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=cwd,
            env=env,
            start_new_session=True,
        ) as proc,
        selectors.DefaultSelector() as selector,
    ):
        assert proc.stdout and proc.stderr
        selector.register(proc.stdout, selectors.EVENT_READ, 0)
        selector.register(proc.stderr, selectors.EVENT_READ, 1)
        try:
            left = maximum
            while selector.get_map() or proc.poll() is None:
                if time.monotonic() >= end:
                    raise subprocess.TimeoutExpired(argv[0], timeout)
                require(not cancel(), "execução interrompida")
                for key, _ in selector.select(
                    timeout=min(0.2, max(0, end - time.monotonic()))
                ):
                    block = os.read(key.fd, min(65536, left + 1))
                    if not block:
                        selector.unregister(key.fd)
                        continue
                    left -= len(block)
                    require(left >= 0, "limite de saída excedido")
                    chunks[key.data].extend(block)
            result = proc.wait()
        finally:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
    return subprocess.CompletedProcess(
        [argv[0]], result, *(b.decode("utf-8", errors="replace") for b in chunks)
    )


def container(
    args: list[str],
    *,
    timeout: float,
    maximum: int,
    cancel: Callable[[], bool] = lambda: False,
) -> subprocess.CompletedProcess:
    """Nomes aleatórios e remoção explícita do contêiner desta tentativa em caso de falha."""
    import secrets

    name = "harness-v3-" + secrets.token_hex(16)
    try:
        return bounded(
            [*args[:2], "--name", name, *args[2:]],
            timeout=timeout,
            maximum=maximum,
            cancel=cancel,
        )
    except BaseException:
        subprocess.run(
            [args[0], "rm", "-f", name], capture_output=True, timeout=15, check=False
        )
        check = subprocess.run(
            [args[0], "ps", "-aq", "--filter", f"name=^/{name}$"],
            capture_output=True,
            timeout=15,
            check=False,
        )
        require(
            check.returncode == 0 and not check.stdout.strip(),
            "limpeza do contêiner não confirmada",
        )
        raise
