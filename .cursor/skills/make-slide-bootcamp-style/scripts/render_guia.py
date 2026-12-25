"""Renderiza os blocos de um roteiro guia: hero, sumário, seções e rodapé."""

from __future__ import annotations

import html
import math
from pathlib import Path

from roteiro import Block, Roteiro, RoteiroError, attr, pipes, require_accent, rich

_GRID = {1: "one", 2: "two", 3: "three", 4: "four"}

# Master class Agent Harness — camadas em órbita elíptica (1 = mais interna).
def _ellipse_orbit_path(cx: float, cy: float, rx: float, ry: float, start_rad: float) -> str:
    px = cx + rx * math.cos(start_rad)
    py = cy + ry * math.sin(start_rad)
    px2 = cx + rx * math.cos(start_rad + math.pi)
    py2 = cy + ry * math.sin(start_rad + math.pi)
    return (
        f"M {px:.2f} {py:.2f} "
        f"A {rx:.2f} {ry:.2f} 0 1 0 {px2:.2f} {py2:.2f} "
        f"A {rx:.2f} {ry:.2f} 0 1 0 {px:.2f} {py:.2f}"
    )


_HARNESS_LAYERS: tuple[tuple[int, str, str, str, str], ...] = (
    (1, "Orquestração", "purple", "01-orquestracao.html", "Ordem do fluxo, recibo e painel."),
    (2, "Contexto", "cyan", "02-contexto.html", "Pacote certo por fase e passagem."),
    (3, "Memória", "accent", "03-memoria.html", "Lições entre sessões, com carimbo."),
    (4, "Ferramentas", "gold", "04-ferramentas.html", "Contrato, conferência e MCP sob demanda."),
    (5, "Confiabilidade", "green", "05-confiabilidade.html", "Retomar sem repetir o efeito."),
    (6, "Avaliação", "cyan", "06-avaliacao.html", "Prova offline e juiz no fechamento."),
    (7, "Custo", "silver", "07-custo.html", "Contador local de turnos e minutos."),
    (8, "Governança", "red", "08-governanca.html", "Freio de shell e três estados honestos."),
)


