# Roteiro markdown

`scripts/build.py` lê este formato e devolve um HTML single-file **sempre em pt-BR**.
Termos do domínio podem ficar no original: MATCHED, eval, harness, Capture, Intent, Type 01.
Prosa, título, tag e nome de ato saem em português. `idioma:` diferente de `pt-BR` é recusado,
e um roteiro com mais palavras funcionais em inglês do que em português também.

```bash
python .cursor/skills/make-slide-bootcamp-style/scripts/build.py roteiro.md -o saida.html --check
```

Exemplos prontos: `examples/roteiro-deck.md` e `examples/roteiro-guia.md`.
Eles geram `templates/deck.html` e `templates/guia.html`.

## Frontmatter

```yaml
---
formato: deck          # deck | guia | estudo
titulo: Onboard e Arqueólogo
descricao: Uma frase para a meta description.
idioma: pt-BR          # opcional; qualquer outro valor falha
dia: Dia 1 de 5
apresentador: Nome
cargo: Engenheiro de dados e IA
papel: Arqueólogo      # guia: entra no <title>
rodape: Dia 1 · Arqueólogo
fechamento: Frase final do guia.
fontes: De onde o material veio. Texto do rodapé.
perfil: leitura-dark-factory
fonte: aula | estudo | caminho ou descrição
fonte: bancada | operacao | caminho ou descrição
---
```

## Blocos

Um bloco começa com `:::tipo` e segue com chaves `campo: valor`.
Campo repetido vira lista. Campo com `|` na linha de baixo é literal (indentado) — use em `comando:` e `codigo:`.
`**ênfase**` vira negrito e `` `código` `` vira `<code>`.

Cores: `purple`, `accent`, `cyan`, `green`, `gold`, `red`, `silver`. `orange` só em componente do guia.

### Deck

`:::ato NOME cor Título visível` vale para os slides seguintes. `NOME` aparece no HUD, em maiúsculas (`PALCO`, `CHAO`, `FECHO`).

| Bloco | Campos |
|---|---|
| `:::titulo` | `tag`, `titulo`, `destaque`, `lede`, `citacao`, `citacao2`, `quem`, `glosa`, `nota`, `sumario`, `ato-item` (`num \| cor \| nome \| frase`), `contrato` (`cor \| chave \| valor`) |
| `:::divisor` | `numero`, `tag`, `cor`, `titulo`, `destaque`, `lede`, `trilha-rotulo`, `trilha` (`num \| now\|cor \| nome \| frase`) |
| `:::cards` | `tag`, `titulo`, `destaque`, `corpo`, `cor`, `nome`, `item` (`cor \| rótulo \| título \| texto`, 1 a 4), `chamada` (`cor \| rótulo \| texto`) |
| `:::terminal` | `kicker`, `titulo`, `destaque`, `lede`, `selo`, `prompt`, `comando:` literal |
| `:::codigo` | `tag`, `titulo`, `destaque`, `lang`, `codigo:` literal |
| `:::fecho` | `fantasma`, `tag`, `titulo`, `destaque`, `corpo`, `passos` separados por `→`; envolva o passo quente em `*asteriscos*` |

`nome:` em qualquer slide troca o `data-act-name` sem mudar o ato.

### Guia

`:::hero` traz `tag`, `eyebrow`, `titulo`, `destaque`, `lede`, `citacao`, `glosa`, `papel`, `lentes`, `limite`. `camada:` opcional (`1`–`8`) desenha o mapa **elíptico** das oito camadas **depois do hero** (texto de entrada) e **antes** do sumário — nunca dentro do cabeçalho. `ritmo:` opcional, repetível, no formato `cor | rótulo | frase`, desenha a régua de leitura no cartão do hero (Imagine, Por dentro, Na planta, Leve daqui).

`:::secao id` abre uma seção e entra no sumário. Campos: `num`, `toc`, `kicker`, `cor`, `titulo`, `intro`, `p` (repetível).

Blocos seguintes entram na seção aberta:

| Bloco | Forma |
|---|---|
| `:::prosa` | `p:` repetível |
| `:::cards` | `item: cor \| rótulo \| título \| texto` |
| `:::chamada` | argumentos `cor \| rótulo \| texto` |
| `:::fluxo` | `item: hot\| \| cor \| código \| título \| texto` — `hot` acende o passe; o primeiro campo vazio deixa o passe normal |
| `:::tabela` | `cabecalho:` e `linha:`, células separadas por `\|` |
| `:::linha` | `item: cor \| quando \| título \| texto` |
| `:::trilho` | `item: número \| nome \| texto` |
| `:::par` | `esquerda:` e `direita:` como `cor \| rótulo \| título \| bullet \| bullet` |
| `:::checagem` | `item:` repetível; `resp:` opcional (pareado 1:1 com `item`, acordeão **+** no HTML); `chamada:` opcional |
| `:::imagine` | `cor`, `cena`. Abre a seção com uma analogia, antes da técnica |
| `:::leve` | `cor`, `frase`. Fecha a seção com uma sentença |
| `:::painel` | `kicker`, `cor` opcional, `p` repetível |
| `:::codigo` | `codigo:` literal. Bloco monoespaçado; não entra na checagem de idioma |

`**ênfase**`, `` `código` `` e `[texto](url)` valem em qualquer campo de prosa.

Com `perfil: leitura-dark-factory`, cada seção de ensino segue esta ordem. O último bloco é `:::leve`. Componentes (`cards`, `tabela`, `codigo`) podem entrar entre o caso e o leve. A seção de revisão usa `ritmo: fecho` e precisa de `:::checagem`.

| Bloco | Campos |
|---|---|
| `:::conceito` | `fonte` com papel `estudo`, `p` repetível. Renderiza **Por dentro.** |
| `:::caso` | `fonte` com papel `estudo`, `rotulo` opcional, `p` repetível. Renderiza **Na planta.** |

`:::estudo id` e `:::faixa id` são seções do formato `estudo`. A faixa de conceito não aceita `:::beat`. O beat exige `titulo`, `porque`, `comando` literal, `prova`, `se_falhar`, `escreve` (`nao`, `sim` ou `so-leitura`) e `fonte` com papel `operacao`.

No deck, `:::ato` aceita `modo: assistir | executar | fechar`. `:::relogio` (`tick`, `fonte`, `tese`, `comando`, `observavel`) só cabe em `assistir`, com ticks consecutivos. `:::executar` (`titulo`, `passo` repetível, `prova`, `fonte` de operação) só cabe em `executar`.

A rubrica que pergunta se a analogia ensina está em [rubrica-narrativa.md](rubrica-narrativa.md). O `--check` não a aplica.

Antes de escrever prosa com perfil ativo, leia a voz correspondente:
[guia](voz-guia-leitura-dia1.md) · [estudo](voz-conceitos-implementacao-dia1.md) · [referências bootcamp](bootcamp-referencias.md).
