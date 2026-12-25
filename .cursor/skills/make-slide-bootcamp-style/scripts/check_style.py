#!/usr/bin/env python3
"""Valida se um HTML segue o design system do Bootcamp Dark Factory.

Uso:
    python check_style.py <arquivo.html> [--format deck|guia]

Saída: lista de findings (ERRO/AVISO). Exit code 1 se houver qualquer ERRO.
Somente stdlib — sem dependências externas.
"""

from __future__ import annotations

import argparse
import re
import sys
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from html.parser import HTMLParser
from pathlib import Path

from contrast import audit_contrast

ALLOWED_ACCENTS = frozenset({"purple", "accent", "cyan", "green", "gold", "red", "silver"})
REQUIRED_FONTS = ("Instrument+Serif", "Newsreader", "Fira+Code")
REQUIRED_TOKENS = ("--bg:", "--surface:", "--text:", "--purple:", "--accent:", "--cyan:", "--green:", "--gold:", "--red:")
TRAFFIC_LIGHT_HEX = frozenset({"#ff5f57", "#febc2e", "#28c840"})
VOID_TAGS = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"})
HEX_COLOR = re.compile(r"#[0-9a-fA-F]{3,8}\b")


class Severity(str, Enum):
    ERROR = "ERRO"
    WARNING = "AVISO"


class DocFormat(str, Enum):
    DECK = "deck"
    GUIA = "guia"


@dataclass(frozen=True)
class Finding:
    severity: Severity
    check: str
    message: str


@dataclass
class Slide:
    attrs: dict[str, str]
    descendant_classes: set[str] = field(default_factory=set)


@dataclass
class Document:
    """Representação mínima do HTML, extraída uma única vez pelo parser."""

    raw: str
    classes: set[str] = field(default_factory=set)
    ids: set[str] = field(default_factory=set)
    slides: list[Slide] = field(default_factory=list)
    section_ids: list[str] = field(default_factory=list)
    toc_anchors: list[str] = field(default_factory=list)
    inline_styles: list[str] = field(default_factory=list)
    external_scripts: list[str] = field(default_factory=list)


class DocumentParser(HTMLParser):
    """Coleta classes, ids, slides, âncoras do sumário e estilos inline."""

    def __init__(self, raw: str) -> None:
        super().__init__(convert_charrefs=True)
        self.doc = Document(raw=raw)
        self._stack: list[tuple[str, int | None]] = []
        self._inside_toc = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {name: value or "" for name, value in attrs}
        classes = set(attributes.get("class", "").split())
        current_slide = self._stack[-1][1] if self._stack else None

        self._collect_globals(tag, attributes, classes)
        current_slide = self._track_slide(tag, attributes, classes, current_slide)
        self._track_toc(tag, attributes, classes)

        if tag not in VOID_TAGS:
            self._stack.append((tag, current_slide))

    def handle_endtag(self, tag: str) -> None:
        if tag == "nav":
            self._inside_toc = False
        while self._stack:
            popped, _ = self._stack.pop()
            if popped == tag:
                break

    def _collect_globals(self, tag: str, attributes: dict[str, str], classes: set[str]) -> None:
        self.doc.classes |= classes
        if element_id := attributes.get("id"):
            self.doc.ids.add(element_id)
        if style := attributes.get("style"):
            self.doc.inline_styles.append(style)
        if tag == "script" and attributes.get("src"):
            self.doc.external_scripts.append(attributes["src"])

    def _track_slide(self, tag: str, attributes: dict[str, str], classes: set[str], current: int | None) -> int | None:
        if tag == "section" and "slide" in classes:
            self.doc.slides.append(Slide(attrs=attributes))
            return len(self.doc.slides) - 1
        if tag == "section" and attributes.get("id"):
            self.doc.section_ids.append(attributes["id"])
        if current is not None:
            self.doc.slides[current].descendant_classes |= classes
        return current

    def _track_toc(self, tag: str, attributes: dict[str, str], classes: set[str]) -> None:
        if tag == "nav" and "toc" in classes:
            self._inside_toc = True
        elif tag == "a" and self._inside_toc and attributes.get("href", "").startswith("#"):
            self.doc.toc_anchors.append(attributes["href"][1:])


class Check(ABC):
    """Uma regra isolada do design system (Single Responsibility)."""

    name: str = "check"
    formats: frozenset[DocFormat] = frozenset(DocFormat)

    def applies_to(self, fmt: DocFormat) -> bool:
        return fmt in self.formats

    @abstractmethod
    def run(self, doc: Document) -> list[Finding]: ...

    def _error(self, message: str) -> Finding:
        return Finding(Severity.ERROR, self.name, message)

    def _warning(self, message: str) -> Finding:
        return Finding(Severity.WARNING, self.name, message)