class GuiaRenderer:
    def __init__(self, embed_root: Path | None = None) -> None:
        self._embed_root = embed_root

    def render(self, roteiro: Roteiro) -> str:
        hero = ""
        hero_block: Block | None = None
        toc: list[tuple[str, str]] = []
        sections: list[str] = []
        bucket: list[str] = []
        open_id: str | None = None

        def close() -> None:
            nonlocal bucket, open_id
            if open_id is None:
                return
            body = "\n".join(bucket)
            sections.append(f'<section id="{attr(open_id)}">\n<div class="shell">\n{body}\n</div>\n</section>')
            bucket = []

        for block in roteiro.blocks:
            if block.kind == "hero":
                hero_block = block
                hero = self._hero(block)
                continue
            if block.kind in {"secao", "estudo", "faixa"}:
                close()
                open_id = block.args.split()[0] if block.args else ""
                if not open_id:
                    raise RoteiroError(f":::{block.kind} exige um id, como :::secao conceito")
                toc.append((open_id, f"{block.one('num')} · {block.one('toc')}"))
                bucket.append(self._head(block))
                if paragraphs := block.many("p"):
                    bucket.append(self._prose(paragraphs))
                continue
            if open_id is None:
                raise RoteiroError(f":::{block.kind} precisa estar depois de uma seção")
            bucket.append(self._component(block))
        close()
        if not hero:
            raise RoteiroError("guia exige :::hero")
        if not sections:
            raise RoteiroError("guia sem seções")
        camadas_map = self._camadas_map(hero_block) if hero_block else ""
        main = "\n\n".join(sections)
        parts = [hero]
        if camadas_map:
            parts.append(camadas_map)
        parts.extend([self._toc(toc), f"<main>\n\n{main}\n\n</main>", self._footer(roteiro)])
        return "\n\n".join(parts)

    def _hero(self, block: Block) -> str:
        return f"""<header class="hero">
  <div class="shell hero-grid">
    <div>
      <span class="tag">{rich(block.one("tag"))}</span>
      <div class="eyebrow">{rich(block.one("eyebrow"))}</div>
      <h1>{rich(block.one("titulo"))}<br><span>{rich(block.one("destaque"))}</span></h1>
      <p class="lede">{rich(block.one("lede"), "strong")}</p>
      <div class="quote">
        <b>“{rich(block.one("citacao"))}”</b>
        <span>{rich(block.one("glosa"))}</span>
      </div>
    </div>
    <aside class="hero-card">
      <div class="k">tempo de leitura estimado</div>
      <div class="n" id="readtime">≈ 10 min</div>
      <p>{rich(block.one("leitura", "Leitura contínua, pensada para revisão depois da aula."), "strong")}</p>
      <div class="meta">
        <div class="m"><div class="mk">Papel</div><div class="mv">{rich(block.one("papel"))}</div></div>
        <div class="m"><div class="mk">Lentes</div><div class="mv">{rich(block.one("lentes"))}</div></div>
        <div class="m"><div class="mk">Limite</div><div class="mv">{rich(block.one("limite"))}</div></div>
      </div>
      {self._ritmo(block)}
    </aside>
  </div>
</header>"""

    def _toc(self, entries: list[tuple[str, str]]) -> str:
        links = "\n  ".join(f'<a href="#{attr(anchor)}">{rich(label)}</a>' for anchor, label in entries)
        return f'<nav class="toc" aria-label="Sumário">\n  {links}\n</nav>'

    def _head(self, block: Block) -> str:
        color = block.one("cor", "")
        kicker_style = f' style="color:var(--{require_accent(color)})"' if color else ""
        return f"""  <div class="section-head">
    <div class="num">{attr(block.one("num"))}</div>
    <div>
      <div class="kicker"{kicker_style}>{rich(block.one("kicker"))}</div>
      <h2>{rich(block.one("titulo"))}</h2>
      <p class="intro">{rich(block.one("intro"), "strong")}</p>
    </div>
  </div>"""

    def _prose(self, paragraphs: list[str]) -> str:
        body = "\n    ".join(f"<p>{rich(paragraph, 'strong')}</p>" for paragraph in paragraphs)
        return f'  <div class="prose">\n    {body}\n  </div>'

    def _component(self, block: Block) -> str:
        builders = {
            "cards": self._cards,
            "chamada": self._chamada,
            "fluxo": self._fluxo,
            "tabela": self._tabela,
            "linha": self._linha,
            "trilho": self._trilho,
            "par": self._par,
            "checagem": self._checagem,
            "prosa": self._prosa_block,
            "imagine": self._imagine,
            "leve": self._leve,
            "conceito": self._conceito,
            "caso": self._caso,
            "beat": self._beat,
            "painel": self._painel,
            "codigo": self._codigo,
            "figura": self._figura,
            "embed": self._embed,
        }
        if block.kind not in builders:
            raise RoteiroError(f"bloco de guia desconhecido: :::{block.kind}")
        return builders[block.kind](block)

    def _prosa_block(self, block: Block) -> str:
        return self._prose(block.many("p"))

    def _camadas_map(self, block: Block) -> str:
        raw = block.one("camada", "").strip()
        if not raw:
            return ""
        try:
            current = int(raw)
        except ValueError:
            return ""
        if current < 1 or current > len(_HARNESS_LAYERS):
            return ""
        cx, cy = 300.0, 200.0
        svg: list[str] = [
            '<g class="orbit-tilt" transform="rotate(-18 300 200)">',
            f'<circle class="orbit-sun" cx="{cx}" cy="{cy}" r="20" />',
            f'<text class="orbit-sun-label" x="{cx}" y="{cy + 5}" text-anchor="middle">Agent loop</text>',
        ]
        rings: list[str] = []
        bodies: list[str] = []
        for num, name, color, _href, _desc in _HARNESS_LAYERS:
            rx = 36 + num * 24
            ry = rx * 0.36
            active = num == current
            ring_op = "0.92" if active else "0.22"
            ring_w = "2.4" if active else "1"
            dash = "" if active else ' stroke-dasharray="4 6"'
            rings.append(
                f'<ellipse class="orbit-ring{" orbit-ring--active" if active else ""}" '
                f'data-layer="{num}" cx="{cx}" cy="{cy}" rx="{rx:.1f}" ry="{ry:.1f}" '
                f'style="stroke:var(--{color});opacity:{ring_op};stroke-width:{ring_w}px"{dash} />'
            )
            angle = math.radians(-68 + (num - 1) * 31)
            px = cx + rx * math.cos(angle)
            py = cy + ry * math.sin(angle)
            node_r = 9 if active else 5
            node_cls = "orbit-node orbit-node--active" if active else "orbit-node"
            label_dy = -(14 if active else 11)
            if active:
                label_text = f"{num} · {rich(name)}"
                label_cls = "orbit-active-label"
            else:
                label_text = str(num)
                label_cls = "orbit-node-label"
            motion_path = _ellipse_orbit_path(cx, cy, rx, ry, angle)
            dur = 52 + num * 9
            # animateMotion define a posição — transform inicial duplicava e jogava os planetas fora.
            bodies.append(
                f'<g class="orbit-body" data-layer="{num}" '
                f'data-x="{px:.1f}" data-y="{py:.1f}">'
                f'<animateMotion dur="{dur}s" repeatCount="indefinite" '
                f'calcMode="linear" path="{motion_path}" />'
                f'<circle class="{node_cls}" cx="0" cy="0" r="{node_r}" '
                f'style="fill:var(--{color})" />'
                f'<text class="{label_cls}" x="0" y="{label_dy}" text-anchor="middle" '
                f'style="fill:var(--{color})">{label_text}</text>'
                f"</g>"
            )
        svg.extend(rings)
        svg.extend(bodies)
        svg.append("</g>")
        body = "\n          ".join(svg)
        legend_rows: list[str] = []
        for num, name, color, href, desc in _HARNESS_LAYERS:
            active = num == current
            cls = "camada-leg camada-leg--active" if active else "camada-leg"
            legend_rows.append(
                f'<li class="{cls}" style="--lc:var(--{color})">'
                f'<a href="{attr(href)}"><span class="cl-n">{num}</span>'
                f"<span class=\"cl-t\">{rich(name)}</span>"
                f'<span class="cl-d">{rich(desc)}</span></a></li>'
            )
        legend = "\n        ".join(legend_rows)
        layer_name = _HARNESS_LAYERS[current - 1][1]
        return f"""<section class="camadas-map" aria-labelledby="camadas-map-title">
  <div class="shell camadas-map-grid">
    <div class="camadas-map-viz">
      <p class="camadas-map-kicker">Mapa do harness</p>
      <h2 id="camadas-map-title">As 8 camadas em órbita</h2>
      <p class="camadas-map-tagline">Quase todo o valor fica <strong>ao redor</strong> do loop do agente — não só no modelo.</p>
      <figure class="orbit-figure orbit-figure--motion">
        <svg viewBox="0 0 600 400" role="img" aria-label="Oito órbitas elípticas; camada {current} em destaque">
          {body}
        </svg>
        <figcaption>Você está na <strong>camada {current} de 8</strong> — {rich(layer_name)}</figcaption>
      </figure>
    </div>
    <ol class="camadas-legend" aria-label="Lista das camadas">
        {legend}
    </ol>
  </div>
</section>"""

    def _ritmo(self, block: Block) -> str:
        steps = block.many("ritmo")
        if not steps:
            return ""
        cells = "\n        ".join(self._ritmo_cell(raw) for raw in steps)
        return f'<div class="how">\n        {cells}\n      </div>'

    def _ritmo_cell(self, raw: str) -> str:
        color, label, text = pipes(raw, 3)
        require_accent(color)
        return f'<div style="--hc:var(--{color})"><b>{rich(label)}</b>{rich(text)}</div>'

    def _imagine(self, block: Block) -> str:
        color = require_accent(block.one("cor"))
        return (
            f'  <div class="imagine" style="--c:var(--{color})"><div class="ic">◆</div><div>'
            f'<div class="il">Imagine</div><p>{rich(block.one("cena"), "strong")}</p></div></div>'
        )

    def _conceito(self, block: Block) -> str:
        return self._labeled("Por dentro.", block)

    def _caso(self, block: Block) -> str:
        return self._labeled(block.one("rotulo", "Na planta."), block)

    def _labeled(self, label: str, block: Block) -> str:
        items = block.many("p")
        if not items:
            raise RoteiroError(f":::{block.kind} precisa de ao menos um p")
        parts: list[str] = []
        safe_label = html.escape(label)
        for index, item in enumerate(items):
            prefix = f"<strong>{safe_label}</strong> " if index == 0 else ""
            parts.append(f"<p>{prefix}{rich(item)}</p>")
        body = "\n    ".join(parts)
        return f'  <div class="prose">\n    {body}\n  </div>'

    def _beat(self, block: Block) -> str:
        number = html.escape(block.args.strip() or "00")
        badge = ""
        if seal := block.one("selo", ""):
            badge = f'<span class="tag" style="--tag-c:var(--gold);margin-left:auto;">{rich(seal)}</span>'
        command = html.escape(block.one("comando"))
        return (
            f'  <details class="beat">\n'
            f'    <summary><span class="bn">{number}</span><span class="bt">{rich(block.one("titulo"))}</span>{badge}</summary>\n'
            f'    <p class="why"><strong>Por quê.</strong> {rich(block.one("porque"))}</p>\n'
            f'    <pre class="cmd">{command}</pre>\n'
            f'    <p class="proof"><strong>Prova.</strong> {rich(block.one("prova"))}</p>\n'
            f'    <p class="fail"><strong>Se falhar.</strong> {rich(block.one("se_falhar"))}</p>\n'
            f"  </details>"
        )

    def _leve(self, block: Block) -> str:
        color = require_accent(block.one("cor"))
        return (
            f'  <div class="takeaway" style="--c:var(--{color})"><div class="tl">Leve daqui</div>'
            f'<div class="tv">{rich(block.one("frase"), "strong")}</div></div>'
        )

    def _painel(self, block: Block) -> str:
        color = block.one("cor", "")
        style = f' style="color:var(--{require_accent(color)})"' if color else ""
        return (
            f'  <div class="panel">\n    <div class="kicker"{style}>{rich(block.one("kicker"))}</div>\n'
            f"{self._prose(block.many('p'))}\n  </div>"
        )

    def _figura(self, block: Block) -> str:
        src = block.one("src")
        alt = block.one("alt", "Figura")
        legenda = block.one("legenda", "")
        cap = (
            f'    <figcaption class="fig-cap">{rich(legenda)}</figcaption>\n'
            if legenda.strip()
            else ""
        )
        return (
            f'  <figure class="fig">\n'
            f'    <img src="{attr(src)}" alt="{attr(alt)}" loading="lazy" decoding="async"/>\n'
            f"{cap}  </figure>"
        )

    def _embed(self, block: Block) -> str:
        """Incorpora HTML externo (ex.: live.html) — inline via srcdoc para abrir o guia em qualquer pasta."""
        arquivo = block.one("arquivo")
        alt = block.one("alt", "Painel embutido")
        legenda = block.one("legenda", "")
        mode = block.one("inline", "sim").strip().lower()
        use_inline = mode in {"sim", "yes", "true", "1", "inline"}
        root = self._embed_root or Path(".")
        path = (root / arquivo).resolve()
        if not path.is_file():
            raise RoteiroError(f":::embed arquivo não encontrado: {path}")
        cap = (
            f'    <figcaption class="fig-cap">{rich(legenda)}</figcaption>\n'
            if legenda.strip()
            else ""
        )
        if use_inline:
            doc = path.read_text(encoding="utf-8")
            srcdoc = html.escape(doc, quote=True)
            frame = (
                f'    <iframe class="fig-live" title="{attr(alt)}" '
                f'srcdoc="{srcdoc}" loading="lazy" '
                f'sandbox="allow-same-origin"></iframe>\n'
            )
        else:
            src = block.one("src")
            frame = (
                f'    <iframe class="fig-live" title="{attr(alt)}" '
                f'src="{attr(src)}" loading="lazy"></iframe>\n'
            )
        return f'  <figure class="fig fig-embed">\n{frame}{cap}  </figure>'

    def _codigo(self, block: Block) -> str:
        title = block.one("titulo", "").strip()
        lang = block.one("lang", "").strip()
        head = ""
        if title or lang:
            label = html.escape(title) if title else "Código"
            lang_bit = (
                f' <span class="snip-lang">{html.escape(lang)}</span>' if lang else ""
            )
            head = f'  <div class="snip-head">{label}{lang_bit}</div>\n'
        body = html.escape(block.one("codigo"))
        return f'{head}  <pre class="snip">{body}</pre>'

    def _cards(self, block: Block) -> str:
        items = block.many("item")
        if not 1 <= len(items) <= 4:
            raise RoteiroError(":::cards precisa de 1 a 4 item")
        cards = "\n".join(self._card(raw) for raw in items)
        callout = self._callout(block.one("chamada", ""))
        extra = f"\n  {callout}" if callout else ""
        if len(items) == 1:
            return f"{cards}{extra}"
        return f'  <div class="{_GRID[len(items)]}">\n{cards}\n  </div>{extra}'

    def _card(self, raw: str) -> str:
        color, label, title, text = pipes(raw, 4)
        require_accent(color)
        return (
            f'    <article class="card" style="--c:var(--{color})">'
            f'<div class="label">{rich(label)}</div><h3>{rich(title)}</h3><p>{rich(text, "strong")}</p></article>'
        )

    def _chamada(self, block: Block) -> str:
        return f"  {self._callout(block.one('spec') if 'spec' in block.fields else _chamada_spec(block))}"

    def _callout(self, raw: str) -> str:
        if not raw:
            return ""
        color, kicker, body = pipes(raw, 3)
        require_accent(color)
        return (
            f'<div class="callout" style="--c:var(--{color})">'
            f'<div class="ck">{rich(kicker)}</div><div class="cv">{rich(body, "strong")}</div></div>'
        )

    def _fluxo(self, block: Block) -> str:
        items = block.many("item")
        if not items:
            raise RoteiroError(":::fluxo exige item")
        passes = "\n".join(self._pass(raw) for raw in items)
        return f'  <div class="flow" style="--steps:{len(items)}">\n{passes}\n  </div>'

    def _pass(self, raw: str) -> str:
        hot, color, code, title, text = pipes(raw, 5)
        require_accent(color)
        css = "pass hot" if hot == "hot" else "pass"
        return (
            f'    <div class="{css}" style="--pc:var(--{color})"><div class="pn">{rich(code)}</div>'
            f'<div class="pt">{rich(title)}</div><div class="pd">{rich(text, "strong")}</div></div>'
        )

    def _tabela(self, block: Block) -> str:
        headers = "".join(f"<th>{rich(cell)}</th>" for cell in _cells(block.one("cabecalho")))
        rows = "\n      ".join(self._row(raw) for raw in block.many("linha"))
        return f"""  <table class="matrix">
    <thead><tr>{headers}</tr></thead>
    <tbody>
      {rows}
    </tbody>
  </table>"""

    def _row(self, raw: str) -> str:
        cells = "".join(f"<td>{rich(cell, 'strong')}</td>" for cell in _cells(raw))
        return f"<tr>{cells}</tr>"

    def _linha(self, block: Block) -> str:
        items = "\n".join(self._milestone(raw) for raw in block.many("item"))
        return f'  <div class="timeline">\n{items}\n  </div>'

    def _milestone(self, raw: str) -> str:
        color, when, title, text = pipes(raw, 4)
        require_accent(color)
        return (
            f'    <div class="ti" style="--tc:var(--{color})"><div class="time">{rich(when)}</div>'
            f'<div class="title">{rich(title)}</div><div class="desc">{rich(text, "strong")}</div></div>'
        )

    def _trilho(self, block: Block) -> str:
        rows = "\n".join(self._rail(raw) for raw in block.many("item"))
        return f'  <div class="rail">\n{rows}\n  </div>'

    def _rail(self, raw: str) -> str:
        number, name, text = pipes(raw, 3)
        return (
            f'    <div class="rr"><div class="rnum">{attr(number)}</div>'
            f'<div class="rname">{rich(name)}</div><div class="rdesc">{rich(text, "strong")}</div></div>'
        )

    def _par(self, block: Block) -> str:
        return f'  <div class="two">\n    {self._bullet_card(block.one("esquerda"))}\n    {self._bullet_card(block.one("direita"))}\n  </div>'

    def _bullet_card(self, raw: str) -> str:
        parts = [part.strip() for part in raw.split("|")]
        if len(parts) < 4:
            raise RoteiroError(f"card do :::par precisa de cor, rótulo, título e ao menos um item: {raw}")
        color, label, title, *bullets = parts
        require_accent(color)
        items = "".join(f"<li>{rich(bullet, 'strong')}</li>" for bullet in bullets)
        return (
            f'<article class="card" style="--c:var(--{color})"><div class="label">{rich(label)}</div>'
            f"<h3>{rich(title)}</h3><ul>{items}</ul></article>"
        )

    def _checagem(self, block: Block) -> str:
        questions = block.many("item")
        answers = block.many("resp")
        if answers and len(answers) != len(questions):
            raise RoteiroError(
                f":::checagem: {len(questions)} item(s) e {len(answers)} resp(s) — precisa parear"
            )
        if answers:
            rows = "\n".join(
                self._chk_reveal(q, a) for q, a in zip(questions, answers, strict=True)
            )
            grid = "check check-reveal"
        else:
            rows = "\n".join(
                f'    <div class="chk"><div class="box">✓</div><div>{rich(item, "strong")}</div></div>'
                for item in questions
            )
            grid = "check"
        callout = self._callout(block.one("chamada", ""))
        extra = f"\n  {callout}" if callout else ""
        return f'  <div class="{grid}">\n{rows}\n  </div>{extra}'

    def _chk_reveal(self, question: str, answer: str) -> str:
        return (
            '    <details class="chk-reveal">\n'
            '      <summary>\n'
            '        <span class="chk-toggle" aria-hidden="true">+</span>\n'
            f'        <span class="chk-q">{rich(question, "strong")}</span>\n'
            "      </summary>\n"
            f'      <div class="chk-a">{rich(answer, "strong")}</div>\n'
            "    </details>"
        )

    def _footer(self, roteiro: Roteiro) -> str:
        big = roteiro.meta.get("rodape", roteiro.meta["titulo"])
        closing = roteiro.meta.get("fechamento", "")
        sources = roteiro.meta.get("fontes", "")
        return f"""<footer class="footer">
<div class="shell">
  <div class="big">{rich(big)}</div>
  <p>{rich(closing, "strong")}</p>
  <div class="sources">{rich(sources, "strong")}</div>
</div>
</footer>"""


def _cells(raw: str) -> list[str]:
    return [cell.strip() for cell in raw.split("|")]


def _chamada_spec(block: Block) -> str:
    """Aceita `chamada: cor | rótulo | texto` num bloco :::chamada sem a chave spec."""
    if block.args:
        return block.args
    raise RoteiroError(":::chamada exige `cor | rótulo | texto` nos argumentos ou no campo spec")
