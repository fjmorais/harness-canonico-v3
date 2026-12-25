---
formato: guia
titulo: Loop 4 · Custo
descricao: Por que o anel Cost permanece AUSENTE no quadro mesmo com budget-gate shipado.
dia: Loop 4 de 7
papel: Budget-gate
rodape: Harness evolution · Custo
fechamento: Taxímetro local ≠ billing; ausente ≠ inexistente.
fontes: ADR 009, 015 · config/budget_gate/
idioma: pt-BR
perfil: leitura-dark-factory
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: inventario | estudo | sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md
fonte: adr | estudo | docs/adr/009-kernel-budget-gate.md
---

:::hero
tag: Loop 4 · budget-gate
eyebrow: Anel Cost · classificação especial
titulo: O código existe.
destaque: O quadro diz ausente.
lede: Loop 4 **shipou** contador local (turnos/minutos). O quadro de evolução mantém Cost como **AUSENTE** — **fora da fila** de evolução de qualidade, não “não implementado”.
citacao: Ausente no quadro é decisão de prioridade, não bug.
glosa: Master class cap. 07 detalha tetos e `.harness/budget/`.
papel: Custo
lentes: Quem lê plano vs código
limite: Fail-open; não há billing cloud.
ritmo: gold | Imagine | o antes
ritmo: accent | Por dentro | o loop
ritmo: cyan | Na planta | disco + código
ritmo: green | Leve daqui | ressalva

:::secao baixa
num: 01
toc: Por que “baixo”
kicker: Antes do loop
cor: red
titulo: Ausente — sessão longa sem limite visível.
intro: Antes não havia contador; hoje há kernel, mas o **anel não entra** na meta “forte” do mapa out/2026.

:::imagine
cor: red
cena: Correr maratona sem marcador de volta — só descobre no fim que passou do limite.

:::conceito
fonte: plano
p: **Por que classificação baixa/ausente:** o plano declara Loop 4 **P1** e diz explicitamente que o contador **não entra na fila** de evolução agora. Não mede dólar/token de API — só esforço local.
p: **O que shipou mesmo assim:** hook soft-warning + ask no teto; estado em `.harness/budget/`.

:::caso
fonte: inventario
p: README e inventário repetem Cost **ausente** enquanto `config/budget_gate/` já existe — leia os dois juntos.

:::leve
cor: red
frase: Ausente = fora do scorecard de anéis, não “faltou commit”.

:::secao subida
num: 02
toc: Como subiu (no código)
kicker: Quadro vs repo
cor: accent
titulo: Shipou sem promover o anel.
intro: Loop 4 entregou **budget-gate** local; o quadro mantém Cost **AUSENTE** porque o plano **não** colocou este anel na meta “forte” — honestidade §1.3, não bug.

:::imagine
cor: accent
cena: Hodômetro instalado no carro de prova — útil na garagem, mas a prova oficial ainda não mede consumo na nota.

:::conceito
fonte: plano
p: **Por que continua “baixo” no mapa:** contador de turnos/minutos, fail-open, sem billing cloud — fora da fila P0/P1 de evolução de qualidade out/2026.
p: **O que subiu no repo:** contrato YAML, engine `check|status`, hooks somando ledger gitignored, cheatsheet ADR 009/015.

:::caso
fonte: inventario
p: Leia master class cap. 07 para tetos 120/480 sessão e 160/960 slug; compare com `config/contracts/budget-gate.yaml`.

:::tabela
cabecalho: Quadro | Código | Onde ver
linha: Cost AUSENTE | Kernel shipado | `config/budget_gate/`
linha: Sem dólar/token | `custo_estimado` delta turns/minutes | `metrics/README.md`
linha: Não bloqueia merge | Hook fail-open | `.cursor/hooks/`

:::codigo
titulo: check.py — só leitura do ledger (conceito)
lang: python
codigo: |
  # config/budget_gate/ — CLI check|status; estado em .harness/budget/
  # eventos budget_warning / budget_exhausted uma vez por métrica

:::chamada gold | Para subir no quadro | Decisão humana de promover Cost + critérios (billing? hard cap?) — hoje explícito WON'T no plano.

:::leve
cor: accent
frase: Implementado ≠ classificado forte — este loop ensina a ler os dois lados.

:::secao disco
num: 03
toc: No disco
kicker: O que shipou
cor: gold
titulo: O kernel está aqui.
intro: Contrato 320/480 sessão e 560/960 slug (código — ver ADR 009).

:::imagine
cor: gold
cena: Hodômetro no painel: avisa antes do fim do tanque, mas não paga a conta na bomba.

:::conceito
fonte: inventario
p: `budget_gate` soma turnos e minutos em JSON gitignored; hook avisa e pergunta no teto — fail-open.

:::caso
fonte: plano
p: O quadro marca Cost **ausente** porque o plano não promoveu este anel a meta “forte” — leia Loop 4 como exceção honesta.

:::tabela
cabecalho: Peça | Caminho
linha: Contrato | `config/contracts/budget-gate.yaml`
linha: Engine | `config/budget_gate/` (`check`, `status`, `allow-once`)
linha: Estado | `.harness/budget/session.json`, `slugs/{slug}.json`, `allow-once`
linha: Cheatsheet | `docs/budget-gate-cheatsheet.md`

:::codigo
titulo: Trecho · ledger sessão (ilustrativo)
lang: json
codigo: |
  {"started_at":"2026-10-16T18:00:00Z","turns":42,"minutes":55}

:::chamada gold | Classificação hoje | **Ausente** no quadro · **Shipado** no repo — leia cap. 07 master class para uso.

:::leve
cor: gold
frase: Implementado ≠ promovido a anel forte no mapa.

:::secao revisao
ritmo: fecho
num: 04
toc: Revisão
kicker: Checklist
cor: green
titulo: Não confundir.
intro: Duas perguntas.

:::checagem
item: Explicar **ausente** vs **código inexistente**.
item: Citar um path under `.harness/budget/`.

:::leve
cor: green
frase: Quadro prioriza; código espera.
