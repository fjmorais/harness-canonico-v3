"""Contraste WCAG do design system Bootcamp Dark Factory. Somente stdlib."""

from __future__ import annotations

import re

AA_NORMAL = 4.5
AA_LARGE = 3.0
INK_MAX_CONTRAST = 1.5
BODY_TOKENS = ("--text", "--text-dim", "--dim", "--prose", "--code-text")
MUTE_ON_BODY = re.compile(
    r"(\.prose|\.lede|\.slide__body|\.intro|\.db-p)[^{]*\{[^}]*color:\s*var\(--(?:text-mute|mute)\)",
    re.S,
)
ROOT_HEX = re.compile(r"(--[\w-]+)\s*:\s*(#[0-9a-fA-F]{3,8})\b")
COLOR_HEX = re.compile(r"(?:^|[{;])\s*(?:color|fill)\s*:\s*(#[0-9a-fA-F]{3,8})", re.I)
FindingRow = tuple[str, str]


def _channel(value: float) -> float:
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def _expand(color: str) -> str:
    hex_color = color.lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join(char * 2 for char in hex_color)
    return hex_color[:6]


def luminance(color: str) -> float:
    hex_color = _expand(color)
    red, green, blue = (int(hex_color[i : i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * _channel(red) + 0.7152 * _channel(green) + 0.0722 * _channel(blue)


def contrast_ratio(foreground: str, background: str) -> float:
    lighter, darker = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def _drop_block(css: str, marker: str) -> str:
    """Remove o primeiro bloco `{...}` equilibrado que começa em cada `marker`."""
    pieces: list[str] = []
    cursor = 0
    while True:
        start = css.find(marker, cursor)
        if start < 0:
            pieces.append(css[cursor:])
            break
        pieces.append(css[cursor:start])
        brace = css.find("{", start)
        if brace < 0:
            pieces.append(css[start:])
            break
        depth = 0
        end = brace
        while end < len(css):
            depth += css[end] == "{"
            depth -= css[end] == "}"
            end += 1
            if depth == 0:
                break
        cursor = end
    return "".join(pieces)


def _root_colors(css: str) -> dict[str, str]:
    start = css.find(":root")
    if start < 0:
        return {}
    brace = css.find("{", start)
    depth = 0
    end = brace
    while end < len(css):
        depth += css[end] == "{"
        depth -= css[end] == "}"
        end += 1
        if depth == 0:
            break
    return {name: value for name, value in ROOT_HEX.findall(css[brace:end])}


def _background_for(token: str, colors: dict[str, str]) -> str:
    if token == "--code-text" and "--code-bg" in colors:
        return colors["--code-bg"]
    return colors.get("--bg", "#08080a")


def _token_findings(colors: dict[str, str]) -> list[FindingRow]:
    findings: list[FindingRow] = []
    for token in BODY_TOKENS:
        if token not in colors:
            continue
        ratio = contrast_ratio(colors[token], _background_for(token, colors))
        if ratio < AA_NORMAL:
            findings.append(("ERRO", f"{token} está {ratio:.2f}:1 sobre o fundo (mínimo {AA_NORMAL}:1 para texto)"))
    return findings


def _paint_findings(css: str, background: str, where: str) -> list[FindingRow]:
    findings: list[FindingRow] = []
    scanned = _drop_block(_drop_block(css, ":root"), "@media print")
    for color in COLOR_HEX.findall(scanned):
        ratio = contrast_ratio(color, background)
        if ratio <= INK_MAX_CONTRAST:
            continue
        if ratio < AA_LARGE:
            findings.append(("ERRO", f"{where} {color} está {ratio:.2f}:1 sobre o fundo (abaixo de {AA_LARGE}:1, ilegível)"))
        elif ratio < AA_NORMAL:
            findings.append(("AVISO", f"{where} {color} está {ratio:.2f}:1 sobre o fundo (abaixo de {AA_NORMAL}:1, texto apagado)"))
    return findings


def _mute_on_body(css: str) -> list[FindingRow]:
    if MUTE_ON_BODY.search(css):
        return [("AVISO", "parágrafo (.prose/.lede/.slide__body/.intro/.db-p) usa --mute ou --text-mute, reservados a micro-rótulo")]
    return []


def audit_contrast(css: str, inline_styles: list[str]) -> list[FindingRow]:
    """Devolve pares (ERRO|AVISO, mensagem) para o check de contraste."""
    colors = _root_colors(css)
    background = colors.get("--bg", "#08080a")
    inline = " ; ".join(inline_styles)
    return [
        *_token_findings(colors),
        *_mute_on_body(css),
        *_paint_findings(css, background, "CSS"),
        *_paint_findings(inline, background, "style inline"),
    ]
