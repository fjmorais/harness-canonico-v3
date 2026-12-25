"""CLI ``python -m config.context_builder render|write|clear-phase``. Sem LLM."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from config.contract_path import resolve_contract
from config.context_builder.active_phase import (
    LOCAL_SESSION,
    ActivePhaseError,
    clear_active_phase,
    write_active_phase,
)
from config.context_builder.contract import ContextBuilderContract
from config.context_builder.handoff import (
    WriteRejected,
    require_previous_handoff,
    write_handoff,
)
from config.context_builder.render import (
    RenderRejected,
    render_manifest,
    rendered_catalog,
)

DEFAULT_CONTRACT = resolve_contract("context-builder.yaml")


def main(argv: list[str] | None = None) -> int:
    """Entry point. Falha de render/write sai 1 e não grava."""
    parser = argparse.ArgumentParser(
        prog="python -m config.context_builder",
        description=(
            "Kernel context-builder: manifesto da fase e handoff do slug. "
            "Sem LLM. Ortogonal ao memory-gate."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    render_p = sub.add_parser("render", help="Grava o manifesto de paths da fase")
    _add_common(render_p)
    render_p.add_argument("--phase", required=True)
    render_p.add_argument("--task", type=Path, default=None)

    write_p = sub.add_parser("write", help="Grava o handoff do slug com quatro seções")
    _add_common(write_p)
    write_p.add_argument("--phase", required=True)
    write_p.add_argument("--decisoes", required=True)
    write_p.add_argument("--pendencias", required=True)
    write_p.add_argument("--arquivos", required=True)
    write_p.add_argument("--proximo", required=True)

    clear_p = sub.add_parser("clear-phase", help="Remove a fase ativa do gate de tools")
    clear_p.add_argument("--root", type=Path, default=Path("."))
    clear_p.add_argument("--session", default=None)

    args = parser.parse_args(argv)
    if args.command == "render":
        return _cmd_render(args)
    if args.command == "write":
        return _cmd_write(args)
    if args.command == "clear-phase":
        return _cmd_clear(args)
    return 2


def _add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--slug", required=True)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--contract", type=Path, default=DEFAULT_CONTRACT)
    parser.add_argument("--session", default=None)


def _session_id(args: argparse.Namespace) -> str:
    raw = args.session or os.environ.get("HARNESS_SESSION_ID") or LOCAL_SESSION
    return str(raw)


def _cmd_render(args: argparse.Namespace) -> int:
    try:
        phase = _phase_arg(args.phase)
        if phase not in range(5):
            raise RenderRejected(f"fase desconhecida: {phase}")
        require_previous_handoff(root=args.root, slug=args.slug, phase=phase)
        contract = ContextBuilderContract.load(args.contract)
        catalog = rendered_catalog(
            root=args.root,
            contract=contract,
            slug=args.slug,
            phase=phase,
            task=args.task,
        )
        destination = render_manifest(
            root=args.root,
            contract=contract,
            slug=args.slug,
            phase=phase,
            task=args.task,
        )
        active = write_active_phase(
            root=args.root,
            phase=phase,
            slug=args.slug,
            session_id=_session_id(args),
            tools=catalog.tools,
        )
    except (RenderRejected, ActivePhaseError, ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"ok: {destination}")
    print(f"ok: {active}")
    if phase > 0:
        print(f"ok: handoff lido fase {phase - 1}")
    _sync_extras(args.root, catalog.tools)
    return 0


def _phase_arg(raw: object) -> int:
    text = str(raw).strip()
    if not text.isdigit():
        raise RenderRejected(f"fase desconhecida: {text}")
    return int(text)


def _cmd_write(args: argparse.Namespace) -> int:
    try:
        phase = int(args.phase)
        destination = write_handoff(
            root=args.root,
            slug=args.slug,
            phase=phase,
            decisoes=args.decisoes,
            pendencias=args.pendencias,
            arquivos=args.arquivos,
            proximo=args.proximo,
        )
        active = write_active_phase(
            root=args.root,
            phase=phase,
            slug=args.slug,
            session_id=_session_id(args),
        )
    except (
        WriteRejected,
        RenderRejected,
        ActivePhaseError,
        ValueError,
        OSError,
    ) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"ok: {destination}")
    print(f"ok: {active}")
    _sync_phase_extras(args.root, args.contract, phase)
    return 0


def _cmd_clear(args: argparse.Namespace) -> int:
    try:
        clear_active_phase(root=args.root, session_id=_session_id(args))
    except (ActivePhaseError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print("ok: clear-phase")
    _clear_extras(args.root)
    return 0


def _sync_phase_extras(root: Path, contract_path: Path, phase: int) -> None:
    try:
        tools = ContextBuilderContract.load(contract_path).phase(phase).tools
    except (ValueError, OSError):
        return
    _sync_extras(root, tools)


def _sync_extras(root: Path, tools: tuple[str, ...]) -> None:
    _run_extras(
        [
            "extras-apply",
            "--tools",
            ",".join(tools),
            "--dest",
            str(root / ".mcp.json"),
        ]
    )


def _clear_extras(root: Path) -> None:
    _run_extras(["extras-clear", "--dest", str(root / ".mcp.json")])


def _run_extras(arguments: list[str]) -> None:
    """Fail-soft. A saída do registro não entra no stdout desta CLI."""
    try:
        subprocess.run(
            [sys.executable, "-m", "config.tool_registry", *arguments],
            check=False,
            capture_output=True,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return
