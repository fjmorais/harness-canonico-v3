#!/usr/bin/env python3
"""Gera um HTML single-file, sempre em pt-BR, a partir de um roteiro markdown.

Uso:
    python build.py roteiro.md -o saida.html
    python build.py roteiro.md -o saida.html --check
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from css_bundle import StylesheetBundle
from narrative_policy import NarrativePolicy
from render_deck import DeckRenderer
from render_guia import GuiaRenderer
from roteiro import Roteiro, RoteiroError, parse_roteiro

_PLACEHOLDERS = ("{{STYLES}}", "{{SLIDES}}", "{{BODY}}", "{{PAGE_TITLE}}", "{{DESCRIPTION}}")


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


class PageAssembler:
    """Cola CSS compartilhado + formato no shell e troca o miolo pelo roteiro."""

    def __init__(self, root: Path) -> None:
        self._root = root
        self._css = StylesheetBundle(root)

    def build(self, roteiro: Roteiro, *, embed_root: Path | None = None) -> str:
        NarrativePolicy().check(roteiro)
        shell_name = "guia" if roteiro.formato == "estudo" else roteiro.formato
        shell_path = self._root / "partials" / f"{shell_name}.shell.html"
        page = shell_path.read_text(encoding="utf-8")
        page = page.replace("{{STYLES}}", self._css.render(roteiro.formato))
        inner = _render(roteiro, embed_root=embed_root)
        token = "{{SLIDES}}" if roteiro.formato == "deck" else "{{BODY}}"
        page = page.replace(token, inner)
        page = page.replace("{{PAGE_TITLE}}", _escape_attr(roteiro.page_title()))
        page = page.replace("{{DESCRIPTION}}", _escape_attr(roteiro.meta["descricao"]))
        leftover = [token for token in _PLACEHOLDERS if token in page]
        if leftover:
            raise RoteiroError(f"placeholder sem valor: {', '.join(leftover)}")
        return page


def _render(roteiro: Roteiro, *, embed_root: Path | None = None) -> str:
    if roteiro.formato == "deck":
        return DeckRenderer().render(roteiro)
    return GuiaRenderer(embed_root=embed_root).render(roteiro)


def _escape_attr(value: str) -> str:
    return value.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def build_file(source: Path, root: Path | None = None) -> str:
    roteiro = parse_roteiro(source.read_text(encoding="utf-8"))
    embed_root = source.resolve().parent.parent
    return PageAssembler(root or skill_root()).build(roteiro, embed_root=embed_root)


def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(description="Gera HTML de deck, guia ou estudo, sempre em pt-BR.")
    cli.add_argument("roteiro", type=Path, help="roteiro markdown")
    cli.add_argument("-o", "--output", type=Path, required=True, help="HTML de saída")
    cli.add_argument("--check", action="store_true", help="roda check_style.py no arquivo gerado")
    args = cli.parse_args(argv)

    if not args.roteiro.is_file():
        print(f"ERRO arquivo não encontrado: {args.roteiro}", file=sys.stderr)
        return 2
    try:
        html = build_file(args.roteiro)
    except RoteiroError as exc:
        print(f"ERRO {exc}", file=sys.stderr)
        return 2

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html, encoding="utf-8")
    print(f"gerado {args.output}")
    if not args.check:
        return 0

    from check_style import detect_format, parse, report, validate

    document = parse(html)
    fmt = detect_format(document)
    if fmt is None:
        print("ERRO o HTML gerado não foi reconhecido como deck nem guia", file=sys.stderr)
        return 2
    return report(args.output, fmt, validate(document, fmt))


if __name__ == "__main__":
    sys.exit(main())
