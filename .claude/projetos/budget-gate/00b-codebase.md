# Budget Gate — mapa focado do código

Checagem barata em 2026-10-11, antes de fechar a ideia. Sem codebase-explorer completo. Escopo: kernels já shipados, schema de `metrics/entregas.jsonl`, hooks, e o que ainda não existe para o anel Cost. O disco vence o sketch.

## Executive Summary

O canônico já tem seis kernels de framework no disco: `agent-policies`, `evidence-gate`, `fluxo-events`, `memory-gate`, `context-builder` e `eval-gate`. Cada um tem contrato YAML na raiz, pacote em `config/`, CLI e testes. ADR 001–008 existem. ADR 009 não existe.

O anel Cost não tem kernel. Não há `budget-gate.yaml`, `config/budget_gate/`, `tests/budget_gate/` nem evento `budget_warning` / `budget_exhausted` em `fluxo-events.yaml`. Os hooks versionados freiam shell (agent-policies) e, no Claude, lint/gate condicionado a `backend/` ou `src/`. Não há hook pre-turn de orçamento.

`metrics/entregas.jsonl` tem 107 linhas (issues 1–125, com buracos). Proxies de processo já estão no schema: `gate.tentativas_ate_verde` e `intervencoes_humanas`. Nenhuma linha tem `custo_estimado`. Nove linhas (issues 117–125) trazem `eval.matched` / `eval.total`. O `/scorecard` mostra essa fração quando o par existe e não exibe custo.

`Makefile` ausente. O sketch ainda descreve Cost como adiado e cita `make test`; o disco é o estado de ship dos loops 1–3 e a ausência do Loop 4.

## Deep Dive

### 1. Kernels já shipados

| Kernel | Contrato | Pacote | CLI no disco | Testes | ADR | STATUS do fluxo |
|---|---|---|---|---|---|---|
| agent-policies | `agent-policies.yaml` | `config/agent_policies/` | `check` \| `generate` | `tests/agent_policies/` | `docs/adr/003-kernel-agent-policies-dual-runtime.md` | projeto `policies-anti-destrutivas` (anterior a esta série) |
| evidence-gate | `evidence-gate.yaml` | `config/evidence_gate/` | `collect` \| `check` | `tests/evidence_gate/` | `docs/adr/004-kernel-evidence-gate.md` | `evidencias-testes-obrigatorios` |
| fluxo-events | `fluxo-events.yaml` | `config/fluxo_events/` | `emit` \| `render` \| `truncate` \| `check` | `tests/fluxo_events/` | `docs/adr/005-kernel-fluxo-events.md` | `visao-grafica-fluxo-agentes` |
| memory-gate | `memory-gate.yaml` | `config/memory_gate/` | `append` \| `extract` \| `prefetch` | `tests/memory_gate/` | `docs/adr/006-kernel-memory-gate.md` | `.claude/projetos/memory-gate/STATUS.md` = `CONCLUÍDO — Projeto arquivado` |
| context-builder | `context-builder.yaml` | `config/context_builder/` | `render` \| `write` | `tests/context_builder/` | `docs/adr/007-kernel-context-builder.md` | `.claude/projetos/context-engineering/STATUS.md` = `CONCLUÍDO — Projeto arquivado` |
| eval-gate | `eval-gate.yaml` | `config/eval_gate/` | `run` \| `report` | `tests/eval_gate/` | `docs/adr/008-kernel-eval-gate.md` | `.claude/projetos/eval-gate/STATUS.md` = `CONCLUÍDO — Projeto arquivado` |

SI nesses STATUS da série: memory-gate e context-engineering estão em nível **a**. eval-gate está em nível **b**. Este brainstorm registra nível **b** para o budget-gate, no precedente do eval-gate.

### 2. `metrics/entregas.jsonl`

