# ADR 008 — Kernel eval-gate (eval offline + judge separado)

> A parte “run exit 1 no ship pede humano” fica na [ADR 014](014-eval-ship-ask.md). O fechamento forte fica na [ADR 018](018-eval-forte.md). O restante desta ADR continua aceito, inclusive o judge fail-soft e sem Makefile.

- **Status:** Aceita
- **Data:** 2026-10-11
- **Decisores:** mantenedores do Agent Harness Canônico
- **Contexto:** ship `eval-gate` (PRD `02-prd.md`, harness `03-harness.md`)

## Contexto

Gate verde não prova regressão de qualidade do harness. `/validar` prova
lint, tipo e pytest. O evidence-gate prova exit 0 e log. O revisor emite
parecer no mesmo runtime. Nenhum deles confronta uma mini-árvore congelada
com uma rubrica.

## Decisão

1. Um kernel só: `eval-gate` (`eval-gate.yaml` + `config/eval_gate/` + CLI
   `run|report`). Não fundir com evidence-gate, `/validar`, `revisor-codigo`
   nem `adversarial-judge`.
2. O `expect` é o único pino. `run` sai 1 na divergência ou com suíte vazia.
   `report` imprime `matched` e `total` e sai 0. Sem LLM e sem rede.
3. Três rubricas (DE, infra, refactor), com casos golden só no canônico.
4. O `eval-judge` avalia a entrega numa sessão limpa. O `harness-build`
   chama esse passo depois do `run`, fail-soft. O veredito não trava o ship.
5. O close grava `eval.matched` e `eval.total`. O `check` do evidence-gate
   não exige o campo. O `collect` não executa o eval.
6. Install foundation sem seed. Sem `.harness/eval-gate`.

### WON'T deste loop

- Eval online em produção
- Ensemble de modelos
- Baseline de score separado do `expect`
- Bloqueio de ship pelo veredito
- `Makefile`
- Seed e diretório `.harness/eval-gate`
- Agent `eval-runner` e agent “eval officer”

## Consequências

- A regressão do motor mora no pytest, via `run`.
- O filho recebe o contrato e o agent. Não recebe os casos golden.
- Um caso `fail` que passa em todas as asserções é divergência.

## Impacto em SI/LGPD

SI **b**. Logs e métricas, sem identificador direto. Sem `[AVISO_LGPD]`.
Sem cofre. A CLI não lê secret e não chama rede. Honesty §1.3: `judge.md`
e a linha de entregas são forjáveis. O veredito não impede merge.
