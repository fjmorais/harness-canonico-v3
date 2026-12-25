---
formato: guia
titulo: Loop 3 · Avaliação
descricao: De gate verde cego a eval-gate no fechamento — expect lacrado e ship-gate.
dia: Loop 3 de 7
papel: Eval-gate
rodape: Harness evolution · Avaliação
fechamento: Gabarito lacrado; código mudou → prova de novo.
fontes: ADR 008, 014, 018 · config/eval_gate/ · tests/eval_golden/
idioma: pt-BR
perfil: leitura-dark-factory
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: inventario | estudo | sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md
fonte: adr | estudo | docs/adr/018-eval-forte.md
---

:::hero
tag: Loop 3 · eval-gate
eyebrow: Anel Evaluation · P0
titulo: Antes pytest verde
destaque: não provava o harness.
lede: **Partial/fraco:** mudança no framework sem regressão mecânica. Loop 3 shipou **eval offline** + **ship-gate** no fechamento (ADR 018).
citacao: O judge opina; o expect decide.
glosa: **Forte**; eval-judge continua fail-soft.
papel: Avaliação
lentes: Quem faz ship no canônico
limite: Casos golden só no canônico — não vão no install.
ritmo: gold | Imagine | o antes
ritmo: accent | Por dentro | o loop
ritmo: cyan | Na planta | disco + código
ritmo: green | Leve daqui | ressalva

:::secao baixa
num: 01
toc: Classificação baixa
kicker: Antes do loop
cor: red
titulo: Partial — verde ≠ regressão do harness.
intro: Evidence-gate prova **tarefa**; faltava prova de que o **framework** ainda se comporta.

:::imagine
cor: red
cena: Reformar a escola e só testar a lousa nova — ninguém refaz a prova de fogo do edifício.

:::conceito
fonte: plano
p: **Por que baixo:** alterar agent/contrato sem suíte golden; ship confiava em pytest global e revisão soft.
p: **Meta:** `tests/eval_golden/`; `python -m config.eval_gate run`; fechamento bloqueia resultado ausente, **stale** ou divergente.

:::caso
fonte: inventario
p: ADR 018 amarra o fechamento ao `ship-gate`; avaliação entrou como **forte** no quadro out/2026.

:::leve
cor: red
frase: Baixo = evoluir o harness sem juiz repetível.

:::secao subida
num: 02
toc: Como subiu
kicker: Antes → depois
cor: accent
titulo: Gabarito lacrado no fechamento.
intro: O anel **Evaluation** saiu de **partial** para **forte** quando o ship passou a exigir prova offline fresca — ortogonal ao evidence-gate (tarefa) e ao revisor soft.

:::imagine
cor: accent
cena: Escola que só libera o diploma depois da prova de recuperação com as mesmas questões — não basta a lousa nova estar bonita.

:::conceito
fonte: plano
p: **Antes:** pytest verde no repo não provava regressão do **framework**; mudança em agent/contrato podia shipar sem golden.
p: **Depois:** `tests/eval_golden/` + `python -m config.eval_gate run`; ADR 018 amarra `ship-gate` a present/fresh/matched.

:::caso
fonte: adr
p: Loop SDD: contrato → engine `run|report|ship-gate` → casos só no canônico → wiring no `harness-ship`; `eval-judge` fail-soft, não substitui o `run`.

:::tabela
cabecalho: Antes | Depois | Onde ver
linha: Ship cego | `decision_for_close` bloqueia | `config/eval_gate/ship_gate.py`
linha: Expect mutável | `expect-approvals.json` | `tests/eval_golden/`
linha: Prova antiga | `stale` → block | `.harness/eval-gate/last-run.json`

:::codigo
titulo: ship_gate.py — not_run e stale
lang: python
codigo: |
  # config/eval_gate/ship_gate.py — decision_for_close
  if not present:
      return CloseDecision("block", "not_run")
  if not fresh:
      return CloseDecision("block", "stale")

:::chamada gold | Waiver | Cobre divergência com motivo — **não** cobre prova ausente ou antiga.

:::leve
cor: accent
frase: Forte = expect versionado + fechamento que recusa velho.

:::secao disco
num: 03
toc: No disco
kicker: O que shipou
cor: gold
titulo: Expect é o pino.
intro: Mudar expect exige `tests/eval_golden/expect-approvals.json`.

:::imagine
cor: gold
cena: Prova de recuperação: mesmas perguntas, mesmas respostas esperadas, antes de liberar a sala.

:::conceito
fonte: inventario
p: `run` compara saída real ao golden; `ship-gate` só aceita prova presente e fresca no fechamento.

:::caso
fonte: plano
p: Leia `config/eval_gate/ship_gate.py` — `decision_for_close` é função pura, sem rede.

:::tabela
cabecalho: Peça | Caminho
linha: Contrato | `config/contracts/eval-gate.yaml`
linha: Engine | `config/eval_gate/` (`run`, `report`, `ship-gate`)
linha: Casos | `tests/eval_golden/{rubrica}/{id}/`
linha: Aprovações expect | `tests/eval_golden/expect-approvals.json`
linha: Last run (local) | `.harness/eval-gate/last-run.json` (gitignored)
linha: Agent judge | `.claude/agents/workflow/eval-judge.md`

:::codigo
titulo: Trecho · fechamento bloqueia prova ausente/antiga
lang: python
codigo: |
  # config/eval_gate/ship_gate.py — decision_for_close (trecho real)
  if not present:
      return CloseDecision("block", "not_run")
  if not fresh:
      return CloseDecision("block", "stale")
  if reason == "expect_unapproved":
      return CloseDecision("block", "expect_unapproved")

:::codigo
titulo: CLI · rodar suíte (real)
lang: bash
codigo: |
  python -m config.eval_gate run
  python -m config.eval_gate report

:::chamada green | Classificação hoje | **Forte** — ship exige prova fresca; waiver não cobre ausente/stale.

:::leve
cor: gold
frase: Avaliação forte = gabarito + hash + fechamento que recusa velho.

:::secao revisao
ritmo: fecho
num: 04
toc: Revisão
kicker: Checklist
cor: green
titulo: Três estados do ship.
intro: present · fresh · matched.

:::checagem
item: Separar **evidence-gate** (task) e **eval-gate** (framework).
item: Dizer o que **`stale`** significa.

:::leve
cor: green
frase: Judge soft; expect hard.
