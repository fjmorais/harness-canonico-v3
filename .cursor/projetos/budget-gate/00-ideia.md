# Budget Gate

## Ideia

Quer evoluir o projeto harness v2 canônico. Pontos de evolução: Orchestration, Context, Memory, Tools, Reliability, Evaluation, Cost, Governance.

Base: pasta `/DATALAKE/workspace/fabiano/agent-harness-canonico-v2/sketch/harness-evolution` (leia `plan.md` Loop 4, `INVENTARIO-E-EVOLUCAO-HARNESS.md` §6.7 se existir e principalmente §12, `passo-a-passo.md` seção Cost, `README.md`).

Quarto ponto a evoluir: **budget-gate** (anel Cost) — P1. Loop 4.

O usuário confirmou atacar o próximo depois do eval-gate (anel Evaluation, P0) já shipado: "budget-gate (anel Cost) — P1. Loop 4."

Problema: sessões longas sem limite de turns/tokens/$.

| Fase SDD | Entregáveis | Critério de sucesso |
|---|---|---|
| 0 — Ideia | ADR 009 | Escopo: contador local, não billing cloud |
| 1 — Requisitos | budget-gate.yaml; limites por sessão e por slug | Schema com soft-warning + hard-stop |
| 2 — Design | config/budget_gate/; integração fluxo-events | Evento budget_warning / budget_exhausted |
| 3 — Implementar | CLI check \| status; hook pre-turn nos agents | Loop para quando budget estoura |
| 4 — Encerrar | Campo custo_estimado em entregas.jsonl (opcional) | Scorecard exibe custo por entrega |

Não fazer neste loop: model routing automático (Loop 4b futuro). Sem campo dólar obrigatório. Não calcular $/token. Limites e eficiência (max_turns / max_minutes).

Contexto do inventário (o disco vence se divergir do sketch):

- `INVENTARIO-E-EVOLUCAO-HARNESS.md` §6.7 é Governance (Loop 5), não Custo. O backlog de Custo está no §12.
- §12 e `passo-a-passo.md` (seção Cost): não calcular $/token; limites e eficiência; práticas manuais de ~15 interações por task e sessão acima de 90 min; proxies `tentativas_ate_verde` e `intervencoes_humanas`; planilha de assinatura fora do harness.
- Loop 4, quando for a hora: ADR 009; `budget-gate.yaml` com `max_turns` / `max_minutes`; soft-warning + hard-stop; eventos `budget_warning` / `budget_exhausted` no fluxo-events; CLI `check | status`; campo opcional `custo_estimado` em `entregas.jsonl`. Sem model routing automático. Sem campo dólar obrigatório.
- O sketch ainda marca o Loop 4 como "só documentado" e os Loops 1–3 como foco atual. No disco, memory-gate, context-builder e eval-gate já estão shipados. O mapa em `00b-codebase.md` registra o que o código prova hoje.

### Problema

Sessões longas sem limite de turns/tokens/$.

### Fases 0–4 (texto do usuário)

| Fase SDD | Entregáveis | Critério de sucesso |
|---|---|---|
| 0 — Ideia | ADR 009 | Escopo: contador local, não billing cloud |
| 1 — Requisitos | budget-gate.yaml; limites por sessão e por slug | Schema com soft-warning + hard-stop |
| 2 — Design | config/budget_gate/; integração fluxo-events | Evento budget_warning / budget_exhausted |
| 3 — Implementar | CLI check \| status; hook pre-turn nos agents | Loop para quando budget estoura |
| 4 — Encerrar | Campo custo_estimado em entregas.jsonl (opcional) | Scorecard exibe custo por entrega |

### Fora deste loop

Model routing automático (Loop 4b futuro). Sem campo dólar obrigatório. Sem cálculo de $/token. O limite deste loop é eficiência: `max_turns` / `max_minutes`.

ADR 009 é o próximo entregável da fase 0, depois do grill. Não foi criado neste turno. O kernel `budget-gate` não foi implementado.

## Alvo

Evolução do kernel `budget-gate` no canônico (Agent Harness v2), não produto-filho. CONTEXT_REBIND não se aplica. `CLAUDE.md` e `AGENTS.md` não foram reescritos neste turno.

## SI Assessment

Nível: b — Sim; dados de usuários, sem PII direto (logs de acesso, métricas).

Precedente: `.claude/projetos/eval-gate/STATUS.md` registra SI nível b para a evolução do canônico (métricas e logs de sessão, sem identificador direto). Este loop segue o mesmo nível. O usuário não contradisse essa série.

Implicações:
- Não logar PII.
- Métricas e logs de sessão sem identificador direto.
- Contadores locais (turns/minutos) não são billing nem secret.
- O harness mínimo de SI já presente em `rules/seguranca.md` continua valendo.
- Sem `[AVISO_LGPD]` neste nível. Esse aviso é do nível c.

## Tipo de Projeto

e — Outro: evolução de framework no canônico, sem produto.

Stack prevista: mesmo formato dos kernels já shipados — contrato YAML na raiz (`budget-gate.yaml`), pacote `config/budget_gate/`, CLI `check|status`, integração com `fluxo-events` (`budget_warning` / `budget_exhausted`), hook pre-turn, campo opcional `custo_estimado` em `metrics/entregas.jsonl` e leitura no `/scorecard`. Gates de pipeline, Medallion e AI-DEV-KIT não se aplicam.

## Loops anteriores (disco)

Loop 4 é independente e integra fluxo-events. O sketch não é a fonte do estado de ship.

- Loop 1 `memory-gate`: `.claude/projetos/memory-gate/STATUS.md` está `CONCLUÍDO — Projeto arquivado`.
- Loop 2 `context-engineering`: `.claude/projetos/context-engineering/STATUS.md` está `CONCLUÍDO — Projeto arquivado` (kernel `context-builder`).
- Loop 3 `eval-gate`: `.claude/projetos/eval-gate/STATUS.md` está `CONCLUÍDO — Projeto arquivado`.
- `Makefile` ausente no disco (o eval-gate já registrou isso). O mapa em `00b-codebase.md` registra o que o código prova hoje.

## Git

- Branch: `feat/budget-gate` (criada no brainstorm; o pedido autorizou o gate 5b desta branch local; nome validado por `GitHygieneContract` contra `git-hygiene.yaml`).
- Base: SHA de `master` no momento da criação — `a76911e` (`a76911e87f18fd07f5e119f38d9f0af1514c95af`).
- Fetch: o sandbox devolveu 403 do proxy; fora do sandbox o `git fetch origin` concluiu em 2026-10-11T21:37:36Z. `master` local estava igual a `origin/master` (0 à frente, 0 atrás). `git pull --ff-only origin master` ficou "Already up to date". `refs/remotes/origin/HEAD` não existe neste clone; o tronco usado foi `master` (tracking `origin/master`).
- Tronco: nunca commitar SDD direto no `master`/`main`.
- Título de PR sugerido (não aberto): `feat(budget-gate): kernel de limite local de turns e minutos`.

## Próximos passos

0. Repo já mapeado — ver `00b-codebase.md` antes do grill.
1. Rode `/grill-me` para aprofundar a ideia.
2. Ao terminar, use `harness-define` para estruturar os requisitos.
3. Depois: `harness-design` → PRD + harness-architect.
4. ADR 009 permanece o entregável citado da fase 0; criar só depois do grill, não neste arquivo.
