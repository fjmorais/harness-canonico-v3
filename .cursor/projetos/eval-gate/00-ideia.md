# Eval Gate

## Ideia

Quer evoluir o projeto harness v2 canônico. Pontos de evolução: Orchestration, Context, Memory, Tools, Reliability, Evaluation, Cost, Governance.

Base: pasta `/DATALAKE/workspace/fabiano/agent-harness-canonico-v2/sketch/harness-evolution` (leia `plan.md` Loop 3, `INVENTARIO-E-EVOLUCAO-HARNESS.md` §6.6, `passo-a-passo.md` seção Evaluation, `README.md`).

Terceiro ponto a evoluir: **eval-gate** (anel Evaluation) — P0.

O usuário confirmou: "Vamos atacar o eval-gate (anel Evaluation) — P0?"

Problema: gate verde ≠ regressão; mudança no harness não tem prova mecânica.

| Fase SDD | Entregáveis | Critério de sucesso |
|---|---|---|
| 0 — Ideia | ADR 008; escopo: eval offline + judge separado | Separação geração ≠ avaliação explícita |
| 1 — Requisitos | eval-gate.yaml; rubricas por tipo (DE, infra, refactor) | ≥ 3 casos golden por rubrica |
| 2 — Design | config/eval_gate/; agent eval-judge (workflow/) | Judge não herda narrativa do builder |
| 3 — Implementar | CLI run \| report; CI no canônico (make test + eval) | Regressão falha se score cair |
| 4 — Encerrar | Integração evidence-gate no close; /scorecard estendido | Métrica eval por entrega |

Não fazer neste loop: eval online em produção, multi-model ensemble.

Contexto do inventário (o disco vence se divergir do sketch):

- Hoje: `/validar` (lint/type/test) ≠ aceite de comportamento; revisor no mesmo runtime; judge OpenRouter não bloqueia; evidence-gate prova comando/exit, não rubrica de qualidade do harness.
- Alvo: geração ≠ avaliação (pós-gate separado); golden cases por tipo (DE, infra, refactor); agent `eval-judge` que não herda a narrativa do builder; CI `make test` + eval; regressão se score cair; amarrar eval-gate no close junto com evidence-gate.
- Loop 3 é independente; CI após Loop 1 mínimo.

### Problema

Gate verde não é regressão. Mudança no harness não tem prova mecânica de qualidade.

### Fases 0–4 (texto do usuário)

| Fase SDD | Entregáveis | Critério de sucesso |
|---|---|---|
| 0 — Ideia | ADR 008; escopo: eval offline + judge separado | Separação geração ≠ avaliação explícita |
| 1 — Requisitos | eval-gate.yaml; rubricas por tipo (DE, infra, refactor) | ≥ 3 casos golden por rubrica |
| 2 — Design | config/eval_gate/; agent eval-judge (workflow/) | Judge não herda narrativa do builder |
| 3 — Implementar | CLI run \| report; CI no canônico (make test + eval) | Regressão falha se score cair |
| 4 — Encerrar | Integração evidence-gate no close; /scorecard estendido | Métrica eval por entrega |

### Fora deste loop

Eval online em produção e multi-model ensemble ficam de fora.

ADR 008 é o próximo entregável da fase 0, depois do grill. Não foi criado neste turno. O kernel `eval-gate` não foi implementado.

## Alvo

Evolução do kernel `eval-gate` no canônico (Agent Harness v2), não produto-filho. CONTEXT_REBIND não se aplica. `CLAUDE.md` e `AGENTS.md` não foram reescritos neste turno.

## SI Assessment

Nível: b — Sim; dados de usuários, sem PII direto (logs de acesso, métricas).

Implicações:
- Não logar PII.
- Métricas e logs de sessão sem identificador direto.
- O harness mínimo de SI já presente em `rules/seguranca.md` continua valendo.
- Sem `[AVISO_LGPD]` neste nível. Esse aviso é do nível c.

## Tipo de Projeto

e — Outro: evolução de framework no canônico, sem produto.

Stack prevista: mesmo formato dos kernels já shipados — contrato YAML na raiz (`eval-gate.yaml`), pacote `config/eval_gate/`, CLI `run|report`, seed KEEP se o grill confirmar, testes pytest, agent `eval-judge` em `workflow/`, amarração no close com o evidence-gate e extensão do `/scorecard`. Gates de pipeline, Medallion e AI-DEV-KIT não se aplicam.

## Loops anteriores (disco)

Loop 3 é independente. O sketch não é a fonte do estado de ship.

- Loop 1 `memory-gate`: `.claude/projetos/memory-gate/STATUS.md` está `CONCLUÍDO — Projeto arquivado`.
- Loop 2 `context-engineering`: `.claude/projetos/context-engineering/STATUS.md` está `CONCLUÍDO — Projeto arquivado`.
- `make test` citado no sketch não existe no disco (`Makefile` ausente). O mapa em `00b-codebase.md` registra o que o código prova hoje.

## Git

- Branch: `feat/eval-gate` (criada no brainstorm com acordo explícito do humano; nome validado por `GitHygieneContract` contra `git-hygiene.yaml`).
- Base: SHA de `master` no momento da criação — `0a8d7b3` (`0a8d7b3aead82256b819483a3cc55631546bdb75`).
- Fetch: o sandbox devolveu 403 do proxy; fora do sandbox o `git fetch origin` concluiu. `master` local estava igual a `origin/master` (0 à frente, 0 atrás). O remoto estava sincronizado. Acordo `branch-local` não se aplica.
- Tronco: nunca commitar SDD direto no `master`/`main`.

## Próximos passos

0. Repo já mapeado — ver `00b-codebase.md` antes do grill.
1. Rode `/grill-me` para aprofundar a ideia.
2. Ao terminar, use `harness-define` para estruturar os requisitos.
3. Depois: `harness-design` → PRD + harness-architect.
4. ADR 008 permanece o entregável citado da fase 0; criar só depois do grill, não neste arquivo.