class HeadCheck(Check):
    name = "head"

    def run(self, doc: Document) -> list[Finding]:
        findings = []
        if not doc.raw.lstrip().lower().startswith("<!doctype html>"):
            findings.append(self._error("falta <!DOCTYPE html> na primeira linha"))
        if not re.search(r"<html[^>]*\blang=\"[^\"]+\"", doc.raw):
            findings.append(self._error('falta atributo lang em <html> (ex.: lang="pt-BR")'))
        if 'name="color-scheme" content="dark"' not in doc.raw:
            findings.append(self._error('falta <meta name="color-scheme" content="dark">'))
        if 'name="viewport"' not in doc.raw:
            findings.append(self._error("falta <meta name=\"viewport\">"))
        return findings


class FontsCheck(Check):
    name = "fonts"

    def run(self, doc: Document) -> list[Finding]:
        missing = [font for font in REQUIRED_FONTS if font not in doc.raw]
        return [self._error(f"fonte ausente no link do Google Fonts: {font}") for font in missing]


class TokensCheck(Check):
    name = "tokens"

    def run(self, doc: Document) -> list[Finding]:
        root = re.search(r":root\s*\{(.*?)\}", doc.raw, re.S)
        if not root:
            return [self._error("bloco :root com tokens não encontrado")]
        body = root.group(1).replace(" ", "")
        return [self._error(f"token obrigatório ausente em :root: {token}") for token in REQUIRED_TOKENS if token not in body]


class AtmosphereCheck(Check):
    name = "atmosphere"

    def run(self, doc: Document) -> list[Finding]:
        findings = []
        if not re.search(r"body::after\s*\{[^}]*data:image/svg\+xml", doc.raw, re.S):
            findings.append(self._error("film-grain ausente (body::after com SVG feTurbulence)"))
        has_aurora = {"atmosphere", "aurora"} <= doc.classes
        has_orbs = {"atmo", "orb"} <= doc.classes
        if not (has_aurora or has_orbs):
            findings.append(self._error("camada de atmosfera ausente (.atmosphere/.aurora no deck ou .atmo/.orb no guia)"))
        if not ({"grid-floor", "grid"} & doc.classes):
            findings.append(self._warning("grid floor em perspectiva ausente"))
        return findings


class SelfContainedCheck(Check):
    name = "self-contained"

    def run(self, doc: Document) -> list[Finding]:
        return [self._error(f"script externo não permitido: {src}") for src in doc.external_scripts]


class InlineHexCheck(Check):
    name = "inline-hex"

    def run(self, doc: Document) -> list[Finding]:
        offenders = {
            color.lower()
            for style in doc.inline_styles
            for color in HEX_COLOR.findall(style)
            if color.lower() not in TRAFFIC_LIGHT_HEX
        }
        if not offenders:
            return []
        return [self._warning(f"hex solto em style inline (prefira var(--token)): {', '.join(sorted(offenders))}")]


class ReducedMotionCheck(Check):
    """Obrigatório no deck (muita animação); recomendado no guia (só scroll suave)."""

    name = "reduced-motion"

    def __init__(self, fmt: DocFormat, severity: Severity) -> None:
        self.formats = frozenset({fmt})
        self._severity = severity

    def run(self, doc: Document) -> list[Finding]:
        if "prefers-reduced-motion" in doc.raw:
            return []
        return [Finding(self._severity, self.name, "falta @media (prefers-reduced-motion: reduce)")]


class DeckChromeCheck(Check):
    name = "deck-chrome"
    formats = frozenset({DocFormat.DECK})

    def run(self, doc: Document) -> list[Finding]:
        findings = [self._error(f"chrome ausente: .{cls}") for cls in ("deck", "deck-progress") if cls not in doc.classes]
        findings += [self._error(f"chrome ausente: #{el}") for el in ("hud", "tracker", "dcAct", "dcBar") if el not in doc.ids]
        if not doc.slides:
            findings.append(self._error('nenhum <section class="slide"> encontrado'))
        return findings


class SlideAttributesCheck(Check):
    name = "slide-attrs"
    formats = frozenset({DocFormat.DECK})

    def run(self, doc: Document) -> list[Finding]:
        findings = []
        for index, slide in enumerate(doc.slides, start=1):
            label = f"slide {index:02d}"
            for attr in ("data-act", "data-act-name"):
                if not slide.attrs.get(attr):
                    findings.append(self._error(f"{label}: atributo {attr} ausente"))
            accent = slide.attrs.get("data-accent", "")
            if accent not in ALLOWED_ACCENTS:
                findings.append(self._error(f"{label}: data-accent inválido '{accent}' (use {sorted(ALLOWED_ACCENTS)})"))
            if act := slide.attrs.get("data-act"):
                if act != act.upper():
                    findings.append(self._warning(f"{label}: data-act deve ser MAIÚSCULO ('{act}')"))
            if "reveal" not in slide.descendant_classes:
                findings.append(self._warning(f"{label}: sem wrapper .reveal (perde animação de entrada)"))
        return findings


