# Inventário amplo do Agent Harness Canônico v2 e mapa de evolução

> **Documento de trabalho** do estado real do canônico frente aos 8 anéis.  
> **Data da auditoria:** 2026-10-14 (consolidação anterior: 2026-08-27, obsoleta nos anéis 1–7).  
> **Repositório alvo:** `/DATALAKE/workspace/fabiano/agent-harness-canonico-v2`  
> **Método:** leitura de `sketch/harness-evolution/` cruzada com ADRs, contratos YAML, `config/`, testes, agents e contagem por glob. Sem `make test` nesta auditoria.

**Orquestração, contexto, memória, ferramentas, avaliação e confiabilidade são anéis fortes.** Custo continua ausente nesta classificação, como no quadro anterior. O Loop 8 não começou. O quadro abaixo é o diagnóstico de hoje. A tabela de loops, em seguida, guarda a evidência para quem for implementar.

---

## 0. Diagnóstico — 8 anéis hoje

| | Anel | Status | Diagnóstico |
|---|------|--------|-------------|
| 1 | **Orchestration** | **FORTE** | Fluxo em cinco fases, Dev Loop e painel ao vivo já funcionam. Ainda falta impedir que uma etapa seja pulada, e revisar o fechamento em paralelo. |
| 2 | **Context** | **FORTE** | A tarefa só pode estreitar as ferramentas da fase. Cada sessão guarda a própria fase. A fase seguinte exige o handoff anterior. A lista do IDE continua mostrando todas as ferramentas. |
| 3 | **Memory** | **FORTE** | Cada encerramento tem uma lição aprovada ou uma dispensa. Repetir não duplica. Dado pessoal conhecido bloqueia a gravação. A leitura só devolve o que foi aprovado. |
| 4 | **Tools** | **FORTE** | O registro confere nome, permissão e tamanho. Não executa a ferramenta. context7 e postgres nascem desligados, ligam só quando a fase pede aquela, e desligam no fim. |
| 5 | **Reliability** | **FORTE** | O Dev Loop anota o comando arriscado e para depois de três falhas seguidas da validação. Pipeline e fluxo do projeto também lembram o passo e perguntam se ele ficou no meio. |
| 6 | **Evaluation** | **FORTE** | O fechamento roda a prova e só aceita resultado deste código. Prova ausente, antiga ou vermelha para, salvo waiver com motivo, nome e referência. A opinião do segundo leitor não impede o fechamento. Não há um comando único de teste. |
| 7 | **Cost** | **AUSENTE** | Continua fora desta classificação, como no quadro anterior. O contador local existe e não entra na fila de evolução. |
| 8 | **Governance** | **PARCIAL** | O freio na sessão e o manual do portal existem. Ninguém confirmou que a proteção do repositório remoto está ligada. A busca de CPF roda antes do commit, e não como trava do Git. |

**Kernels já existentes:** `agent-policies`, `evidence-gate`, `fluxo-events`, `data-check`, `memory-gate`, `context-builder`, `eval-gate`, `tool-registry`, `reliability-gate`.

### Estado dos loops (evidência)

