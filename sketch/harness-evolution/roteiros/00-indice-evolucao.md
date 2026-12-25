---
formato: guia
titulo: Evolução dos anéis
descricao: Índice dos guias de leitura sobre como cada loop SDD elevou a classificação dos anéis do harness — do diagnóstico baixo ao código no disco.
dia: Mapa de estudo
papel: Evolução
rodape: Harness evolution · Guias de leitura
fechamento: Classificação baixa não é vergonha — é o ponto de partida. O código shipado é a evidência.
fontes: sketch/harness-evolution/plan.md e INVENTARIO-E-EVOLUCAO-HARNESS.md (quadro 2026-10-14/15).
idioma: pt-BR
perfil: leitura-dark-factory
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: inventario | estudo | sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md
---

:::hero
tag: Harness evolution · Estudo
eyebrow: Índice · Loops SDD 1–7
titulo: De classificação baixa
destaque: ao kernel no disco.
lede: Estes guias respondem duas perguntas por anel. **Por que** o quadro marcava partial, ausente ou fraco? **O que** foi entregue no repositório canônico para subir — com pasta, arquivo e trecho de código.
citacao: O quadro mente se o código não existir. O código mente se o quadro não contar a ressalva.
glosa: Cada guia termina com o que ainda impede “perfeito”.
papel: Evolução
lentes: Quem lê o plano e quer ver a implementação
limite: Não substitui ADR nem pytest. Remote do portal não está confirmado.
ritmo: gold | Imagine | o antes
ritmo: accent | Por dentro | o loop
ritmo: cyan | Na planta | paths e código
ritmo: green | Leve daqui | a ressalva

:::secao mapa
num: 01
toc: Guias
kicker: Ordem sugerida
cor: accent
titulo: Siga a ordem dos loops — é a ordem em que o canônico evoluiu.
intro: Orquestração já era **forte** em setembro; a master class trata dela. Aqui focamos nos loops que **mudaram** classificação ou explicam um anel ainda **ausente** ou **parcial**.

:::imagine
cor: accent
cena: Um painel de manutenção de elevador: cada andar tem um selo verde, amarelo ou cinza — e ao lado, a gaveta com a peça que foi trocada na última visita.

:::conceito
fonte: plano
p: **Forte** no quadro significa kernel shipado e ressalvas menores. **Parcial** significa código útil, mas o mapa ainda nomeia lacuna (ex.: portal remoto). **Ausente** significa fora da fila de evolução do quadro — não necessariamente “sem código”.

:::caso
fonte: inventario
p: Cada guia segue quatro seções: **classificação baixa** (por quê) → **como subiu** (antes/depois + trecho no repo) → **no disco** (tabela + mais código) → **revisão**.

:::cards
item: purple | Loop 1 · Memória | [Abrir guia](loop-01-memoria-gate.html) | Antes: lição morria na sessão. Hoje: `memory-gate` + aprovação humana.
item: cyan | Loop 2 · Contexto | [Abrir guia](loop-02-context-builder.html) | Antes: contexto estático. Hoje: handoff obrigatório + manifesto por fase.
item: green | Loop 3 · Avaliação | [Abrir guia](loop-03-eval-gate.html) | Antes: verde no pytest ≠ harness íntegro. Hoje: `eval-gate` no ship.
item: silver | Loop 4 · Custo | [Abrir guia](loop-04-custo-ausente.html) | Anel **ausente** no quadro; kernel existe — por quê.

:::cards
item: gold | Loop 5 · Governança | [Abrir guia](loop-05-governanca-parcial.html) | Antes: só segredo no commit. Hoje: `agent-policies` + playbook; ainda **parcial**.
item: accent | Loop 6 · Ferramentas | [Abrir guia](loop-06-tool-registry.html) | Antes: MCP sempre ligado. Hoje: `.mcp.json` vazio + `extras-apply`.
item: green | Loop 7 · Confiabilidade | [Abrir guia](loop-07-reliability-gate.html) | Antes: retomar adivinhando. Hoje: ledger no Dev Loop.

:::tabela
cabecalho: Classificação (out/2026) | Anéis nesta série
linha: **Forte** | Memória, Contexto, Avaliação, Ferramentas, Confiabilidade
linha: **Parcial** | Governança (remote não confirmado)
linha: **Ausente** | Custo (kernel local, fora da fila do quadro)
linha: **Fora desta série** | Orquestração (já forte) · Loop 8 ontologia (não iniciado)

:::chamada purple | Master class | Ordem do trabalho e painel live: [sketch/harness-master-class/html/01-orquestracao.html](../harness-master-class/html/01-orquestracao.html)

:::leve
cor: accent
frase: Escolha um loop, leia o “antes”, abra o “disco”, guarde a ressalva.

:::secao revisao
ritmo: fecho
num: 02
toc: Revisão
kicker: Uma frase
cor: green
titulo: Se você explica por que o quadro estava baixo e aponta um arquivo real, o guia cumpriu.
intro: Não decore número de ADR. Decore o mecanismo.

:::checagem
item: Dizer a diferença entre **forte**, **parcial** e **ausente** no quadro de outubro.
item: Nomear **um path** `.harness/` ou `config/` de cada loop que você leu.
item: Explicar por que **governança** ainda não é forte.
item: Explicar por que **custo** é ausente mesmo com `budget-gate`.

:::leve
cor: green
frase: Evolução documentada é quadro + kernel + ressalva honesta.
