# Catálogo de componentes

O caminho normal é o roteiro em [roteiro.md](roteiro.md): `python scripts/build.py roteiro.md -o saida.html`.
Os snippets abaixo são o HTML que o gerador produz. Use-os para ajustar um slide à mão.
Todos os componentes já têm CSS nos templates (`templates/deck.html` e `templates/guia.html`).
Use **somente** estes. Um componente novo entra em `styles/deck.css` ou `styles/guia.css`,
com cor via custom property, e o `build.py` precisa rodar de novo.

## Sumário

- Deck: tipos de slide · tag · kicker · act-num · cards · callout · grids · ts-spine · wkrail · pullquote · contract · terminal · code-block · tom-steps · ghost word
- Guia: hero · toc · section-head · prose · callout · card · flow · timeline · matrix · rail · check · footer

---

## DECK

### Tipos de slide

| Tipo | Classe / estilo | Quando usar |
|---|---|---|
| Título | `.slide` + `.title-grid` + `.title-foot` | 1º slide: tag, título, sub, sumário dos atos, apresentador, contrato |
| Divisor de ato | `.slide` + `.cols` + `.act-num` | Abertura de cada ato (numeral gigante + lede + trilha) |
| Conteúdo | `.slide` padrão | 1 ideia: tag → heading → body → grid de cards → callout |
| Silencioso | `.slide.slide--silent` | Frase de impacto centralizada / encerramento |

Atributos obrigatórios em todo `<section class="slide">`:
`data-act="NOME_DO_ATO"` (MAIÚSCULO), `data-act-name="Título curto"`, `data-accent="<cor>"`.

### Tag (pill sólido)

```html
<span class="tag" style="--tag-c:var(--gold);">Ato 2 · contrato</span>
```

### Kicker (pill com ponto pulsante)

```html
<span class="kicker green">O que conta como prova</span>
```

### Divisor de ato

```html
<div class="cols" style="--cols:1.05fr 0.95fr;align-items:center;">
  <div>
    <span class="tag" style="--tag-c:var(--cyan);">Move 2 of 4 · Craft</span>
    <div class="act-num" style="--an-c:var(--cyan);">02</div>
    <h2 class="h2">Título do ato<br><span style="color:var(--cyan);">em duas linhas</span></h2>
    <p class="lede" style="max-width:54ch;">Lede com <b>a regra do ato</b>.</p>
  </div>
  <div><!-- wkrail ou ts-spine --></div>
</div>
```

### Card (double bezel)

```html
<div class="three-col">
  <div class="card gold card--flow">
    <div class="card-inner">
      <span class="tag" style="--tag-c:var(--gold);">Rótulo</span>
      <h3 class="db-h grad">Título do card</h3>
      <p class="db-p">Texto curto com <b>ênfase</b> e <code>path/</code>.</p>
    </div>
  </div>
  <!-- repita com .purple, .accent, .green, .cyan, .red, .silver -->
</div>
```

### Callout

```html
<div class="callout red">
  <div class="co-kicker">A regra</div>
  <div class="co-body">Frase única com <b>o ponto que não pode ser esquecido</b>.</div>
</div>
```

### Grids

`.two-col` · `.three-col` · `.four-col` · `.cols` (colunas livres via `--cols:1.2fr .8fr`).

### Trilha vertical numerada (`ts-spine`) — sumário de atos

```html
<ol class="ts-spine">
  <li class="ts-item" style="--c:var(--purple);">
    <span class="ts-dot" aria-hidden="true"></span>
    <div>
      <div class="ts-head"><span class="ts-n">01</span><span class="ts-name">Stage</span></div>
      <div class="ts-job">o que acontece neste ato</div>
    </div>
  </li>
</ol>
<p class="ts-note">Nota de rodapé com <b>o recado principal</b>.</p>
```

### Linha do tempo editorial (`wkrail`) — a linha "agora" fica acesa

```html
<ul class="wkrail">
  <li class="wkr wkr--now">
    <span class="wkr-d">01</span>
    <div class="wkr-body">
      <div class="wkr-seat">Hoje<span class="wkr-now-tag">now</span></div>
      <div class="wkr-job">descrição curta</div>
    </div>
  </li>
  <li class="wkr" style="--wk-c:var(--accent);opacity:0.8;">
    <span class="wkr-d">02</span>
    <div class="wkr-body"><div class="wkr-seat">Amanhã</div><div class="wkr-job">…</div></div>
  </li>
</ul>
```

Opacidade decrescente (0.9 → 0.56) para itens futuros.

### Pullquote

```html
<div class="pullquote" style="--pq-c:var(--purple);">
  <p class="pq-text">Green is not the goal.<br>Green for the right reason is.</p>
  <div class="pq-attr">
    <span class="pq-dash" aria-hidden="true"></span>
    <span class="pq-who">A regra da semana</span>
    <span class="pq-sep" aria-hidden="true">◆</span>
    <span class="pq-gloss">glosa em itálico</span>
  </div>
</div>
```

### Contrato (3 colunas chave/valor)

