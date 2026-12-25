"""Renderiza os blocos de um roteiro deck para <section class="slide">."""

from __future__ import annotations

import html
import re

from roteiro import Block, Roteiro, RoteiroError, attr, pipes, require_slide_accent, rich

_GRADIENT = {
    "accent": "gradient-text",
    "purple": "gradient-purple",
    "gold": "gradient-gold",
    "red": "gradient-red",
    "green": "gradient-green",
    "cyan": "gradient-cyan",
    "silver": "gradient-text",
}
_GRID = {1: "one-col", 2: "two-col", 3: "three-col", 4: "four-col"}


class DeckRenderer:
    def __init__(self) -> None:
        self._act = "ABERTURA"
        self._act_name = "Abertura"
        self._accent = "purple"
        self._modo = "assistir"
        self._meta: dict[str, str] = {}

    def render(self, roteiro: Roteiro) -> str:
        self._meta = roteiro.meta
        slides = [html_slide for block in roteiro.blocks if (html_slide := self._consume(block))]
        if not slides:
            raise RoteiroError("deck sem slides")
        return "\n\n".join(slides)

    def _consume(self, block: Block) -> str:
        if block.kind == "ato":
            self._read_act(block)
            return ""
        builders = {
            "titulo": self._titulo,
            "divisor": self._divisor,
            "cards": self._cards,
            "terminal": self._terminal,
            "codigo": self._codigo,
            "relogio": self._relogio,
            "executar": self._executar,
            "fecho": self._fecho,
        }
        if block.kind not in builders:
            raise RoteiroError(f"bloco de deck desconhecido: :::{block.kind}")
        return builders[block.kind](block)

    def _read_act(self, block: Block) -> None:
        parts = block.args.split()
        if len(parts) < 2:
            raise RoteiroError(":::ato exige NOME COR e, se quiser, o título visível")
        self._act = parts[0].upper()
        self._accent = require_slide_accent(parts[1])
        self._act_name = " ".join(parts[2:]) or self._act
        self._modo = block.one("modo", "assistir")

    def _slide(self, block: Block, inner: str, *, section_style: str = "", silent: bool = False, wide: bool = False) -> str:
        name = block.one("nome", self._act_name)
        css = "slide slide--silent" if silent else "slide"
        style = f" {section_style}" if section_style else ""
        width = "1780px" if wide else "1680px"
        reveal_style = (
            "position:relative;z-index:2;text-align:center;width:100%;max-width:1500px;margin:0 auto;"
            if silent
            else f"position:relative;z-index:2;width:100%;max-width:{width};margin:0 auto;"
        )
        aurora = "" if silent else f'<div class="aurora aurora--{self._accent}" aria-hidden="true"><b></b></div>\n    '
        ghost = ""
        if fantasma := block.one("fantasma", ""):
            ghost = f'<div class="rtw-ghost" aria-hidden="true">{attr(fantasma)}</div>\n    '
        return (
            f'  <section class="{css}" data-act="{attr(self._act)}" data-act-name="{attr(name)}" '
            f'data-accent="{self._accent}" data-mode="{attr(self._modo)}"{style}>\n'
            f"    {aurora}{ghost}"
            f'<div class="reveal" style="{reveal_style}">\n'
            f"{inner}\n"
            f"    </div>\n"
            f"  </section>"
        )

    def _titulo(self, block: Block) -> str:
        items = "\n".join(self._spine_item(raw) for raw in block.many("ato-item"))
        contracts = "\n".join(self._contract(raw) for raw in block.many("contrato"))
        presenter = ""
        if nome := block.one("apresentador", self._meta.get("apresentador", "")):
            cargo = rich(block.one("cargo", self._meta.get("cargo", "")))
            presenter = (
                '        <div class="presenter"><div>'
                f'<div class="p-name">{rich(nome)}</div><div class="p-role">{cargo}</div>'
                "</div></div>\n"
            )
        quote = ""
        if citacao := block.one("citacao", ""):
            segunda = block.one("citacao2", "")
            br = f"<br>{rich(segunda)}" if segunda else ""
            quote = f"""
      <div style="max-width:1680px;margin:0 auto;width:100%;">
        <div class="pullquote" style="max-width:1180px;">
          <p class="pq-text">{rich(citacao)}{br}</p>
          <div class="pq-attr">
            <span class="pq-dash" aria-hidden="true"></span>
            <span class="pq-who">{rich(block.one("quem", "A regra da semana"))}</span>
            <span class="pq-sep" aria-hidden="true">◆</span>
            <span class="pq-gloss">{rich(block.one("glosa", ""))}</span>
          </div>
        </div>
      </div>"""
        nota = f'<p class="ts-note">{rich(block.one("nota", ""))}</p>' if block.one("nota", "") else ""
        inner = f"""
      <div style="max-width:1680px;margin:0 auto;">
        <span class="tag" style="--tag-c:var(--{self._accent});">{rich(block.one("tag"))}</span>
      </div>
      <div class="title-grid" style="margin-top:clamp(14px,2.3vh,26px);">
        <div>
          <div class="title-rule" aria-hidden="true"></div>
          <h1 class="slide__display" style="font-size:clamp(30px,4.8vw,68px);letter-spacing:-1.5px;line-height:0.9;">{rich(block.one("titulo"))}<br><span style="color:var(--{self._accent});">{rich(block.one("destaque"))}</span></h1>
          <p class="title-sub">{rich(block.one("lede"))}</p>
        </div>
        <div>
          <span class="tag" style="--tag-c:var(--silver);margin-bottom:clamp(11px,1.8vh,19px);">{rich(block.one("sumario", "Atos · o roteiro"))}</span>
          <ol class="ts-spine">
{items}
          </ol>
          {nota}
        </div>
      </div>
      {quote}
      <div class="title-foot">
{presenter}        <div class="contract">
{contracts}
        </div>
      </div>"""
        style = 'style="justify-content:center;padding-top:clamp(40px,5.4vh,64px);padding-bottom:clamp(50px,6.6vh,78px);"'
        return self._slide(block, inner, section_style=style)

    def _spine_item(self, raw: str) -> str:
        number, color, name, job = pipes(raw, 4)
        require_slide_accent(color)
        return (
            f'            <li class="ts-item" style="--c:var(--{color});">'
            f'<span class="ts-dot" aria-hidden="true"></span><div>'
            f'<div class="ts-head"><span class="ts-n">{attr(number)}</span><span class="ts-name">{rich(name)}</span></div>'
            f'<div class="ts-job">{rich(job)}</div></div></li>'
        )

    def _contract(self, raw: str) -> str:
        color, key, value = pipes(raw, 3)
        require_slide_accent(color)
        return (
            f'          <div class="ct" style="--ck:var(--{color});">'
            f'<span class="ct-k">{rich(key)}</span><span class="ct-v">{rich(value)}</span></div>'
        )

    def _divisor(self, block: Block) -> str:
        color = require_slide_accent(block.one("cor", self._accent))
        rows = "\n".join(self._rail(raw, index) for index, raw in enumerate(block.many("trilha")))
        inner = f"""
      <div class="cols" style="--cols:1.05fr 0.95fr;align-items:center;gap:clamp(24px,3.4vw,72px);">
        <div>
          <span class="tag" style="--tag-c:var(--{color});">{rich(block.one("tag"))}</span>
          <div class="act-num" style="--an-c:var(--{color});margin-top:clamp(6px,1.2vh,14px);">{attr(block.one("numero"))}</div>
          <h2 class="h2" style="margin-top:clamp(4px,0.8vh,10px);">{rich(block.one("titulo"))}<br><span style="color:var(--{color});">{rich(block.one("destaque"))}</span></h2>
          <p class="lede" style="max-width:54ch;margin-top:clamp(14px,2.4vh,24px);">{rich(block.one("lede"))}</p>
        </div>
        <div>
          <span class="tag" style="--tag-c:var(--silver);margin-bottom:clamp(9px,1.5vh,15px);">{rich(block.one("trilha-rotulo", "A sequência"))}</span>
          <ul class="wkrail">
{rows}
          </ul>
        </div>
      </div>"""
        style = 'style="justify-content:center;align-items:flex-start;text-align:left;"'
        return self._slide(block, inner, section_style=style, wide=True)

    def _rail(self, raw: str, index: int) -> str:
        number, mode, seat, job = pipes(raw, 4)
        if mode == "now":
            return (
                '            <li class="wkr wkr--now"><span class="wkr-d">'
                f"{attr(number)}</span><div class=\"wkr-body\"><div class=\"wkr-seat\">{rich(seat)}"
                f'<span class="wkr-now-tag">agora</span></div><div class="wkr-job">{rich(job)}</div></div></li>'
            )
        require_slide_accent(mode)
        opacity = f"{max(0.5, 0.92 - index * 0.12):.2f}"
        return (
            f'            <li class="wkr" style="--wk-c:var(--{mode});opacity:{opacity};">'
            f'<span class="wkr-d">{attr(number)}</span><div class="wkr-body">'
            f'<div class="wkr-seat">{rich(seat)}</div><div class="wkr-job">{rich(job)}</div></div></li>'
        )

    def _cards(self, block: Block) -> str:
        color = require_slide_accent(block.one("cor", self._accent))
        items = block.many("item")
        if not 1 <= len(items) <= 4:
            raise RoteiroError(":::cards precisa de 1 a 4 item")
        cards = "\n".join(self._card(raw) for raw in items)
        callout = self._callout(block.one("chamada", ""))
        gradient = _GRADIENT[color]
        wrapped = cards if len(items) == 1 else f'      <div class="{_GRID[len(items)]}">\n{cards}\n      </div>'
        inner = f"""
      <span class="tag" style="--tag-c:var(--{color});">{rich(block.one("tag"))}</span>
      <h2 class="slide__heading" style="margin:clamp(10px,1.6vh,16px) 0 clamp(16px,2.6vh,28px);">{rich(block.one("titulo"))}<br><span class="{gradient}">{rich(block.one("destaque"))}</span></h2>
      <p class="slide__body" style="max-width:68ch;margin-bottom:clamp(18px,2.8vh,30px);">{rich(block.one("corpo", ""))}</p>
      {wrapped}
      {callout}"""
        saved = self._accent
        self._accent = color
        slide = self._slide(block, inner)
        self._accent = saved
        return slide

    def _card(self, raw: str) -> str:
        color, label, title, text = pipes(raw, 4)
        require_slide_accent(color)
        return (
            f'        <div class="card {color} card--flow"><div class="card-inner">'
            f'<span class="tag" style="--tag-c:var(--{color});">{rich(label)}</span>'
            f'<h3 class="db-h grad">{rich(title)}</h3><p class="db-p">{rich(text)}</p>'
            "</div></div>"
        )

    def _callout(self, raw: str) -> str:
        if not raw:
            return ""
        color, kicker, body = pipes(raw, 3)
        require_slide_accent(color)
        return (
            f'<div class="callout {color}" style="margin-top:clamp(18px,3vh,30px);">'
            f'<div class="co-kicker">{rich(kicker)}</div><div class="co-body">{rich(body)}</div></div>'
        )

    def _terminal(self, block: Block) -> str:
        color = require_slide_accent(block.one("cor", self._accent))
        badge = ""
        if selo := block.one("selo", ""):
            badge = f'<div style="margin-top:clamp(16px,2.6vh,28px);"><span class="vr-badge {color}">{attr(selo)}</span></div>'
        kicker_class = "kicker" if color == "accent" else f"kicker {color}"
        inner = f"""
      <div class="cols" style="--cols:0.9fr 1.1fr;align-items:center;gap:clamp(24px,3.2vw,64px);">
        <div>
          <span class="{kicker_class}">{rich(block.one("kicker"))}</span>
          <h2 class="h2">{rich(block.one("titulo"))}<br><span class="{_GRADIENT[color]}">{rich(block.one("destaque"))}</span></h2>
          <p class="lede" style="max-width:48ch;margin-top:clamp(14px,2.4vh,24px);">{rich(block.one("lede"))}</p>
          {badge}
        </div>
        <div class="cmac">
          <div class="cmac-bar">
            <div class="cmac-dots" aria-hidden="true"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i></div>
            <span class="cmac-title">{attr(block.one("prompt", "~/projeto · bash"))}</span>
          </div>
          <div class="cmac-body cmac-green"><pre class="cmac-pre">{_paint_terminal(block.one("comando"))}</pre></div>
        </div>
      </div>"""
        saved = self._accent
        self._accent = color
        slide = self._slide(block, inner)
        self._accent = saved
        return slide

    def _codigo(self, block: Block) -> str:
        color = require_slide_accent(block.one("cor", self._accent))
        language = attr(block.one("lang", "txt"))
        inner = f"""
      <span class="tag" style="--tag-c:var(--{color});">{rich(block.one("tag"))}</span>
      <h2 class="slide__heading" style="margin:clamp(10px,1.6vh,16px) 0 clamp(16px,2.6vh,28px);">{rich(block.one("titulo"))}<br><span class="{_GRADIENT[color]}">{rich(block.one("destaque"))}</span></h2>
      <pre class="code-block" data-lang="{language}">{_paint_code(block.one("codigo"))}</pre>"""
        saved = self._accent
        self._accent = color
        slide = self._slide(block, inner)
        self._accent = saved
        return slide

    def _relogio(self, block: Block) -> str:
        color = require_slide_accent(block.one("cor", self._accent))
        inner = f"""
      <span class="kicker">{attr(block.one("tick"))}</span>
      <h2 class="h2" style="margin-top:clamp(12px,2vh,20px);">{rich(block.one("tese"))}</h2>
      <pre class="code-block" data-lang="bash">{html.escape(block.one("comando"))}</pre>
      <p class="lede" style="max-width:62ch;margin-top:clamp(14px,2.4vh,24px);">{rich(block.one("observavel"))}</p>"""
        saved = self._accent
        self._accent = color
        slide = self._slide(block, inner)
        self._accent = saved
        return slide

    def _executar(self, block: Block) -> str:
        steps = block.many("passo")
        if not steps:
            raise RoteiroError(":::executar precisa de ao menos um passo")
        items = "\n".join(f"        <li>{rich(item)}</li>" for item in steps)
        inner = f"""
      <span class="kicker">executar</span>
      <h2 class="h2" style="margin-top:clamp(12px,2vh,20px);">{rich(block.one("titulo"))}</h2>
      <ol class="slide__body" style="max-width:68ch;">
{items}
      </ol>
      <p class="lede" style="max-width:62ch;">{rich(block.one("prova"))}</p>"""
        return self._slide(block, inner)

    def _fecho(self, block: Block) -> str:
        color = require_slide_accent(block.one("cor", self._accent))
        saved = self._accent
        self._accent = color
        inner = f"""
      <span class="tag" style="--tag-c:var(--{color});">{rich(block.one("tag"))}</span>
      <h2 class="slide__display" style="margin-top:clamp(18px,2.8vh,30px);font-size:clamp(48px,8vw,116px);">{rich(block.one("titulo"))}<br><span class="{_GRADIENT[color]}">{rich(block.one("destaque"))}</span></h2>
      <p class="slide__body" style="max-width:60ch;margin:clamp(18px,3vh,32px) auto 0;">{rich(block.one("corpo"))}</p>
      <div style="margin-top:clamp(28px,4.6vh,50px);display:flex;justify-content:center;align-items:center;gap:clamp(12px,1.6vw,24px);flex-wrap:wrap;">
        {_steps(block.one("passos"))}
      </div>"""
        slide = self._slide(block, inner, silent=True)
        self._accent = saved
        return slide


