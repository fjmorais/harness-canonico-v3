# ADR 009 — Kernel budget-gate (contador local)

> Estouro de turns ou minutos pergunta ao humano ([ADR 015](015-budget-overrun-ask.md)); a recusa do prompt seguinte vale só na opção parar.

- **Status:** Aceita
- **Data:** 2026-10-11
- **Decisores:** mantenedores do Agent Harness Canônico
- **Contexto:** ship `budget-gate` (PRD `02-prd.md`, harness `03-harness.md`)

## Contexto

O harness já limita shell destrutivo, prova de aceite, telemetria, memória,
contexto e eval. Nenhum desses freios conta o prompt do usuário nem o tempo
da sessão. O anel de custo pedia um teto antes de virar billing.

## Decisão

1. Um kernel só: `budget-gate` (`budget-gate.yaml` + `config/budget_gate/` +
   CLI `check|status`). Contador local. Não fundir com `/validar`,
   evidence-gate, eval-gate nem agent-policies.
2. Dois ledgers. Sessão: 320 turns e 480 minutos, zera no `sessionStart`.
   Slug: 560 turns e 960 minutos, acumula a vida toda, minutos só no trecho
   ativo. Soft no piso de 80%. Os tetos são os de `budget-gate.yaml`.
3. A CLI só lê. O hook soma, e só quando o prompt vai passar. Fail open se
   o engine falhar. Sem mutex.
4. `custo_estimado` é o delta do slug em turns e minutos, sem moeda. O
   `/scorecard` mostra o par. O `check` do evidence-gate não exige o campo.

### WON'T deste loop

- Model routing
- Dólar por token e campo de moeda
- Slug no Dev Loop
- Verbo `reset`
- Mutex
- Seed de `.harness/budget/`
- Agent “budget officer”
- Texto de prompt no ledger ou no evento

## Consequências

- Estourar a sessão ou o slug recusa o prompt seguinte. Não impede merge.
- O filho recebe o contrato e os hooks. Não recebe um diretório de contador
  semeado.
- O ship apaga o ponteiro `active-slug` e preserva `slugs/{slug}.json`.

## Impacto em SI/LGPD

SI **b**. Métricas de sessão, sem identificador direto. Sem `[AVISO_LGPD]`.
Sem cofre. O ledger guarda inteiros, instante e o nome do slug. Honesty
§1.3: o JSON local e a linha de entregas são forjáveis. Recusar o prompt
não é branch protection.
