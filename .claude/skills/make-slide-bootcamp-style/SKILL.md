---
name: make-slide-bootcamp-style
description: Cria apresentações HTML single-file no estilo visual do Bootcamp Dark Factory — deck (padrão narrativo de d1-archaeologist.html, sem regenerá-lo), guia de leitura (padrão guia-leitura-dia1-dark-factory.html) ou estudo de conceito e implementação (padrão dia1-conceitos-implementações.html). Tema escuro, aurora, film-grain, Instrument Serif + Newsreader + Fira Code e paleta purple/accent/cyan/green/gold/red. A saída é sempre em pt-BR, gerada de um roteiro markdown. A árvore canônica é .cursor/skills/make-slide-bootcamp-style; .claude é espelho. Use when o usuário pedir "cria uma apresentação/slides/deck em HTML", "guia de leitura", "conceitos e implementação", "resumo visual da aula", "slides do dia N", "no estilo do bootcamp" ou quiser transformar transcrição/anotações/markdown em apresentação HTML.
---

# make-slide-bootcamp-style

Gera **um único arquivo `.html`** autocontido (CSS + JS inline, só Google Fonts externo)
no design system do bootcamp. **A prosa sai sempre em pt-BR.** Termos do domínio
(MATCHED, eval, harness, Capture, Intent) ficam no original; título, tag, corpo e nome de ato, não.

## Quick start

1. Copie `examples/roteiro-deck.md`, `examples/roteiro-guia.md` ou `examples/roteiro-estudo.md`.
2. Preencha com o material real. Sintaxe em [references/roteiro.md](references/roteiro.md).
3. Gere e valide:

```bash
python .cursor/skills/make-slide-bootcamp-style/scripts/build.py roteiro.md -o saida.html --check
```

`templates/deck.html`, `templates/guia.html` e `templates/estudo.html` são a saída desses exemplos — dá para abri-los no browser.
A skill é autocontida: só precisa de Python 3.10+ (biblioteca padrão) e, para os testes, `pytest`.
Os HTML do bootcamp citados na descrição são referência de estilo; não precisam existir no projeto.
Para mudar cor ou tipo, edite `styles/shared.css` (tokens) ou `styles/deck.css` / `styles/guia.css` e rode o build de novo. Não edite o CSS dentro do HTML gerado.

## Workflow

- [ ] **Levantar fonte** — transcrição `.vtt`, anotações, PDF ou markdown. O que não está na fonte não entra.
- [ ] **Escolher formato** — `deck` (1 ideia por tela), `guia` (leitura contínua) ou `estudo` (conceito e depois o beat).
- [ ] **Ler a voz (obrigatório antes de redigir)** — guia: [references/voz-guia-leitura-dia1.md](references/voz-guia-leitura-dia1.md); estudo: [references/voz-conceitos-implementacao-dia1.md](references/voz-conceitos-implementacao-dia1.md); revisão humana: [references/rubrica-narrativa.md](references/rubrica-narrativa.md). HTML do bootcamp só como referência visual — ver [references/bootcamp-referencias.md](references/bootcamp-referencias.md). O `build.py` não inventa tom; ele renderiza o roteiro.
- [ ] **Declarar o perfil** — `leitura-dark-factory`, `estudo-dark-factory` ou `deck-dark-factory` em `profiles/`. Sem `perfil:`, o roteiro antigo continua válido. Com perfil, o build falha se o ritmo quebrar.
- [ ] **Citar a fonte** — cada `conceito`, `caso`, `beat`, `relogio` e `executar` aponta para um `fonte: id | estudo|operacao | caminho` do frontmatter.
- [ ] **Escrever em português** — 3 a 6 atos. Cada ato tem uma cor fixa: `purple accent cyan green gold red silver`.
- [ ] **Gerar** — `build.py` cola `styles/shared.css` + o CSS do formato no shell e renderiza os blocos.
- [ ] **Validar** — `--check` (ou `scripts/check_style.py`) precisa zerar `ERRO`. Contraste de texto abaixo de 4.5:1 é erro.
- [ ] **Abrir no browser** — no deck, nada pode passar de `100dvh`.

## Regras de ouro

1. **Tokens, nunca hex solto** no conteúdo. A paleta está em `styles/shared.css`. Ver [references/design-system.md](references/design-system.md).
2. **Hierarquia fixa** — título em Instrument Serif, prosa em Newsreader, rótulo em Fira Code maiúsculo, número em Space Grotesk.
3. **Cor por variável** — `var(--gold)` ou modificador (`.card.gold`). Laranja só em componente do guia.
4. **Ênfase** com `**negrito**` no roteiro. No HTML, `<b>`/`<strong>` sobre texto apagado.
5. **Uma ideia por slide** — título em duas linhas, lede curto, no máximo 4 cards e 1 callout.
6. **Acessibilidade** — decoração com `aria-hidden`, SVG com `aria-label`, `prefers-reduced-motion` já está no CSS compartilhado.
7. **Sem framework** e sem PII, segredo ou dado real de produção.
8. **pt-BR obrigatório** — o build recusa `idioma` diferente e roteiro majoritariamente em inglês.

## Onde está cada coisa

| Peça | Arquivo |
|---|---|
| Sintaxe do roteiro | [references/roteiro.md](references/roteiro.md) |
| Voz guia (Imagine → Leve) | [references/voz-guia-leitura-dia1.md](references/voz-guia-leitura-dia1.md) |
| Voz estudo (conceito → beat) | [references/voz-conceitos-implementacao-dia1.md](references/voz-conceitos-implementacao-dia1.md) |
| Referências HTML bootcamp | [references/bootcamp-referencias.md](references/bootcamp-referencias.md) |
| Tokens, tipo, motion | [references/design-system.md](references/design-system.md) e `styles/shared.css` |
| HTML dos componentes | [references/components.md](references/components.md) |
| Validador visual | `scripts/check_style.py` (estrutura, hex solto, contraste WCAG) |
| Contrato narrativo | `scripts/narrative_policy.py` e `profiles/` |
| Rubrica humana | [references/rubrica-narrativa.md](references/rubrica-narrativa.md). Não roda no `--check`. |
| Espelho Claude | Copie a skill inteira de `.cursor/skills/make-slide-bootcamp-style/` para `.claude/skills/make-slide-bootcamp-style/` na mesma sessão (invariante do canônico). |
