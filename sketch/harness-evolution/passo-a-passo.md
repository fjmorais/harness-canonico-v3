# Passo a passo prático — harness já evoluído (Cursor)

> Complemento ao `plan.md` e ao inventário.  
> **Estado em 2026-10-15:** orquestração, contexto, memória, ferramentas, avaliação e confiabilidade são anéis fortes. Custo continua ausente nesta classificação. O Loop 8 continua futuro.  
> Os comandos abaixo são os que o humano (ou o agent de workflow) roda hoje. Call sites de SDD são instrução nos agents. Falha de memória, contexto e fluxo é fail-soft. O eval no fechamento bloqueia.

---

## 1. Orchestration — FORTE

Fluxo em cinco fases, Dev Loop e painel ao vivo já funcionam. Ainda falta impedir que uma etapa seja pulada, e revisar o fechamento em paralelo.

| Passo | Ação prática |
|-------|----------------|
| 1 | Ao iniciar build, abrir `/fluxo-live` ou `.claude/projetos/{slug}/fluxo/live.html` |
| 2 | Por task, emitir `task_enter` / `task_exit` (comandos em `harness-build.md`) |
| 3 | No close: `/validar` → `revisor-codigo` → `python -m config.evidence_gate check` |
| 4 | State machine explícita e review paralelo no close continuam gap de Orchestration |

---

## 3. Memory — FORTE

Cada encerramento tem uma lição aprovada ou uma dispensa. Repetir o mesmo identificador não duplica. Dado pessoal conhecido bloqueia a gravação. A leitura só devolve o que foi aprovado.

Store: `.harness/memory/sessions.jsonl` e `.harness/memory/MEMORY.md`.

| Passo | Ação prática |
|-------|----------------|
| 1 | No enter do build: `python -m config.memory_gate prefetch --slug {slug}` |
| 2 | No ship, três bullets redigidos pelo agent: `python -m config.memory_gate extract --slug {slug} --funcionou "..." --falhou "..." --nao-repetir "..."` |
| 3 | `append` é a escrita do JSONL; `extract` chama `append` e acrescenta o bloco em `MEMORY.md` |
| 4 | Segundo extract duplica a lição. O `stop` do Cursor pede o extract; o `sessionEnd` não chama a CLI |

---

## 2. Context — FORTE

A tarefa só pode estreitar as ferramentas da fase. Cada sessão guarda a própria fase. A fase seguinte exige o handoff anterior. A lista do IDE continua mostrando todas as ferramentas.

Quatro estratégias em `docs/context-builder.md`: write, select, compress, isolate. A skill `context-handoff` só roteia o write. A skill `handoff` antiga permanece.

| Passo | Ação prática |
|-------|----------------|
| 1 | Enter de fase: `python -m config.context_builder render --slug {slug} --phase N` (fase 3 aceita `--task`) |
| 2 | Exit de fase: `python -m config.context_builder write --slug {slug} --phase N --decisoes "..." --pendencias "..." --arquivos "..." --proximo "..."` |
| 3 | O `write` grava `HANDOFF.md` no slug (espelho Cursor se a pasta existir). O segundo write substitui |
| 4 | O catálogo do Cursor continua mostrando a tool; o hook nega a execução quando há fase ativa. `clear-phase` desliga o gate |

---

## 6. Evaluation — FORTE

O fechamento roda a prova e só aceita resultado deste código. Prova ausente, antiga ou vermelha para, salvo waiver com motivo, nome e referência. A opinião do segundo leitor não impede o fechamento. Não há um comando único de teste.

Casos em `tests/eval_golden/` (três rubricas: DE, infra, refactor). O `expect` é o pino. A aprovação dele fica em `tests/eval_golden/expect-approvals.json`.

| Passo | Ação prática |
|-------|----------------|
| 1 | `python -m config.eval_gate run` — sai 1 se a suíte estiver vazia ou se `matched != total` |
| 2 | `python -m config.eval_gate report` — imprime `matched` e `total` e sai 0 |
| 3 | O `harness-build` chama o `eval-judge` depois do `run`, fail-soft, em sessão limpa |
| 4 | O close grava `eval.matched` e `eval.total`. O `/scorecard` mostra a fração quando o par existe |
| 5 | O veredito não trava o ship nem o merge. `python -m config.evidence_gate check` não exige o campo |
| 6 | O `harness-ship` roda `run` e `ship-gate`. Exit 1 do `run` bloqueia. Ausente ou antigo não aceita waiver. **Seguir** só com waiver completo; **Encerrar** não grava sucesso. Não há alvo `make test` |

---

## 7. Cost — AUSENTE

Continua fora desta classificação, como no quadro anterior. O contador local existe e não entra na fila de evolução.

Contrato vigente: `budget-gate.yaml` — sessão `320` turns / `480` min, slug `560` / `960`, `soft_ratio` `0.8`. Sem moeda.

