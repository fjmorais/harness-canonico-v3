# Tool Registry

## Ideia

Eu quero evoluir o projeto harness v2 canônico, pois temos diversos pontos de evolução que vão desde:

- Orchestration
- Context
- Memory
- Tools
- Reliability
- Evaluation
- Cost
- Governance

Baseado nos arquivos que estão na pasta `/DATALAKE/workspace/fabiano/agent-harness-canonico-v2/sketch/harness-evolution`, o quinto ponto a evoluir seria Tool Registry (anel Tools) — P1.

Problema: tools sem contrato formal; MCPs carregados em excesso.

| Fase SDD | Entregáveis | Critério de sucesso |
|---|---|---|
| 0 — Ideia | ADR 011 | Escopo: registry + dispatcher, não novos MCPs |
| 1 — Requisitos | Schema tool JSON; error shapes padronizados | retryable, permission, schema_violation |
| 2 — Design | config/tool_registry/; mount on-demand por task | Integração Context Builder (Loop 2) |
| 3 — Implementar | Dispatcher validate → execute; tests | Unknown tool → erro retryable |
| 4 — Encerrar | Update MCP docs; install propaga registry | Tools de escrita exigem escalação |

No sketch esse ponto é o Loop 6 (anel Tools, P1) e vem depois do Loop 2 / Context Builder. O mapa em `00b-codebase.md` registra o que o código prova hoje.

ADR 011 é o entregável citado da fase 0, depois do grill. Não foi criado neste turno. O kernel `tool_registry` não foi implementado.

## Alvo

Evolução do kernel Tool Registry no canônico (Agent Harness v2), não produto-filho. CONTEXT_REBIND não se aplica. `CLAUDE.md` e `AGENTS.md` não foram reescritos neste turno.

## SI Assessment

Nível: a — Não; apenas dados abertos, sintéticos ou públicos.

Declaração humana em 2026-10-13.

Implicações:
- Harness mínimo de SI já presente em `rules/seguranca.md`.
- Sem `[AVISO_LGPD]`.
- Sem deny list extra de escrita em produção por causa deste nível.
- Sem `rules/pii.md` novo neste SDD.

## Tipo de Projeto

e — Outro: evolução de framework no canônico, sem produto.

Stack prevista: mesmo formato dos kernels já shipados — contrato YAML na raiz, pacote `config/tool_registry/`, dispatcher validate → execute, error shapes `retryable`, `permission` e `schema_violation`, mount on-demand integrado ao Context Builder, propagação pelo install. Gates de pipeline, Medallion e AI-DEV-KIT não se aplicam: a ideia não descreve pipeline, medallion, bronze, silver, gold, ingestão, DLT nem Spark.

## Git

- Branch: `feat/tool-registry` (criada pelo usuário antes de gravar o SDD; nome cabe em `git-hygiene.yaml`).
- Base: `78b5aa7` (`78b5aa7030c61575a08f81abd77fa0c572165a84`), igual a `origin/master` no momento do preflight.
- Fetch: o terminal do usuário concluiu `git fetch origin` com exit 0 em 2026-10-13. `refs/remotes/origin/HEAD` não existe neste clone; o tronco usado foi `master`.
- A branch local ainda não tem upstream.
- Tronco: nunca commitar SDD direto no `master`/`main`.

## Próximos passos

0. Repo já mapeado — ver `00b-codebase.md`.
1. Grill concluído — ver `01-grill.md` (decisões 1–17).
2. Use `harness-define` para estruturar os requisitos.
3. Depois: `harness-design` → PRD + harness-architect.
4. ADR 011 permanece o entregável citado da fase 0. O grill não criou o ADR; ele entra no `harness-define` / `harness-design`.