def _paint_terminal(source: str) -> str:
    rows: list[str] = []
    for line in source.splitlines():
        safe = html.escape(line, quote=False)
        if safe.startswith("#"):
            rows.append(f'<span class="tm-c">{safe}</span>')
        elif safe.startswith("$"):
            rows.append(f'<span class="tm-k">$</span> {safe[1:].lstrip()}')
        else:
            painted = re.sub(r"\bMATCHED\b", '<span class="tm-s">MATCHED</span>', safe)
            rows.append(re.sub(r"\b\d+(?:\.\d+)?\b", r'<span class="tm-n">\g<0></span>', painted))
    return "\n".join(rows)


def _paint_code(source: str) -> str:
    rows: list[str] = []
    for line in source.splitlines():
        safe = html.escape(line, quote=False)
        if safe.lstrip().startswith("#"):
            rows.append(f'<span class="c">{safe}</span>')
        else:
            rows.append(re.sub(r"^(\s*)([\w.-]+)(:)", r'\1<span class="k">\2</span>\3', safe, count=1))
    return "\n".join(rows)


def _steps(spec: str) -> str:
    chunks = [part.strip() for part in spec.split("→")]
    pieces: list[str] = []
    for index, chunk in enumerate(chunks):
        hot = chunk.startswith("*") and chunk.endswith("*") and len(chunk) > 2
        label = chunk[1:-1].strip() if hot else chunk
        css = "tom-step hot" if hot else "tom-step"
        pieces.append(f'<span class="{css}">{rich(label)}</span>')
        if index < len(chunks) - 1:
            pieces.append('<span class="tom-arrow">→</span>')
    return "".join(pieces)
