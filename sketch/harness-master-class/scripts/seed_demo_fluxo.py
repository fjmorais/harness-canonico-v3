#!/usr/bin/env python3
"""Gera painéis live.html de demonstração para a master class (eventos sintéticos).

Uso (na raiz do canônico):
  python3 sketch/harness-master-class/scripts/seed_demo_fluxo.py
"""

from __future__ import annotations

import shutil
import sys
import uuid
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
DEMO_ROOT = Path(__file__).resolve().parents[1] / "demo-fluxo"
SLUG_SDD = "relatorio-mensal"
SLUG_DEV = "dev-loop-export-csv"

RUN_ID = "a1000000-0000-4000-8000-000000000001"
BUILD_ID = "bbbbbbbb-cccc-4ddd-8eee-100000000001"
REV_ID = "cccccccc-dddd-4eee-8fff-200000000002"


def _clear(slug: str) -> None:
    fluxo = DEMO_ROOT / slug / "fluxo"
    if fluxo.exists():
        shutil.rmtree(fluxo)


def _emit(slug: str, **kwargs):  # noqa: ANN003
    from config.fluxo_events.emit import emit_event

    kwargs.setdefault("run_id", RUN_ID)
    kwargs.setdefault("source", "master-class-demo")
    kwargs.setdefault("projetos_root", DEMO_ROOT)
    kwargs.setdefault("repo_root", REPO)
    kwargs.setdefault("auto_render", False)
    result = emit_event(slug=slug, **kwargs)
    if not result.ok:
        raise RuntimeError(result.warning or "emit falhou")
    return result


def _render(slug: str) -> None:
    from config.fluxo_events.render import render_live

    out = render_live(slug=slug, projetos_root=DEMO_ROOT, repo_root=REPO)
    if not out.ok:
        raise RuntimeError(out.warning or "render falhou")


def seed_sdd() -> Path:
    _clear(SLUG_SDD)
    base = "2026-10-16T14:"
    for minute, (agent, phase) in enumerate(
        (
            ("harness-brainstorm", 0),
            ("harness-define", 1),
            ("harness-design", 2),
        )
    ):
        t0 = f"{base}{10 + minute:02d}:00"
        t1 = f"{base}{10 + minute:02d}:25"
        _emit(SLUG_SDD, event_type="agent_enter", agent=agent, phase=phase, ts=t0)
        _emit(SLUG_SDD, event_type="agent_exit", agent=agent, phase=phase, ts=t1)

    _emit(
        SLUG_SDD,
        event_type="agent_enter",
        agent="harness-build",
        phase=3,
        ts=f"{base}20:00",
        event_id=BUILD_ID,
    )
    _emit(
        SLUG_SDD,
        event_type="task_enter",
        agent="harness-build",
        phase=3,
        task_id="01-export",
        parent_event_id=BUILD_ID,
        ts=f"{base}21:00",
    )
    _emit(
        SLUG_SDD,
        event_type="agent_enter",
        agent="revisor-codigo",
        phase=3,
        parent_event_id=BUILD_ID,
        event_id=REV_ID,
        ts=f"{base}22:00",
    )
    _emit(
        SLUG_SDD,
        event_type="agent_exit",
        agent="revisor-codigo",
        phase=3,
        parent_event_id=BUILD_ID,
        ts=f"{base}22:12",
    )
    _emit(
        SLUG_SDD,
        event_type="task_exit",
        agent="harness-build",
        phase=3,
        task_id="01-export",
        parent_event_id=BUILD_ID,
        ts=f"{base}23:00",
    )
    _emit(
        SLUG_SDD,
        event_type="task_enter",
        agent="harness-build",
        phase=3,
        task_id="02-validar",
        parent_event_id=BUILD_ID,
        ts=f"{base}23:05",
    )
    _render(SLUG_SDD)
    return DEMO_ROOT / SLUG_SDD / "fluxo" / "live.html"


def seed_dev_loop() -> Path:
    _clear(SLUG_DEV)
    _emit(
        SLUG_DEV,
        event_type="agent_enter",
        agent="prompt-crafter",
        phase=0,
        ts="2026-10-16T15:00:00",
    )
    _emit(
        SLUG_DEV,
        event_type="agent_exit",
        agent="prompt-crafter",
        phase=0,
        ts="2026-10-16T15:08:00",
    )
    exec_id = str(uuid.uuid4())
    _emit(
        SLUG_DEV,
        event_type="agent_enter",
        agent="dev-loop-executor",
        phase=3,
        event_id=exec_id,
        ts="2026-10-16T15:09:00",
    )
    _emit(
        SLUG_DEV,
        event_type="task_enter",
        agent="dev-loop-executor",
        phase=3,
        task_id="export-fix",
        parent_event_id=exec_id,
        ts="2026-10-16T15:12:00",
    )
    _render(SLUG_DEV)
    return DEMO_ROOT / SLUG_DEV / "fluxo" / "live.html"


def main() -> int:
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    sdd = seed_sdd()
    dev = seed_dev_loop()
    print(f"SDD demo: {sdd}")
    print(f"Dev Loop demo: {dev}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