Fonte do schema: `metrics/README.md`. Campos documentados: `issue`, `titulo`, `data`, `criterios_aceite.{total,atendidos}`, `gate.{resultado,tentativas_ate_verde}`, `revisor.{veredito,bloqueantes,ressalvas}`, `intervencoes_humanas`, `commit`, `evidencias_ref`, e o par opcional `eval.matched` / `eval.total`.

Leitura do arquivo em 2026-10-11:

- 107 linhas; `issue` de 1 a 125.
- Issues ausentes: 33–40 e 107–116. O STATUS de context-engineering diz que o ship não gravou linhas; o buraco 107–116 confirma isso no JSONL.
- Chaves observadas: `commit`, `criterios_aceite`, `data`, `eval`, `evidencias_ref`, `gate`, `intervencoes_humanas`, `issue`, `notes`, `revisor`, `titulo`. `notes` aparece em alguma linha e não está na tabela do README.
- `custo_estimado`: 0 linhas.
- `eval`: 9 linhas, issues 117–125, cada uma `{"matched": 9, "total": 9}`.
- `.claude/commands/scorecard.md` (seção Eval) manda mostrar `matched/total` quando os dois inteiros existem e declarar "sem dado" na linha antiga. Não há seção de custo.

Ponto de extensão: um campo opcional novo só aparece no scorecard se o schema e o comando ganharem esse campo. Hoje o proxy de esforço é `tentativas_ate_verde` e `intervencoes_humanas`, não turns, minutos nem dólar.

### 3. Hooks

Claude (`.claude/settings.json`):

- `PreToolUse` matcher `Bash` → `.claude/hooks/agent_policies_pretooluse.sh`.
- `PostToolUse` matcher `Edit|Write` → ruff format/check, e sai 0 se não existir `backend/` nem `src/`.
- `Stop` → ruff + mypy + pytest no mesmo critério de pasta; segundo hook avisa drift (`check_context_drift.py --warn`) e sai 0.

Cursor (`.cursor/hooks.json`): um hook `beforeShellExecution` → `.cursor/hooks/agent_policies_before_shell.sh`. Famílias ativas: shell, docker, git, sql-cli, databricks-cli, terraform, k8s. `policy_source`: `agent-policies.yaml`.

Não há hook pre-turn, `UserPromptSubmit` de orçamento, nem contador de turns/minutos nesses arquivos.

### 4. fluxo-events e o que o Cost pediria

`fluxo-events.yaml` `event_types`: `phase_enter`, `phase_exit`, `agent_enter`, `agent_exit`, `task_enter`, `task_exit`, `ship_truncate`.

Não há `budget_warning` nem `budget_exhausted`. A CLI não tem subcomando de budget. O emit grava metadados de fase/agente/task.

### 5. O que não existe (budget-gate)

Confirmado ausente no disco:

- `budget-gate.yaml`
- `config/budget_gate/`
- `tests/budget_gate/`
- `docs/adr/009-*`
- `Makefile`
- strings `budget_warning`, `budget_exhausted`, `custo_estimado`, `max_turns`, `max_minutes` fora do sketch e dos guias HTML de produto

Os limites manuais de ~15 interações e 90 minutos estão no sketch (`passo-a-passo.md`, inventário §12). Não estão no código dos kernels.

### 6. Sketch que perde para o disco

- Inventário §3.13 ainda diz que ADR 006, 007 e 008 não existem. Os três arquivos estão em `docs/adr/`. ADR 009 continua ausente.
- Inventário §7 marca Loops 1–3 como foco atual e o Loop 4 como "só documentado". Os três STATUS da série estão `CONCLUÍDO`. O Loop 4 segue sem código.
- `passo-a-passo.md` seção Evaluation ainda fala em "Futuro Loop 3" e `make test`. O eval-gate está shipado e não há `Makefile`.
- README do sketch: "Custo e ontologia: documentados, fora do foco de implementação atual." O usuário confirmou abrir o Loop 4 agora. O código de custo continua ausente.