```html
<div class="contract">
  <div class="ct" style="--ck:var(--cyan);"><span class="ct-k">Machine</span><span class="ct-v">…</span></div>
  <div class="ct" style="--ck:var(--red);"><span class="ct-k">Fence</span><span class="ct-v">…</span></div>
  <div class="ct" style="--ck:var(--green);"><span class="ct-k">Proof</span><span class="ct-v">…</span></div>
</div>
```

### Terminal mac (`cmac`) — comandos e saídas

```html
<div class="cmac">
  <div class="cmac-bar">
    <div class="cmac-dots"><i style="background:#ff5f57"></i><i style="background:#febc2e"></i><i style="background:#28c840"></i></div>
    <span class="cmac-title">~/projeto · zsh</span>
  </div>
  <div class="cmac-body cmac-green">
<pre class="cmac-pre"><span class="tm-c"># comentário</span>
<span class="tm-k">$</span> make run TYPE=01
<span class="tm-s">MATCHED</span> net <span class="tm-n">173.45</span></pre>
  </div>
</div>
```

Badge de veredito: `<span class="vr-badge green">MATCHED</span>` (ou `.gold`).

### Code block

```html
<pre class="code-block" data-lang="yaml"><span class="c"># comentário</span>
<span class="k">key</span>: <span class="s">"valor"</span>   <span class="n">42</span></pre>
```

Tokens de sintaxe: `.k` keyword · `.s` string · `.c` comentário · `.n` número · `.r` erro · `.h` destaque · `.g` ok. Variante verde: `.cb-green`.

### Passos encadeados (encerramento)

```html
<span class="tom-step">Structure</span><span class="tom-arrow">→</span>
<span class="tom-step hot">First write</span>
```

### Palavra-fantasma de fundo (slide silencioso)

```html
<div class="rtw-ghost" aria-hidden="true">TOMORROW</div>
```

### Imagem de fundo cinematográfica (opcional)

```html
<div class="hands-bg" style="background-image:url('../assets/hero.jpg');" aria-hidden="true"></div>
<div class="hands-wash" aria-hidden="true"></div>
```

Use em `.slide--hands` ou no título; sempre com `hands-wash` para garantir contraste.

---

## GUIA

### Hero

`header.hero > .shell.hero-grid` com coluna esquerda (`.tag`, `.eyebrow`, `h1` com `<span>` colorido,
`.lede`, `.quote`) e `aside.hero-card` (tempo de leitura `#readtime`, `.meta` com 3 pares `.mk/.mv`).

### Sumário fixo

```html
<nav class="toc" aria-label="Sumário">
  <a href="#mental">01 · Mindset</a>
</nav>
```

### Cabeçalho de seção

```html
<div class="section-head">
  <div class="num">01</div>
  <div>
    <div class="kicker" style="color:var(--gold)">Rótulo</div>
    <h2>Título.</h2>
    <p class="intro">Resumo com <strong>ênfase</strong>.</p>
  </div>
</div>
```

### Prosa, painel, callout

```html
<div class="prose"><p>Parágrafo com <strong>ênfase</strong> e <code>codigo</code>.</p></div>

<div class="panel" style="padding:24px;margin-top:24px">
  <div class="kicker">Aprofundamento</div>
  <div class="prose" style="margin-top:12px"><p>…</p></div>
</div>

<div class="callout" style="--c:var(--gold)">
  <div class="ck">Regra para lembrar</div>
  <div class="cv"><strong>Frase-chave.</strong> Complemento.</div>
</div>
```

### Card

```html
<div class="three">
  <article class="card" style="--c:var(--cyan)">
    <div class="label">Rótulo</div><h3>Pergunta ou título</h3><p>Texto curto.</p>
  </article>
</div>
```

Grids: `.two`, `.three`, ou inline `display:grid;grid-template-columns:repeat(4,1fr)`.

### Fluxo de passes (`flow`)

```html
<div class="flow">
  <div class="pass hot" style="--pc:var(--gold)"><div class="pn">P0</div><div class="pt">Capture</div><div class="pd">Descrição.</div></div>
</div>
```

`.hot` destaca os passes ativos. Ajuste `grid-template-columns:repeat(N,1fr)` ao número de passes.

### Timeline

```html
<div class="timeline">
  <div class="ti" style="--tc:var(--cyan)"><div class="time">≈ 00:27 → 00:42</div><div class="title">Marco</div><div class="desc">Descrição.</div></div>
</div>
```

### Tabela comparativa

```html
<table class="matrix">
  <thead><tr><th>Pergunta</th><th>Lente A</th><th>Lente B</th></tr></thead>
  <tbody><tr><td>Linha</td><td>…</td><td>…</td></tr></tbody>
</table>
```

### Rail numerado

```html
<div class="rail">
  <div class="rr"><div class="rnum">01</div><div class="rname">Context</div><div class="rdesc">Descrição.</div></div>
</div>
```

### Exit criteria (checklist)

```html
<div class="check">
  <div class="chk"><div class="box">✓</div><div>Explicar <strong>o conceito X</strong>.</div></div>
</div>
```

### Rodapé

`footer.footer > .shell` com `.big` (título), `<p>` e `.sources` (de onde o material foi produzido).
