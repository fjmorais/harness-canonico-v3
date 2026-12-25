# Design system — Bootcamp Dark Factory

Extraído do deck `d1-archaeologist.html` e do guia `guia-leitura-dia1-dark-factory.html`, do repositório
do Bootcamp Dark Factory. A skill não depende desses arquivos: a referência local é `templates/deck.html` e `templates/guia.html`.
Os dois formatos compartilham a mesma identidade; mudam apenas os nomes de alguns tokens.

## Fonte única

As cores, as famílias e o film-grain vivem em `styles/shared.css`. `deck.css` e `guia.css` não redeclaram token.
`scripts/build.py` cola os dois CSS dentro do HTML, que continua sendo um arquivo só.

Dois cinzas de texto coexistem de propósito: `--text-dim` (#6e7a8c, 4.6:1) é o corpo do slide;
`--dim` (#8290a3, 6.2:1) é a prosa longa do guia. `--text-mute` (#4d5666, 2.7:1) e `--mute` são só micro-rótulo —
o `check_style.py` recusa usá-los em `.prose`, `.lede`, `.slide__body`, `.intro` ou `.db-p`, e recusa texto de corpo abaixo de 4.5:1.

Nomes do guia (`--display`, `--editorial`, `--body`, `--mono`, `--numeric`, `--surface3`, `--border2`, `--code`)
são aliases dos nomes do deck. Laranja (`--orange`) entra em componente do guia; não é acento de slide.

## Sumário

1. Fontes
2. Paleta e tokens
3. Escala tipográfica
4. Atmosfera (fundo vivo)
5. Superfícies e bordas
6. Motion
7. Mapa de cor semântica
8. Responsivo e impressão

## 1. Fontes

Sempre este `<link>` exato no `<head>` (com os dois `preconnect`):

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Fira+Code:wght@400;500;600;700&family=Instrument+Serif:ital@0;1&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
```

| Papel | Família | Uso |
|---|---|---|
| display | Instrument Serif (400) | h1, h2, h3, numerais gigantes, nomes |
| editorial | Newsreader | lede, prosa, descrições, citações (itálico) |
| body | DM Sans | fallback de UI |
| mono | Fira Code | tags, kickers, rótulos, código, HUD |
| numeric | Space Grotesk | métricas e números de destaque |

## 2. Paleta e tokens

### Deck (`--font-*`, `--text-dim`)

```css
--bg:#08080a; --surface:#111114; --surface2:#19191e; --surface-elevated:#222228;
--border:rgba(120,160,220,0.08); --border-bright:rgba(120,160,220,0.18);
--text:#eaedf2; --text-dim:#6e7a8c; --text-mute:#4d5666;
--accent:#4a9eff; --purple:#a78bfa; --cyan:#22d3ee; --green:#3fb950;
--gold:#d4af37; --red:#f85149; --orange:#ef9000; --silver:#b0bec5; --silver-bright:#cfd8dc;
--code-bg:#060608; --code-text:#c8d0dc; --rule:rgba(160,190,230,0.13);
--spring:cubic-bezier(0.32,0.72,0,1); --ease-out-expo:cubic-bezier(0.16,1,0.3,1);
--drift:cubic-bezier(0.45,0.05,0.55,0.95);
```

Cada cor tem uma variante `-dim` (mesma cor em `rgba(...,0.10)`), ex.: `--gold-dim`.

### Guia (nomes curtos)

```css
--bg:#08080a; --surface:#111114; --surface2:#19191e; --surface3:#222228;
--border:rgba(120,160,220,.10); --border2:rgba(120,160,220,.20);
--text:#eaedf2; --dim:#8290a3; --mute:#536071;
--display / --editorial / --body / --mono / --numeric   (famílias)
--code:#060608; --rule:rgba(160,190,230,.13);
```

> Não misture os dois vocabulários no mesmo arquivo: deck usa `--text-dim`/`--font-display`;
> guia usa `--dim`/`--display`.

### Glow das cores (para `box-shadow`)

| Cor | rgba glow |
|---|---|
| accent | `rgba(74,158,255,0.4)` |
| purple | `rgba(167,139,250,0.4)` |
| cyan | `rgba(34,211,238,0.4)` |
| green | `rgba(63,185,80,0.4)` |
| gold | `rgba(212,175,55,0.4)` |
| red | `rgba(248,81,73,0.4)` |
| silver | `rgba(176,190,197,0.35)` |

## 3. Escala tipográfica

| Elemento | Deck | Guia |
|---|---|---|
| Display / h1 | `.slide__display` clamp(56px,10vw,120px), lh .92 | `h1` clamp(56px,8vw,104px), lh .88 |
| Numeral de ato | `.act-num` clamp(120px,19vw,290px), gradiente | `.num` 112px, só contorno (`-webkit-text-stroke`) |
| Heading | `.slide__heading` clamp(36px,6vw,72px) · `.h2` clamp(28px,4.1vw,56px) | `h2` clamp(38px,5vw,62px) |
| Corpo | `.slide__body` / `.lede` Newsreader clamp(19px,2.1vw,25px) | `.prose` 18px lh 1.72, máx 78ch |
| Rótulo | `.tag`, `.kick`, `.slide__label` mono 9–14px, UPPER, ls 2–2.8px | `.kicker`, `.label`, `.ck` mono 9–11px |

Regras: `font-weight:400` em display; `letter-spacing` negativo em títulos grandes
(-0.5 a -2px); `text-wrap:balance` em headings; tamanhos sempre com `clamp()` no deck.

## 4. Atmosfera (fundo vivo)

Camadas, de baixo para cima — **obrigatórias nos dois formatos**:

1. **Film grain** — `body::after` com SVG `feTurbulence` em base64, `opacity:.035–.04`, `z-index:9999`.
2. **Aurora / orbs** — deck: `.atmosphere > .aurora > b` + `.aurora--{cor}` por slide; guia: `.atmo > .orb.o1/.o2/.o3`.
3. **Grid floor** — plano em perspectiva (`rotateX(64–65deg)`) com linhas `rgba(120,160,220,.06–.07)` e `mask-image` radial.
4. **Progress bar** — 2px fixa no topo, gradiente `accent→cyan` (deck) ou `purple→cyan→green` (guia), com glow.

## 5. Superfícies e bordas

- Raio: cards 18px · callouts 14px · code 12px · tags 3–5px · kicker pill 999px.
- Card padrão: `linear-gradient(180deg,rgba(255,255,255,.035–.05),transparent 40–45%), var(--surface)`
  + `inset 0 1px 0 rgba(255,255,255,.05)` + sombra longa `0 28–30px 60–70px -30/-42px #000`.
- Faixa de cor no topo do card (`::before`, 2–3px, com glow da cor).
- Divisórias: `1px solid var(--rule)`.

## 6. Motion

- Entrada (deck): `.reveal > *` sobe 28px + blur 6px → 0, `0.9s var(--ease-out-expo)`, stagger 60/140/220/…/620ms.
- Ambient: aurora drift 26–40s, `ambient-drift` 18s, pulse do kicker 2.6s.
- Hover de card: `translateY(-5px) scale(1.008)` + halo da cor + spotlight seguindo o ponteiro (`--px/--py`).
- **Sempre** incluir `@media (prefers-reduced-motion: reduce)` zerando animações/transições.

## 7. Mapa de cor semântica

| Cor | Significado recorrente |
|---|---|
| purple | Abertura, papel/assento, identidade do dia, Solutions Architect |
| accent (azul) | Sistema, arquitetura, fluxo, informação neutra |
| cyan | Ferramentas, agente, AI Engineer, setup, contexto |
| green | Prova, MATCHED, sucesso verificável, exit criteria |
| gold | Regra, contrato, espinha (Converge), passes, debrief |
| red | Fence, proibição, armadilha, falha |
| orange | Alerta secundário |
| silver | Metadado, registro, neutro |

## 8. Responsivo e impressão

- Deck: grids colapsam em `max-width:900px` (`.two-col/.three-col/.four-col`) e `1080px` (`.cols`, `.title-grid`); HUD e tracker somem < 900px.
- Guia: `max-width:920px` colapsa grids; `600px` reduz `h1` e `.shell`; `@media print` oculta atmosfera, progress e toc.
- Deck: cada slide é `height:100dvh` com `overflow:hidden` — conteúdo que não cabe deve virar dois slides.