| Loop | Anel | Status | Evidência | Ressalva | Próximo |
|------|------|--------|-----------|----------|---------|
| 1 | Memory | forte | `docs/adr/017-memory-aprovacao.md`, ADR 006, ADR 013, `config/memory_gate/` | A proposta fica pendente até uma pessoa aprovar. O mesmo run-id não duplica. CPF ou e-mail conhecidos bloqueiam a gravação | `aprovar` ou `dispensar`; `pendencias` mostra o que ficou sem decisão |
| 2 | Context | forte | `docs/adr/016-context-sessao-handoff.md`, ADR 007, ADR 013, `config/context_builder/` | A lista do IDE continua visível. A execução segue a fase da sessão. Da fase 1 em diante o handoff anterior é obrigatório | `render` confirma a leitura; `clear-phase` no ship |
| 3 | Evaluation | forte | `docs/adr/018-eval-forte.md`, `docs/adr/008-kernel-eval-gate.md`, `docs/adr/014-eval-ship-ask.md`, `eval-gate.yaml`, `config/eval_gate/`, `.claude/agents/workflow/eval-judge.md`, `tests/eval_golden/` | Veredito não bloqueia merge. Sem alvo `make test` (WON'T da ADR). `evidence-gate check` não exige o campo. Exit 1 do `run` bloqueia o ship, salvo waiver completo (ADR 018). O fechamento roda a prova | `python -m config.eval_gate run` |
| 4 | Cost | ausente | O contador existe (ADR 009, ADR 015, `budget-gate.yaml`). Esta classificação não pede evolução dele | Continua fora do quadro, como antes | Não evoluir neste mapa |
| 5 | Governance | shipado com ressalva | `docs/adr/010-governance-reforcada.md`, `agent-policies.yaml` (severidade `pr`), `docs/governance-playbook.md`, `.claude/skills/pii-scan/SKILL.md`, `.claude/rules/seguranca.md` | Freio local e playbook existem. Remote aplicado deste repositório não tem confirmação humana. Trilha única evidence+fluxo+entregas é WON'T. `pii-scan` não é git hook | Humano segue o playbook se quiser o portal |
| 6 | Tools | forte | `docs/adr/020-tools-extras-sob-demanda.md`, `docs/adr/011-kernel-tool-registry.md`, `tool-registry.yaml`, `config/tool_registry/` | `.mcp.json` nasce vazio. `extras-apply` liga só a integração pedida. `clear-phase` desliga. O dispatcher não invoca a tool | `dispatch` confere; o Cursor lê o arquivo |
| 7 | Reliability | forte | `docs/adr/019-reliability-pipeline-fluxo.md`, `docs/adr/012-kernel-reliability-dev-session.md`, `reliability-gate.yaml`, `config/reliability_gate/` | Sem hook. A trava de três `/validar` continua só no Dev Loop. Pipeline e fluxo perguntam se o passo ficou no meio. O comando não entra na linha | `check` no Dev Loop, no pipeline e no fluxo |
| 8 | Context + Memory | não iniciado | ADR 013 cobre só o hook de extract e o gate de tools. Continua ausente: KB `ontologia-negocio` e skill `business-context` | O plano original do Loop 8 permanece o backlog. Esta linha não implementa o loop | SDD próprio do Loop 8 |

Contagens em 2026-10-14 (glob, espelho `.claude/` e `.cursor/`): **34 agents**, **26 skills**, **24 commands**, **21 KBs**, **12 rules**. Detalhe na §3.

---

## 1. Para que serve este documento

1. **Inventariar** agents, skills, commands, rules, KBs, kernels, hooks e fluxos que o canônico tem hoje.
2. **Diagnosticar** os 8 anéis com o código, não com o sketch de agosto.
3. **Cruzar** o canônico com Converge, Seamwise e Task-Spec como referência de autoridade — esses gaps continuam, os loops 1–7 não os fecham.
4. **Apontar o próximo passo:** Loop 8. Os loops 1–7 não voltam para a fila de “começar por memory-gate”.

**Fora de escopo permanente:** Dark Factory, monitoramento 24/7, auto-healing operacional de pipelines, PR automático para deploy em produção.

**Ainda fora do código:**

| Tema | Por que continua de fora | Onde está o backlog |
|------|--------------------------|---------------------|
| **Ontologia de negócio** | Ainda sem o vocabulário do negócio. A ADR 013 foi usada nos hooks de memória e de contexto, não neste loop | Loop 8, §13 |
| **Proteção do repositório remoto** | O manual existe. Ninguém confirmou que a proteção deste repositório está ligada | Loop 5, ADR 010 |
| **Anel de custo** | Ausente nesta classificação, como no quadro anterior | Loop 4, sem fila nova |

---

## 2. O que o harness é (e o que não é)

O canônico é um **framework de governança de agentes** (Claude Code + Cursor), não um produto de aplicação.

| É | Não é |
|---|---|
| Fonte de agents, skills, KBs, rules, commands | Código de produto de negócio |
| Propagação via `/install-harness` (`install_harness.py` + `stack_map.json`) | Cópia manual de `.claude/` para filhos |
| Três níveis: vibe → Dev Loop → SDD 0–4 | Fábrica autônoma |
| Kernels YAML + engines Python em `config/` | Billing cloud, sandbox de execução, fleet Manager |
| Dual-runtime: `.claude/` espelhado em `.cursor/` | Bloqueio server-side já ligado neste remote |

**Invariante de autoridade:** capacidade duplicada é aceitável; autoridade duplicada não.  
Os kernels 1–7 seguem essa regra: cada um tem YAML, pacote e CLI próprios. O canônico ainda acumula decomposição, contrato de task, execução e aceite no mesmo fluxo (`to-tasks` + `harness-build` + `evidence-gate`). Eval-gate não virou o aceite. Evidence-gate não exige o campo de eval.

**§1.3:** freio local (hook, githook, manifesto) e playbook (`docs/governance-playbook.md`) existem. Remote aplicado só entra depois de confirmação humana. Este texto não afirma que o remote deste repositório está protegido.

---

## 3. Inventário — o que o canônico tem hoje

Contagens em 2026-10-14:

| Artefato | Qtd | Método |
|----------|-----|--------|
| Agents | 34 | glob `.claude/agents/**/*.md` = 35 arquivos, menos `README.md`. O mesmo 35−1 em `.cursor/agents/`. O agent novo desde 2026-08-27 é `eval-judge` |
| Skills | 26 | glob `.claude/skills/*/SKILL.md`. Além das 21 de agosto: `context-handoff`, `pii-scan`, `documentation-writer`, `find-skills`, `to-brd` |
| Commands | 24 | glob `.claude/commands/**/*.md` = 25, menos `README.md` (10 raiz + 7 data-engineering + 7 visual-explainer) |
| KBs | 21 | glob `.claude/kb/*/index.md` |
| Rules | 12 | glob `.claude/rules/*.md`. Espelho: 12 `.cursor/rules/*.mdc`. Fixtures em `tests/eval_golden/` ficam fora da conta |

### 3.1 Níveis de uso

```text
NÍVEL 1 — Vibe coding     prompt solto                         < 30 min
NÍVEL 2 — Dev Loop        /dev + PROMPT.md + exit code         1–4 h
NÍVEL 3 — Harness SDD     /novo-projeto + harness-*            multi-dia
```

### 3.2 Fluxo SDD (nível 3)

```text
/novo-projeto          → harness-brainstorm  → 00-ideia.md + STATUS.md + SI
/grill-me              → entrevista
harness-define         → 01-grill.md + context_builder render/write fase 1
/to-prd                → PRD.md → 02-prd.md
harness-design         → /harness-architect → 03-harness.md
/to-tasks              → tasks/{slug}/NN-*.md → 04-tasks-index.md
[/to-issues]           → GitHub Issues (opt-in)
harness-build          → prefetch memória, render fase 3, /validar, eval_gate run,
                         revisor-codigo, evidence-gate, entregas.jsonl
harness-ship           → extract memória, write fase 4, /sync-context, 05-retro.md, /scorecard
```

Checkpoints de `/novo-projeto`: `salvar-grill`, `salvar-prd`, `salvar-harness`, `salvar-tasks`, `shippar`.

Artefatos por projeto: `.claude/projetos/{slug}/` (espelho `.cursor/projetos/`).

### 3.3 Dev Loop (nível 2)

Ciclo: `LOAD → VALIDATE → PICK (RISKY→CORE→POLISH) → EXECUTE → VERIFY → UPDATE → CHECK → LOOP → LOG → SYNC`

| Peça | Path |
|------|------|
| Conceito | `DEV-LOOP.md` (inclui o reliability-gate) |
| Agentes | `prompt-crafter`, `dev-loop-executor` |
| PROMPT | `.claude/dev/tasks/PROMPT_*.md` |
| Recovery | `PROGRESS.md` (memory bridge) |
| Side effect | `.claude/dev/progress/LEDGER_{NOME}.jsonl` |
| Flags | `--mode hitl\|afk`, `--resume`, `--dry-run`, `--max N` (padrão 30) |
| Telemetria | slug sintético `dev-loop-{nome}` via `slug_from_prompt_path` |

### 3.4 Agents (34)

**workflow/** — 13, incluindo `eval-judge`

| Agente | Papel |
|--------|--------|
| `harness-brainstorm` | Ideia, SI, tipo de projeto; `context_builder write` fase 0 |
| `harness-define` | Requisitos; `render`/`write` fase 1 |
| `harness-design` | PRD + harness-architect; write fase 2 |
| `harness-build` | Task a task, prefetch, eval-gate, emits fluxo |
| `harness-iterate` | Cascata consciente de mudança de fase |
| `harness-ship` | Close, extract, scorecard, retro, truncate fluxo |
| `eval-judge` | Sessão limpa; diff + rubrica; fail-soft; não trava o ship |
| `guia-brainstorm` / `guia-escopo` / `guia-roteiro` / `guia-etapas` / `guia-publish` / `guia-iterate` | Pipeline de guias didáticos |

**architect/** — 5: `agent-creator`, `kb-architect`, `rag-architect`, `sql-architect`, `search-strategy-advisor`

**dev/** — 6: `codebase-explorer`, `meeting-analyst`, `prompt-engineer`, `revisor-codigo`, `prompt-crafter`, `dev-loop-executor`

**data-engineering/** — 10: `pipeline-architect`, `schema-designer`, `lakehouse-architect`, `data-platform-engineer`, `dbt-specialist`, `spark-engineer`, `sql-optimizer`, `streaming-engineer`, `data-contracts-engineer`, `data-quality-analyst`

Roteamento: só `description:` no frontmatter. Escalação está em `.claude/agents/README.md`.

### 3.5 Skills (26)

| Skill | Papel |
|-------|--------|
| `install-harness` | Propagação canônico → filho (`stack_map.json`) |
| `harness-architect` | Entrevista de stack → `.claude/` do alvo |
| `grill-me` / `grill-with-docs` | Entrevista de requisitos |
| `to-prd` / `to-tasks` / `to-issues` / `to-brd` | Spec → PRD, tasks, Issues, BRD |
| `sync-context` | Drift CLAUDE/CONTEXT/AGENTS |
| `handoff` | Compactação de sessão (skill antiga; permanece) |
| `context-handoff` | Só roteia o `write` do context-builder |
| `new-adr` | ADRs imutáveis |
| `adversarial-judge` | Segundo modelo via OpenRouter (consultivo) |
| `pii-scan` | CPF e e-mail no diff preparado; não é git hook |
| `write-a-skill` / `make-readme` / `gen-tests` / `documentation-writer` / `find-skills` | Metaprodução e catálogo aberto |
| `de-conformidade` / `cloud-secrets` | DE + vaults |
| `create-rag-pipeline` / `search-strategy-check` | RAG |
| `visual-explainer` / `excalidraw-diagram` / `guia-architect` | Visual / guias |

### 3.6 Commands (24)

**Raiz:** `/novo-projeto`, `/novo-guia`, `/dev`, `/nova-branch`, `/git-ajuda`, `/validar`, `/scorecard`, `/sync-context`, `/evidencias`, `/fluxo-live`

**data-engineering/:** `/pipeline`, `/schema`, `/data-quality`, `/lakehouse`, `/sql-review`, `/data-contract`, `/migrate`

**visual-explainer/:** `/generate-web-diagram`, `/generate-slides`, `/generate-visual-plan`, `/diff-review`, `/plan-review`, `/project-recap`, `/fact-check`

### 3.7 Rules (12)

`agente`, `definicao-de-pronto`, `seguranca`, `git-hygiene`, `estilo-codigo`, `testes`, `backend`, `frontend`, `pipeline`, `rag`, `langgraph`, `multi-tenant`

`seguranca.md` nomeia os três estados da §1.3, a severidade `pr` e o playbook. DoD (`definicao-de-pronto.md`): gate `/validar` + evidence-gate + rules + revisor + critérios + ADR se contestável + `entregas.jsonl` + `/sync-context` no close do fluxo. Eval e budget não entram como gate bloqueante dessa rule.

### 3.8 Knowledge bases (21 domínios)

`airflow`, `azure-keyvault`, `cloud-platforms`, `data-modeling`, `data-quality`, `databricks`, `dbt`, `design-instrucional`, `fastapi`, `lakehouse`, `langgraph`, `multi-tenant`, `observabilidade`, `oci-vault`, `pipeline`, `rag`, `spark`, `sql-patterns`, `streaming`, `supabase`, `testing`

Não existe domínio `ontologia-negocio`. Índice: `.claude/kb/_index.yaml`.

### 3.9 Kernels (contratos YAML + engines)

| Kernel | Contrato | Engine | CLI | Semântica |
|--------|----------|--------|-----|-----------|
| Agent-policies | `agent-policies.yaml` | `config/agent_policies/` | `check\|generate` | `deny` / `pr` / `ask` |
| Evidence-gate | `evidence-gate.yaml` | `config/evidence_gate/` | `collect\|check` | prova mecânica por task |
| fluxo-events | `fluxo-events.yaml` | `config/fluxo_events/` | `emit\|render\|truncate` | telemetria fail-soft |
| Git hygiene | `git-hygiene.yaml` | `config/git_hygiene/` | `/nova-branch` | convenção + adapter Azure/GitHub |
| Data engineering | `data-engineering.yaml` | `config/canonical_data_check/` + `config/data_engineering/` | `validate\|baseline\|compare\|report\|explain` | pacotes A–E |
| Memory-gate | `memory-gate.yaml` | `config/memory_gate/` | `prefetch\|append\|extract` | episódica + semântica, sem LLM |
| Context-builder | `context-builder.yaml` | `config/context_builder/` | `render\|write` | contexto por fase, sem LLM |
| Eval-gate | `eval-gate.yaml` | `config/eval_gate/` | `run\|report` | eval offline; `expect` é o pino |
| Budget-gate | `budget-gate.yaml` | `config/budget_gate/` | `check\|status` | contador local, sem moeda |
| Tool-registry | `tool-registry.yaml` | `config/tool_registry/` | `dispatch` | valida; não invoca tool |
| Reliability-gate | `reliability-gate.yaml` | `config/reliability_gate/` | `check\|record\|status\|skip\|rerun\|reset` | ledger do Dev Loop |

Install foundation copia esses YAML. Trecho visto em `.claude/skills/install-harness/scripts/stack_map.json` (`memory-gate.yaml`, `context-builder.yaml`, `eval-gate.yaml`, `budget-gate.yaml`, `tool-registry.yaml`, `reliability-gate.yaml`, skill `pii-scan`).

**Evidence-gate** continua ortogonal: não exige `eval.*` nem `custo_estimado`. **fluxo-events** reconhece `budget_warning` e `budget_exhausted` sem mover a fase (`config/fluxo_events/render.py`).

### 3.10 Hooks e git

| Runtime | Hook | Função |
|---------|------|--------|
| Claude | `PreToolUse` Bash | `agent_policies_pretooluse.sh` |
| Claude | `budget_gate_*.sh` | session start/end e prompt (`config.budget_gate.hook_entry`) |
| Claude | `PostToolUse` Edit/Write | ruff format/fix em `backend`/`src` |
| Claude | `Stop` | ruff + mypy + pytest **se** existir `backend`/`src`; drift de contexto (aviso) |
| Cursor | `beforeShellExecution` | `agent_policies_before_shell.sh` |
| Cursor | `hooks.json` | `budget_gate_session_start.sh`, `budget_gate_session_end.sh`, `budget_gate_before_submit.sh` |
| Cursor | `preToolUse` | `context_tools_pretooluse.py` — nega a execução com fase ativa; a tool continua no catálogo |
| Cursor | `stop` | `memory_gate_stop.py` — pede o extract uma vez e não chama a CLI |
| Cursor | `sessionEnd` | `memory_gate_session_end.py` — auditoria sem lição se faltar carimbo |
| Claude | `PreToolUse` sem matcher | `context_tools_pretooluse.sh` — o mesmo gate de tools |
| Git | `.githooks/pre-commit` | heurística de segredos |
| Git | `commit-msg`, `pre-push` | convenção |

Não há hook de eval-gate, tool-registry nem reliability-gate. O memory-gate no Cursor pede o extract e não chama a CLI. O context-builder nega a execução só com fase ativa. O budget-gate falha aberto se o engine falhar.

### 3.11 MCP

`.mcp.json` nasce vazio. As definições de context7 e postgres ficam no catálogo e só entram no arquivo quando a fase pede. O placeholder `[POSTGRES_CONNECTION_STRING]` não vai para a saída da CLI.

### 3.12 Install / foundation

`stack_map.json` propaga foundation always-on, inclusive os contratos dos loops 1–7. Seed `KEEP` onde o kernel declara `seed: true` (memory entre eles). Eval, budget, tool-registry e reliability copiam o YAML sem seed de estado.

### 3.13 ADRs

| ADR | Decisão | Data |
|-----|---------|------|
| 001 | Sync de contexto no fechamento | 2026-08-05 |
| 002 | Pacote E keyvault dual | 2026-08-12 |
| 003 | Kernel agent-policies dual-runtime | 2026-08-13 |
| 004 | Kernel evidence-gate | 2026-08-13 |
| 005 | Kernel fluxo-events | 2026-08-13 |
| 006 | Kernel memory-gate | 2026-10-11 |
| 007 | Kernel context-builder | 2026-10-11 |
| 008 | Kernel eval-gate | 2026-10-11 |
| 009 | Kernel budget-gate | 2026-10-11 |
| 010 | Governance reforçada (severidade `pr`) | 2026-10-12 |
| 011 | Kernel tool-registry | 2026-10-13 |
| 012 | Kernel reliability-gate (Dev Loop) | 2026-10-14 |

Não existe ADR 013. Índice: `docs/adr/README.md`.

### 3.14 Métricas

`metrics/entregas.jsonl` aceita, quando o close grava, `eval.matched` / `eval.total` e `custo_estimado.{turns,minutes}`. O `/scorecard` (`.claude/commands/scorecard.md`) mostra a fração e o par, ou declara sem dado. O `check` do evidence-gate segue verde sem esses campos.

### 3.15 Cheatsheets dos loops 1–7

`docs/memory-gate-cheatsheet.md`, `docs/context-builder-cheatsheet.md`, `docs/eval-gate-cheatsheet.md`, `docs/budget-gate-cheatsheet.md`, `docs/agent-policies-cheatsheet.md`, `docs/tool-registry-cheatsheet.md`, `docs/reliability-gate-cheatsheet.md`. Spec do contexto: `docs/context-builder.md`. Playbook: `docs/governance-playbook.md`.

---

## 4. Diagnóstico dos 8 anéis (revalidado em 2026-10-14)

| | Anel | Status | Diagnóstico |
|---|------|--------|-------------|
| 1 | **Orchestration** | **FORTE** | Fluxo, Dev Loop e painel ao vivo funcionam. Falta impedir etapa pulada e revisar o fechamento em paralelo. |
| 2 | **Context** | **FORTE** | Sessões separadas, handoff da fase anterior obrigatório, ferramentas da tarefa só estreitam a fase. |
| 3 | **Memory** | **FORTE** | Aprovação humana, run-id sem duplicar, dado pessoal conhecido bloqueado. |
| 4 | **Tools** | **FORTE** | Confere o pedido e não executa a ferramenta. context7 e postgres só ligam quando a fase pede aquela. |
| 5 | **Reliability** | **FORTE** | Anota o passo arriscado do Dev Loop, do pipeline e do fluxo. Se ficou no meio, a volta pergunta. |
| 6 | **Evaluation** | **FORTE** | O fechamento roda a prova. Prova antiga ou vermelha para, salvo waiver completo. A opinião do segundo leitor não impede o fechamento. |
| 7 | **Cost** | **AUSENTE** | Fora desta classificação, como no quadro anterior. |
| 8 | **Governance** | **PARCIAL** | Freio na sessão e manual do portal existem. A proteção do remoto não foi confirmada. |

Golden conferido por diretório de `case.yaml`: DE `pass-clean`, `fail-live-sdk`, `fail-secret`; infra `pass-mirror`, `fail-rule-extension`, `fail-seed-without-from`; refactor `pass-surface`, `fail-extra-verb`, `fail-nodeid`.

Cobertura percentual subjetiva de agosto (Memory ~20%, Cost ~5%) não descreve mais o repositório. O que falta para “perto de 100%” na definição da §11 é sobretudo autoridade de task (Converge/Task-Spec), remote confirmado e o Loop 8 — não a ausência dos kernels 1–7.

---

## 5. Referência externa — divisão de autoridade (Converge · Seamwise · Task-Spec)

Esta seção permanece referência de desenho. Os loops 1–7 não instalam esses binários e não criam HMAC, TaskPlan nem settlement.

Pin citado em agosto de 2026: **Converge 0.2.0**, **Seamwise 0.2.0**, **Task-Spec 3.8.0**.

### 5.1 Invariante

> **Seamwise decompõe. Task-Spec contrata. Converge coordena.**

| Sistema | É dono de | Não é dono de |
|---------|-----------|----------------|
| **Seamwise** | Seams, swimlanes, `TaskPlan/v1` | Materializar tasks, dispatch, eval, aceite |
| **Task-Spec** | HMAC/TIER=1, handoff, `taskspec accept` | Descobrir iniciativa, loop de sessão, merge |
| **Converge** | Sequência entre engines, settlement | Autoridade interna de cada engine |
| **Humano** | Aceite de topologia; risco explícito | — |
| **Executor** | Mudança de código dentro do contrato | Auto-aceite |

O `eval-judge` do canônico é o análogo local e fail-soft do “aceite independente”. Não é `taskspec accept`.

### 5.2 Mapa Pass Converge → canônico em 2026-10-14

| Pass | Converge | Canônico | Lacuna que permanece |
|------|----------|----------|----------------------|
| 0 | `idea-to-brd` | `harness-brainstorm` + skill `to-brd` | Sem `CHECK_BRD` mecânico |
| 1 | tech-spec verificável | `harness-define` + context-builder fase 1 | Requisitos nem sempre falsificáveis |
| 2 | ADRs de grounding | `/new-adr`; ADRs 001–012 aceitas | Sem pass sistemático contra o repo |
| 3 | swimlanes / seams | `/to-tasks` | Sem TaskPlan, sem lineage |
| 4 | barreira adversarial | `adversarial-judge` opcional; `eval-judge` fail-soft | Nenhum dos dois bloqueia o build |
| 5 | Task-Spec TIER=1 | `tasks/{slug}/NN-*.md` | Sem HMAC, sem `signed_off` |
| 6 | issues | `/to-issues` opt-in | Sem `blocked-by` mecânico |
| 7 | runtime contract | `harness-build.md` + tool-registry | Dispatcher não executa; sem `cvg bind` |
| 8 | loop até eval GREEN + PR | `harness-build` / `/dev` + reliability-gate | `run` sai 1 no golden do canônico; o veredito do judge não é o merge |
| util | `cvg next` | `STATUS.md` + fluxo-events | Sequenciador não deriva o próximo pass |
| settle | `cvg verify` | evidence-gate + scorecard | Local e forjável (§1.3) |

### 5.3 O que não copiar

- Vendorar Seamwise/Task-Spec dentro de `config/`
- Fazer o agent aceitar a própria entrega
- Tratar narrativa de modelo como evidência de settlement
- Criar um `cvg` paralelo em Python

### 5.4 O que o canônico já adota

1. CLI com exit code estável por kernel.
2. Ortogonalidade: policies ≠ evidence ≠ fluxo ≠ eval ≠ budget ≠ memory ≠ reliability.
3. Fail closed no `deny` de agent-policies e no teto/I/O do reliability-gate.
4. Aceite de comportamento do harness separado da geração, no golden e no judge — o judge não bloqueia.
5. Dual-runtime `.claude/` e `.cursor/`.

---

## 6. O que ainda falta, por anel

### 6.1 Orchestration

State machine nomeada, condutor tipo `evidence-to-next-pass`, review paralelo no close. O wiring de `task_enter` / `task_exit` continua dependente do agent seguir `harness-build.md`.

### 6.2 Context

O kernel existe. O gap que resta é mecânico: a lista de tools não esconde tool no IDE. Ontologia de negócio é o Loop 8, não um retrabalho do context-builder.

### 6.3 Memory

O kernel existe e o status é shipado frente à ADR 006. O hook de IDE está em WON'T. Prefetch e extract seguem por instrução fail-soft. Procedural (virar skill/KB) continua revisão humana. Segundo extract duplica de propósito.

### 6.4 Tools

O registry valida. `.mcp.json` nasce sem context7 e postgres. A fase grava só a integração pedida. O fim da fase desliga as duas. O dispatcher não executa Read, Write, Edit, Bash, Task ou TodoWrite.

### 6.5 Reliability

Checkpoint de side effect no Dev Loop, para comandos que o executor submete ao `check`. Ausência de progresso continua no `circuit_breaker` do executor, ortogonal ao breaker de três `/validar`.

### 6.6 Evaluation

Golden e `run` provam regressão do motor no pytest. O close grava a fração. O ship bloqueia prova ausente, antiga ou vermelha, salvo waiver completo. Exit 1 do `run` bloqueia. O veredito do judge não trava o ship. `collect` não roda o eval. Não há alvo `make test`.

### 6.7 Governance

Matriz local `deny` / `pr` / `ask` está no matcher. O passo server-side é o playbook, executado por humano, fora deste agente. Sem confirmação, o estado correto é: freio local + playbook, remote não aplicado.

### 6.8 Cost

Contador local shipado. Sem model routing e sem campo de moeda. Números operacionais: `budget-gate.yaml`.

---

## 7. Loops SDD — ordem e estado

```text
0 IDEIA (ADR) → 1 REQUISITOS (YAML) → 2 DESIGN (config/) → 3 IMPLEMENTAR (CLI+tests) → 4 ENCERRAR (cheatsheet + install)
```

| Loop | Anel | Prioridade | Estado |
|------|------|------------|--------|
| 1 `memory-gate` | Memory | P0 | shipado |
| 2 Context Builder + handoff | Context | P0 | shipado com ressalva |
| 3 `eval-gate` | Evaluation | P0 | forte |
| 4 `budget-gate` | Cost | P1 | shipado com ressalva |
| 5 Governance reforçada | Governance | P1 | shipado com ressalva |
| 6 Tool Registry | Tools | P1 | forte |
| 7 Reliability dev-session | Reliability | P1 | forte |
| 8 Ontologia de negócio | Context+Memory | P2 | não iniciado |

Dependências que ainda importam: o Loop 8 usa o context-builder já shipado. Não depende de reimplementar memory.

| Kernel | Extensão | Estado |
|--------|----------|--------|
| `agent-policies` | Loop 5 | feito, remote não confirmado |
| `evidence-gate` | campos de eval opcionais no close | feito, check não exige |
| `fluxo-events` | eventos de budget | feito |
| `canonical_data_check` | Loop 8 | ainda não |
| `/install-harness` | foundation dos YAML 1–7 | feito para 1–7 |

---

## 8. Como ficar melhor sem virar um Converge interno

| Princípio | Aplicação já usada nos loops 1–7 |
|-----------|-----------------------------------|
| **S** | Um kernel, um YAML, uma CLI |
| **O** | Adapters futuros podem chamar `seamwise` / `taskspec` / `cvg` sem fork |
| **L** | O mesmo contrato vale para Claude e Cursor |
| **I** | Verbos pequenos: `prefetch`, `render`, `run`, `check`, `dispatch` |
| **D** | Agents chamam CLI; não importam o miolo uns dos outros (context-builder não importa memory-gate) |

Três opções de integração com Converge continuam decisão futura, separadas do Loop 8:

1. Composição externa (preferível): binários no PATH; o canônico segue dono de DE, install, fluxo, policies e KBs PT-BR.
2. `/to-tasks` emitir ou validar `TaskPlan/v1` sem materializar.
3. Reimplementar os engines — evitar.

---

## 9. Benefício por fase SDD (loops 1–7 no código)

| Fase | Agentes | O que a fase já ganha |
|------|---------|------------------------|
| 0 IDEIA | `harness-brainstorm` | Handoff da fase 0 |
| 1 REQUISITOS | `grill-me`, `harness-define` | Render e write da fase 1. Ontologia ainda não |
| 2 DESIGN | `harness-design` | Handoff da fase 2. Registry valida tool; não monta MCP |
| 3 BUILD | `harness-build`, `revisor-codigo` | Prefetch, eval `run`, ponteiro de budget, policies |
| 4 SHIP | `harness-ship`, `/scorecard` | Extract, fração de eval, `custo_estimado` |

O Dev Loop ganha o reliability-gate no executor, não no fluxo SDD.

---

## 10. Passo a passo de uso

O que fazer com os kernels shipados está em [passo-a-passo.md](passo-a-passo.md). Resumo:

| Anel | Comando de hoje |
|------|-----------------|
| Memory | `python -m config.memory_gate prefetch\|extract` |
| Context | `python -m config.context_builder render\|write` |
| Evaluation | `python -m config.eval_gate run` |
| Cost | `python -m config.budget_gate check\|status` |
| Governance | `python -m config.agent_policies check` e `python -m config.agent_policies.pii_scan` |
| Tools | `python -m config.tool_registry dispatch` |
| Reliability | `python -m config.reliability_gate check` no Dev Loop |

---

## 11. Critério de “muito próximo de 100%”

Um harness está perto de 100% neste contexto quando:

1. Toda unidade de trabalho tem contrato selado antes de executar. **Ainda markdown de task, sem HMAC.**
2. Existe barreira humana entre decomposição e dispatch. **GIT_PREFLIGHT e `pr` locais; barreira de portal não confirmada.**
3. Aceite é processo separado da geração. **Golden + judge existem; o judge não bloqueia merge.**
4. Contexto da sessão é montado. **Manifesto por fase existe; tools do IDE continuam disponíveis.**
5. Memória de erros sobrevive à sessão. **Store versionado existe.**
6. Tools têm contrato e falham de forma classificável. **Dispatcher local existe; context7 e postgres nascem desligados.**
7. Recovery não reexecuta side-effect. **Ledger do Dev Loop, no recorte `deny`/`pr`/`ask`.**
8. Gates locais são honestos e há controle server-side documentado. **Playbook sim; remote aplicado não.**
9. Telemetria explica o fluxo e não substitui DoD. **Continua verdade.**
10. DE permanece first-class. **Continua verdade. Ontologia DE é Loop 8.**

---

## 12. Cost — kernel shipado

O anel deixou de ser backlog. Práticas que continuam válidas junto do kernel:

- No teto o hook pergunta. Parar recusa o prompt seguinte. Falha do engine é fail open.
- `custo_estimado` não tem moeda. Planilha de assinatura, se alguém quiser, fica fora do harness.
- Sem model routing.

Tetos a usar: `budget-gate.yaml` (sessão 320/480, slug 560/960, `soft_ratio` 0.8). A ADR 009, decisão 2, descreve esses tetos e aponta o estouro para a ADR 015. O `CLAUDE.md` ainda escreve 120/480 e 160/960. Recusar na opção parar não impede merge.

---

## 13. Ontologia de negócio — não iniciada

**Problema:** semântica de negócio não é first-class. Vizinhos que já existem e não substituem o loop: KB `data-quality` (ODCS), command `/data-contract`, padrão `silver-checklist-odcs`, gate DE.

**Loop 8, quando houver SDD:** ADR 013; KB `ontologia-negocio`; skill `business-context`; gate em `harness-define` antes de `harness-design`; grafo em markdown/mermaid no PRD; `/validar` falha sem contrato quando marker DE. Sem grafo runtime e sem embeddings.

Esta auditoria não cria esses artefatos.

---

## 14. Padrão de kernel (já repetido nos loops 1–7)

```text
<nome>.yaml                 # contrato versionado
config/<nome>/              # load, cli, sem agent officer
tests/<nome>/               # pytest hermético
docs/<nome>-cheatsheet.md   # 1 página + §1.3
install stack_map           # foundation
espelho .cursor/            # mesma sessão em que .claude/ muda
```

Memory é o que semeia `.harness/memory/` com `KEEP`. Context, eval, budget, tool-registry e reliability não semeiam store.

Evitar agent “officer” por kernel. Evitar fundir YAML de memória com eval, budget ou evidence.

---

## 15. Próximo passo recomendado

1. Planejar o **Loop 8** (ontologia) num SDD próprio. ADR 013 ainda não existe.  
2. Não reimplementar os loops 1–7 a partir deste sketch.  
3. Se a prosa da ADR 009 incomodar na operação, tratar os tetos do `budget-gate.yaml` como contrato carregado pelo engine.  
4. Remote de governance: humano no portal, depois confirmação. Até lá, o estado é freio local + playbook.  
5. Decomposição estilo Seamwise/Task-Spec continua decisão de autoridade, separada do Loop 8.

---

## 16. Fontes e evidência desta auditoria

| Fonte | Uso |
|-------|-----|
| `plan.md` e `passo-a-passo.md` deste sketch | Critérios originais, agora anotados com status |
| ADRs `docs/adr/006`–`012` e `docs/adr/README.md` | Decisão aceita e WON'T |
| YAML na raiz + `config/{memory_gate,context_builder,eval_gate,budget_gate,tool_registry,reliability_gate}/` | Contrato e CLI |
| `tests/memory_gate/`, `tests/context_builder/`, `tests/eval_gate/`, `tests/eval_golden/`, `tests/budget_gate/`, `tests/tool_registry/`, `tests/reliability_gate/` | Prova de pacote |
| Agents `harness-build`, `harness-ship`, `harness-define`, `dev-loop-executor` | Wiring por instrução |
| `.mcp.json`, `.claude/hooks/budget_gate_*.sh`, `.cursor/hooks.json`, `agent-policies.yaml` | extras sob demanda, hook de budget, severidade `pr` |
| Glob de `.claude/{agents,skills,commands,rules,kb}` | Contagens da §3 |
| Converge / Seamwise / Task-Spec | Referência citada em 2026-08-27; não reexecutada aqui |

**Limitação:** esta auditoria não rodou pytest nem `make test`. A presença dos testes e o texto das ADRs sustentam o status. Exit code dos CLIs não foi medido nesta sessão.

---

## 17. Índice rápido de paths

```text
CLAUDE.md AGENTS.md DEV-LOOP.md
docs/adr/006-kernel-memory-gate.md … 012-kernel-reliability-dev-session.md
docs/governance-playbook.md docs/context-builder.md docs/*-cheatsheet.md
memory-gate.yaml context-builder.yaml eval-gate.yaml budget-gate.yaml
tool-registry.yaml reliability-gate.yaml agent-policies.yaml
config/{memory_gate,context_builder,eval_gate,budget_gate,tool_registry,reliability_gate}/
.claude/agents/workflow/eval-judge.md
.claude/skills/{context-handoff,pii-scan}/
.claude/hooks/budget_gate_user_prompt.sh
.mcp.json
tests/eval_golden/{de,infra,refactor}/
```

---

*Auditoria documental de 2026-10-14. Não é spec do Loop 8 e não substitui as ADRs 006–012.*
