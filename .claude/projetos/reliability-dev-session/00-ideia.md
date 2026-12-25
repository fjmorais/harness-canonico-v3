# Reliability dev-session

## Ideia

Ele quer evoluir o harness v2 canônico nos anéis Orchestration, Context, Memory, Tools, Reliability, Evaluation, Cost e Governance. O ponto desta sessão é o Loop 7 — Reliability dev-session (anel Reliability) — P1.

Problema: recovery de sessão de dev, não de pipeline.

| Fase SDD | Entregáveis | Critério de sucesso |
|---|---|---|
| 0 — Ideia | ADR 012 | Escopo: Dev Loop durável + checkpoints pós side-effect |
| 1 — Requisitos | Política checkpoint por consequência | Lista o que checkpoint vs recompute |
| 2 — Design | Estado Dev Loop em `.claude/dev/progress/` | Retomar PROMPT após crash |
| 3 — Implementar | Idempotency keys em commands destrutivos; circuit breaker | Retry não repete side effect |
| 4 — Encerrar | Update `DEV-LOOP.md`; testes recovery | Dev Loop retoma de estado consistente |

Fontes: `sketch/harness-evolution/plan.md` (Loop 7), `sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md` §6.5, `sketch/harness-evolution/passo-a-passo.md` seção Reliability, `sketch/harness-evolution/README.md`. Evoluir em cima de `--resume`, PROGRESS.md, agent-policies, git hygiene e handoff do Loop 2 (context-builder), sem reinventar.

Isto é evolução do framework Agent Harness Canônico v2, no mesmo padrão de `tool-registry`, `budget-gate` e `eval-gate`. CONTEXT_REBIND não se aplica: o alvo é o canônico, não um produto filho.

ADR 012 é o próximo artefato de escopo da fase 0 no plano. Este brainstorm não redige o ADR e não implementa o kernel.

## SI Assessment

Nível: a — Não — apenas dados abertos, sintéticos ou públicos.

Declaração humana em 2026-10-13.

Implicações:
- Harness mínimo de SI, já presente em `rules/seguranca.md`.
- Sem `[AVISO_LGPD]`.
- Sem deny list extra de escrita em produção por causa deste nível.
- Sem `rules/pii.md` novo neste SDD.

## Nota SI

O checkpoint de Dev Loop não persiste secret nem PII. Isso é invariante do canônico. A nota não eleva o SI Assessment para c ou d.

## Tipo de Projeto

e — Outro: evolução do framework canônico (Agent Harness Canônico v2), não produto filho.

Stack prevista: Dev Loop durável em cima de `--resume`, PROGRESS.md, `.claude/dev/progress/`, `config/agent_policies/`, git hygiene e handoff do `config/context_builder/` (Loop 2). Checkpoints após side-effect, idempotency keys em commands destrutivos e circuit breaker. Gates de runtime de pipeline, AI-DEV-KIT e Medallion não se aplicam.

## Escopo Loop 7

| Fase SDD | Entregáveis | Critério de sucesso |
|---|---|---|
| 0 — Ideia | ADR 012 | Escopo: Dev Loop durável + checkpoints pós side-effect |
| 1 — Requisitos | Política checkpoint por consequência | Lista o que checkpoint vs recompute |
| 2 — Design | Estado Dev Loop em `.claude/dev/progress/` | Retomar PROMPT após crash |
| 3 — Implementar | Idempotency keys em commands destrutivos; circuit breaker | Retry não repete side effect |
| 4 — Encerrar | Update `DEV-LOOP.md`; testes recovery | Dev Loop retoma de estado consistente |

Estado atual (inventário §6.5): `--resume` + PROGRESS.md; policies; git hygiene. Sem idempotency keys nem circuit breaker.

Alvo: checkpoint após side-effect; estado Dev Loop em `.claude/dev/progress/`; se `/validar` falhar 3× na mesma task → parar (hoje regra manual, `passo-a-passo.md` seção Reliability).

## Fora de escopo

- Recovery de pipeline de dados.
- Reinventar `agent-policies`, `evidence-gate` ou `context-builder`.
- Redigir o ADR 012 ou implementar o kernel neste brainstorm.

## Dependência

Loop 7 depende do Loop 2 (handoff). O handoff já está shipado neste canônico (`context-builder`). A evolução parte desse handoff, de `--resume`, de PROGRESS.md, de agent-policies e de git hygiene.

## Git

- Branch: `feat/reliability-dev-session` (isolada do tronco antes destes artefatos).
- HEAD no preflight: `7438805` (`7438805828b5c6ac5ee0a77c84ecfa7edd548382`).
- Tronco: `master`. Fetch `git fetch origin` exit 0 em 2026-10-13. Sem symref `origin/HEAD`; o tronco usado foi `master`.
- Upstream: ainda não configurado. Working tree limpa antes de gravar.
- Tronco: nunca commitar SDD direto no `master`/`main`.

## Próximos passos

1. Rode `/grill-me` para aprofundar a ideia. O mapeamento fino fica para o grill, com ponteiros: `DEV-LOOP.md`, `.claude/dev/`, `config/agent_policies/`, `config/context_builder/`, `docs/adr/` (próximo número livre: 012; o arquivo ainda não existe).
2. Ao terminar, use `harness-define` para estruturar os requisitos.
3. Depois: `harness-design` → PRD + harness-architect.