class GuideChromeCheck(Check):
    name = "guia-chrome"
    formats = frozenset({DocFormat.GUIA})

    def run(self, doc: Document) -> list[Finding]:
        findings = [self._error(f"estrutura ausente: .{cls}") for cls in ("hero", "toc", "shell", "footer") if cls not in doc.classes]
        if "progress" not in doc.ids:
            findings.append(self._error("barra de progresso #progress ausente"))
        if "readtime" not in doc.ids:
            findings.append(self._warning("#readtime ausente no hero-card"))
        if "section-head" not in doc.classes:
            findings.append(self._warning("nenhum .section-head encontrado"))
        return findings


class ContrastCheck(Check):
    """Texto de corpo abaixo de 4.5:1 é erro. Hex solto apagado vira aviso ou erro."""

    name = "contrast"

    def run(self, doc: Document) -> list[Finding]:
        match = re.search(r"<style>(.*?)</style>", doc.raw, re.S)
        css = match.group(1) if match else ""
        return [
            Finding(Severity(severity), self.name, message)
            for severity, message in audit_contrast(css, doc.inline_styles)
        ]


class TocAnchorsCheck(Check):
    name = "toc-anchors"
    formats = frozenset({DocFormat.GUIA})

    def run(self, doc: Document) -> list[Finding]:
        sections, anchors = set(doc.section_ids), set(doc.toc_anchors)
        findings = [self._error(f"link do sumário sem seção: #{a}") for a in doc.toc_anchors if a not in sections]
        findings += [self._warning(f"seção sem link no sumário: #{s}") for s in doc.section_ids if s not in anchors]
        return findings


DEFAULT_CHECKS: tuple[Check, ...] = (
    HeadCheck(), FontsCheck(), TokensCheck(), AtmosphereCheck(), SelfContainedCheck(),
    InlineHexCheck(), ContrastCheck(),
    ReducedMotionCheck(DocFormat.DECK, Severity.ERROR), ReducedMotionCheck(DocFormat.GUIA, Severity.WARNING),
    DeckChromeCheck(), SlideAttributesCheck(),
    GuideChromeCheck(), TocAnchorsCheck(),
)


def detect_format(doc: Document) -> DocFormat | None:
    if "deck" in doc.classes and doc.slides:
        return DocFormat.DECK
    if "toc" in doc.classes and "hero" in doc.classes:
        return DocFormat.GUIA
    return None


def parse(raw: str) -> Document:
    parser = DocumentParser(raw)
    parser.feed(raw)
    parser.close()
    return parser.doc


def validate(doc: Document, fmt: DocFormat, checks: tuple[Check, ...] = DEFAULT_CHECKS) -> list[Finding]:
    return [finding for check in checks if check.applies_to(fmt) for finding in check.run(doc)]


def report(path: Path, fmt: DocFormat, findings: list[Finding]) -> int:
    errors = [f for f in findings if f.severity is Severity.ERROR]
    warnings = [f for f in findings if f.severity is Severity.WARNING]
    print(f"[{fmt.value}] {path}")
    for finding in errors + warnings:
        print(f"  {finding.severity.value:<5} {finding.check:<15} {finding.message}")
    status = "OK" if not errors else "FALHOU"
    print(f"{status} — {len(errors)} erro(s), {len(warnings)} aviso(s)")
    return 1 if errors else 0


def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(description="Valida HTML no estilo Bootcamp Dark Factory.")
    cli.add_argument("file", type=Path, help="arquivo .html a validar")
    cli.add_argument("--format", choices=[f.value for f in DocFormat], help="força o formato (padrão: autodetecta)")
    args = cli.parse_args(argv)

    if not args.file.is_file():
        print(f"ERRO arquivo não encontrado: {args.file}", file=sys.stderr)
        return 2

    doc = parse(args.file.read_text(encoding="utf-8"))
    fmt = DocFormat(args.format) if args.format else detect_format(doc)
    if fmt is None:
        print("ERRO formato não reconhecido: use .deck + section.slide (deck) ou .hero + nav.toc (guia), ou passe --format", file=sys.stderr)
        return 2

    return report(args.file, fmt, validate(doc, fmt))


if __name__ == "__main__":
    sys.exit(main())