| Passo | Ação prática |
|-------|----------------|
| 1 | `python -m config.budget_gate check` — sai 1 se sessão ou slug já estourou; `status` só imprime |
| 2 | Hooks: `.claude/hooks/budget_gate_user_prompt.sh` e o par session start/end; Cursor em `.cursor/hooks.json` |
| 3 | Soft emite `budget_warning` uma vez; no teto o hook pergunta (seguir uma vez ou parar) e emite `budget_exhausted`. Parar recusa sem somar |
| 4 | No close, `custo_estimado` é `{turns, minutes}`. O `/scorecard` mostra o par ou declara sem dado |
| 5 | A ADR 009, decisão 2, segue o YAML (320/480 e 560/960) e aponta a pergunta para a ADR 015. O `CLAUDE.md` ainda cita 120/480 e 160/960. Use o YAML. No teto o hook pergunta. Recusar o prompt não impede merge. Sem moeda |

---

## 8. Governance — PARCIAL

O freio na sessão e o manual do portal existem. Ninguém confirmou que a proteção do repositório remoto está ligada. A busca de CPF roda antes do commit, e não como trava do Git.

Três estados da §1.3: freio local, playbook, remote aplicado. Remote aplicado só depois de confirmação humana. Este repositório não tem essa confirmação.

| Passo | Ação prática |
|-------|----------------|
| 1 | Shell: `python -m config.agent_policies check "comando"`. Precedência `deny`, depois `pr`, depois `ask` |
| 2 | `pr` bloqueia na sessão, pede pull request e ignora `HARNESS_ALLOW_DESTRUCTIVE` |
| 3 | Famílias `airflow` e `databricks-uc` só disparam com a marca do perfil |
| 4 | Antes do commit: `python -m config.agent_policies.pii_scan --repo . --profile .harness/policies/project_profile.yaml` (CPF e e-mail mascarados; não é git hook) |
| 5 | Para ligar o portal: seguir `docs/governance-playbook.md` (Azure DevOps e GitHub, sem API) |

---

## 4. Tools — FORTE

O registro confere nome, permissão e tamanho. Não executa a ferramenta. context7 e postgres nascem desligados, ligam só quando a fase pede aquela, e desligam no fim.

O dispatcher valida e devolve JSON. Não invoca a tool e não sobe processo.

| Passo | Ação prática |
|-------|----------------|
| 1 | `python -m config.tool_registry dispatch --tool NOME --args '{}' --manifest CAMINHO` |
| 2 | Sucesso: exit 0 e `{"ok": true}`. `retryable` sai 1. `permission` e `schema_violation` saem 2 |
| 3 | Escrita sem `--escalated` devolve `permission` |
| 4 | `.mcp.json` nasce vazio. `extras-apply --tools context7 --dest .mcp.json` liga só essa. `clear-phase` desliga |
| 5 | Tool fora do contrato sai `schema_violation` no campo `tool`, não `retryable` |

---

## 5. Reliability — FORTE

O Dev Loop anota o comando arriscado e para depois de três falhas seguidas da validação. Pipeline e fluxo do projeto também lembram o passo e perguntam se ele ficou no meio.

Ledger do Dev Loop: `.claude/dev/progress/LEDGER_{NOME}.jsonl`. Pipeline: `LEDGER_PIPELINE_{PROJETO}.jsonl`. Fluxo: `LEDGER_FLUXO_{SLUG}.jsonl`. Sem hook.

| Passo | Ação prática |
|-------|----------------|
| 1 | Antes de shell `deny` / `pr` / `ask` no Dev Loop: `python -m config.reliability_gate check --prompt PROMPT_{NOME}.md --task-line "LINHA" --pattern-id ID --command "..."` |
| 2 | Exit 0 e `action: run`: o `pending` já foi gravado. Rode o shell fora do lock. Exit 0 do shell → `record --status committed` |
| 3 | Exit 0 e `action: skip`: não rode o shell. Exit 2 e `action: ask`: pare. O humano escolhe `skip` ou `rerun` |
| 4 | Depois de `/validar`: `record --breaker pass` ou `record --breaker fail`. Três falhas abrem o breaker. Essa trava continua só no Dev Loop |
| 5 | `--resume` não escolhe `skip`, `rerun` nem `reset`. No pipeline e no fluxo, o `check` usa `--scope` e não recebe `--command` |

---

## Ontologia de negócio — ainda não começou

Falta o vocabulário do negócio: a dor, as fontes e o sentido das palavras antes de desenhar o projeto.

Ainda não há ADR da ontologia, KB `ontologia-negocio` nem skill `business-context`. A ADR 013 já foi usada nos hooks de memória e de contexto. Não implementar neste passo.

Quando for a hora: ADR nova, KB, skill de entrevista dor → fontes → semântica, gate em `harness-define` antes de `harness-design`, grafo no PRD. Sem grafo runtime.

---

## Nesta semana (com os kernels que já existem)

1. Prefetch de memória no build e extract no ship.  
2. `render` / `write` do context-builder em cada fase.  
3. Close: `/validar` → `eval_gate run` → revisor → `evidence_gate check`. O eval não substitui o evidence-gate.  
4. `budget_gate status` se a sessão alongar. `pii_scan` no diff preparado. Reliability-gate antes de shell classificado pelo freio.
