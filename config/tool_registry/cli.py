"""CLI ``python -m config.tool_registry dispatch``. Sem rede e sem invocar tool."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from config.contract_path import resolve_contract
from config.tool_registry.extras import ExtrasError, ExtrasMount
from config.tool_registry.files import read_contract, read_mounted_tools
from config.tool_registry.refusal import Refusal, describe
from config.tool_registry.validate import decide

DEFAULT_CONTRACT = resolve_contract("tool-registry.yaml")
DEFAULT_CATALOG = Path(__file__).resolve().parent / "mcp_catalog.json"


def main(argv: list[str] | None = None) -> int:
    """Entry point. Sucesso sai 0. Retomável sai 1. Fatal sai 2."""
    parser = argparse.ArgumentParser(
        prog="python -m config.tool_registry",
        description=(
            "Dispatcher local. Valida nome, mount, argumentos e flag de escrita. "
            "Não invoca a tool."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)
    dispatch = sub.add_parser("dispatch", help="Valida uma chamada e imprime JSON")
    dispatch.add_argument("--tool", required=True)
    dispatch.add_argument("--args", required=True)
    dispatch.add_argument("--manifest", required=True, type=Path)
    dispatch.add_argument("--escalated", action="store_true")
    apply = sub.add_parser(
        "extras-apply",
        help="Grava no destino só as integrações pedidas",
    )
    apply.add_argument("--tools", default="")
    apply.add_argument("--dest", required=True, type=Path)
    apply.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG)
    clear = sub.add_parser("extras-clear", help="Desliga as integrações no destino")
    clear.add_argument("--dest", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.command == "extras-apply":
        return _extras_apply(args.dest, args.catalog, _tool_names(args.tools))
    if args.command == "extras-clear":
        return _extras_clear(args.dest)
    if args.command != "dispatch":
        return 2
    return _dispatch(
        tool=args.tool,
        args_text=args.args,
        manifest=args.manifest,
        escalated=args.escalated,
    )


def _dispatch(*, tool: str, args_text: str, manifest: Path, escalated: bool) -> int:
    contract = read_contract(DEFAULT_CONTRACT)
    if isinstance(contract, Refusal):
        return _emit(tool, contract)
    mounted = read_mounted_tools(manifest)
    if isinstance(mounted, Refusal):
        return _emit(tool, mounted)
    refusal = decide(
        contract,
        mounted,
        tool,
        args_text,
        escalated=escalated,
    )
    if refusal is None:
        print(json.dumps({"ok": True}))
        return 0
    return _emit(tool, refusal)


def _tool_names(raw: str) -> tuple[str, ...]:
    return tuple(part.strip() for part in raw.split(",") if part.strip())


def _extras_apply(dest: Path, catalog: Path, tools: tuple[str, ...]) -> int:
    try:
        selected = ExtrasMount(catalog).apply(dest, tools)
    except ExtrasError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if selected:
        print("ok: extras " + " ".join(selected))
    else:
        print("ok: extras off")
    return 0


def _extras_clear(dest: Path) -> int:
    ExtrasMount(DEFAULT_CATALOG).clear(dest)
    print("ok: extras off")
    return 0


def _emit(tool: str, refusal: Refusal) -> int:
    payload = {
        "ok": False,
        "error": {"type": refusal.shape, "message": describe(tool, refusal)},
    }
    print(json.dumps(payload))
    return 1 if refusal.shape == "retryable" else 2
