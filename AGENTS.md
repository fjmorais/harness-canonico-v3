# Agent Harness Canônico — guia do agente

<!-- Derivado de CLAUDE.md por .claude/skills/sync-context/scripts/sync_agents_from_claude.py — edite o CLAUDE.md, ou use blocos agents-only. -->

> Este repositório é o **framework** do Agent Harness Method.
> Não é um produto — é a fonte de verdade de agents, skills, KBs e rules
> que são propagados via `/install-harness` para projetos alvo.
>
> O template de `CLAUDE.md` para projetos-filhos está em:
> `.cursor/skills/harness-architect/references/claude-dir-templates.md`

## O que é este repositório

- **Fonte canônica:** este repositório (raiz do workspace atual). O path absoluto muda por
  máquina/clone — **não** há “canônico fixo” em disco. Para `/install-harness` em outro
  projeto, use a raiz deste clone, `--canonical <path>` ou `HARNESS_CANONICAL` (o launcher
  `./install-harness` e o script Python defaultam para a raiz do próprio clone).
- **Dois modos de uso:**
  1. Clonar como template de novo projeto → rodar `/harness-architect` no projeto clonado
  2. Apontar como fonte no `/install-harness` de outro projeto existente

## Harness Canônico V3

Use `docs/harness-v3.md` e `python3 -m config.factory` para coordenar intenções. Pergunte pelo ambiente, destino, efeito, SI, risco, escopo e autonomia. Mostre a recomendação e deixe a pessoa escolher a rota. Nunca simule uma confirmação humana. Não despache escrita ou exclusão em produção. Exija autorização humana específica no sistema de destino.

## Comandos

```bash
# Instalar/atualizar harness em projeto alvo:
/install-harness    # informa path de destino no primeiro passo

# Evoluir o canônico:
agent-creator       # criar novo agente
/write-a-skill      # criar nova skill
/find-skills        # descobrir skill no catálogo aberto (skills.sh)
kb-architect        # criar ou atualizar KB de domínio
revisor-codigo      # revisar diff antes de "commitar" evolução

# Git hygiene (Camada Convenção — Fase 1):
/nova-branch        # fetch → sync --ff-only → acordo → cria tipo/escopo
/git-ajuda          # cheatsheet + contrato (config/contracts/git-hygiene.yaml)

# Engenharia de dados (Loops 1–3 + Key Vault):
python -m config.canonical_data_check validate <path>   # A+B ou A+D conforme perfil; C Airflow opcional; E se vault
python -m config.canonical_data_check baseline|compare|report|explain  # baseline cloud grava profiles[]
/validar            # ruff+mypy+pytest; data-check se marker DE **ou** auto-detect SDP/DLT **ou** vault (DAB isolado sem vault não)
# Skills: de-conformidade (findings) · cloud-secrets (wiring OCI/Azure)

# Agent-policies (freio anti-destrutivo dual-runtime):
python -m config.agent_policies check|generate

# Evidence-gate (prova mecânica de aceite por task):
python -m config.evidence_gate collect|check

# fluxo-events (telemetria live SDD — fail-soft):
python -m config.fluxo_events check|emit|render|truncate
/fluxo-live           # abrir/servir live.html do slug

# Memory-gate (memória episódica e semântica — fail-soft, sem LLM):
python -m config.memory_gate prefetch|append|extract

# Context-builder (contexto por fase SDD — sem LLM):
python -m config.context_builder render|write

# Eval-gate (eval offline — sem LLM e sem rede):
python -m config.eval_gate run|report
python -m config.eval_gate ship-gate

# Budget-gate (contador local — só leitura):
python -m config.budget_gate check|status

# Tool-registry (dispatcher local — sem rede):
python -m config.tool_registry dispatch --tool --args JSON --manifest [--escalated]

# Reliability-gate (side effect do Dev Loop — sem rede e sem shell):
python -m config.reliability_gate check|record|status|skip|rerun|reset
```

## Invariantes (nunca quebrar ao evoluir o canônico)

- **Nenhum código de produto aqui** — só artefatos de framework (agents, skills, KBs, rules)
- **Agents e skills devem ser genéricos** — reutilizáveis em qualquer projeto, sem acoplamento
- **`/install-harness` é o único mecanismo de propagação** — nunca copiar manualmente para projetos
- **Ao renomear pasta:** atualizar `install-harness/SKILL.md` + guias HTML relevantes em `docs/guia/`
- **Ao evoluir um KB:** verificar se o KB está referenciado na tabela stack-layer de `install-harness/SKILL.md`
- **Agents e skills devem ter `description:` claro** — é o único texto que o agente vê para decidir quando usar
- **Toda edição em `.claude/{agents,skills,rules,kb,commands,guias}` deve ser espelhada em `.cursor/`**
  na mesma sessão (mesma estrutura; `rules/*.md` vira `rules/*.mdc`) — nunca deixar os dois divergirem
- **Git hygiene:** fonte de regex em `config/contracts/git-hygiene.yaml`; rule agnóstica de SCM; adapter em
  `config/git_hygiene/scm.py`; tag `prod-*` fora do MVP (Fase 2); §1.3 — sem Edit policies nenhum
  gate impede de fato
- **Kernel DE (Loop 1):** norma em `config/contracts/data-engineering.yaml`; enforcement via
  `config/canonical_data_check`; seed `.harness/data-check` com `seed: true` (re-install = KEEP);
  sql-capacity neste ship = somente leitura
- **Kernel DE (Loop 2):** perfis `databricks-sdp-medallion` / `databricks-dlt-legacy` /
  `databricks-multi` + pacote **D** `databricks-cloud` (checks FS, sem API live); auto-detect
  DAB/SDP/DLT com override via marker; `/validar` dispara data-check em marker **ou**
  SDP/DLT **ou** vault (`secret_store` / auto-detect; pacote E — ver invariante Key Vault);
  baseline persiste `profiles[]` em cloud/multi; examples `databricks-sdp-min` e
  `databricks-dlt-min` fora do install
- **Catálogo DE (Loop 3):** 10 agents + 7 commands amarrados a `DE-*` / `/validar`; skill
  `de-conformidade`; KB `databricks` (DE-D001–005); install `pipeline_dados` propaga agents,
  commands, skill e KBs DE (seed data-check permanece KEEP)
- **Key Vault (pacote E):** `keyvault-cloud` (`DE-E001`–`E003`) ortogonal ao perfil; marker
  `secret_store: oci|azure|multi` **ou** auto-detect; skill `cloud-secrets` + KBs
  `oci-vault` / `azure-keyvault`; install categoria `cloud_secrets` (não always / não
  acoplada a `pipeline_dados`); examples `keyvault-*-min` + scaffold
  `config/templates/cloud-secrets/` fora do `stack_map`; sem agent vault; sem live API
- **Agent-policies (runtime anti-destrutivo):** `config/contracts/agent-policies.yaml` + `config/agent_policies/`
  (load/match/generate/guard); severidades `deny` / `pr` / `ask` (precedência deny, depois
  `pr`, depois `ask`); famílias de núcleo `airflow` e `databricks-uc` só disparam com a marca
  do perfil; `pr` bloqueia na sessão, pede pull request e ignora `HARNESS_ALLOW_DESTRUCTIVE`;
  o bypass continua no `deny` antigo, com auditoria no stderr; fail closed deny / fail open
  ask; Claude PreToolUse + Cursor `beforeShellExecution`; install foundation always-on
  (deny ≠ `[]`) + seed `.harness/policies` KEEP; skill `pii-scan` no diff preparado para
  commit (não é git hook); playbook `docs/governance-playbook.md` para o humano ligar o
  portal, sem API; `DE-A002` ortogonal; §1.3 três estados (freio local, playbook, remote
  aplicado). Remote aplicado só depois de confirmação humana. Este texto não afirma que o
  remote deste repositório está protegido. Sem agent policy officer
- **Evidence-gate (prova de aceite por task):** `config/contracts/evidence-gate.yaml` + `config/evidence_gate/`
  (`collect|check`); manifesto/`logs`/`audit.jsonl`; cap 2 MiB fail; LWW + audit append-only;
  `evidencias_ref` em entregas; install foundation + seed `.harness/evidence-gate/` KEEP;
  ortogonal a `/validar` e a `agent-policies` (Bash deny ≠ aceite); revisor soft ≠ gate hard;
  §1.3 honesty (manifesto forjável); sem Stop dual; sem agent “evidence officer”
- **fluxo-events (telemetria live SDD + Dev Loop):** `config/contracts/fluxo-events.yaml` +
  `config/fluxo_events/` (`emit|render|truncate` + `slug_from_prompt_path` + `stack`);
  `sdd_map` 0–4 e `dev_loop_map` 0–6; render bifarca por prefixo `dev-loop-*`; campos
  aditivos `event_id` / `run_id` / `parent_event_id` (UUID v4; opcionais no load legado);
  `live.html` layout **Opção C** (`build_html` em `render.py`): mapa previsto esmaecido
  (`build_flow_svg`) + trilha de execução real (`build_execution_trail_svg` — agentes,
  tasks `task_enter`/`task_exit` com `task_id`, subagentes via `parent_event_id`) + resumo
  + timeline humana; `build_causal_svg` permanece no engine (testes), **fora** do painel
  principal; wiring emit por task/delegação em `harness-build.md`; stack local
  `projetos/{slug}/fluxo/stack.json` (gitignore, fail-soft, sem mutex); paths
  `projetos/{slug}/fluxo/` (slug SDD ou `dev-loop-{nome}`); cap 2 MiB rotate keep-tail
  (warning soft); ship/EXIT_COMPLETE truncate N=100 + re-render; fail-soft (nunca bloqueia
  SDD/`/dev`); dry-run Dev **sem** emit; install foundation + seed `.harness/fluxo-events/`
  KEEP; command `/fluxo-live`; ortogonal a `/validar`, evidence-gate e agent-policies;
  §1.3 honesty (telemetria local/forjável); sem agent “fluxo officer”; orthografia PT-BR
  **fluxo** (com **x**); aviso UX 1× no enter: SDD (`harness-brainstorm` / `harness-build`)
  e Dev Loop (`prompt-crafter` / `dev-loop-executor` / `/dev`) — path `live.html` /
  `/fluxo-live`; guardrail pytest naming no pacote (`tests/fluxo_events/test_naming_ptbr.py`)
- **Memory-gate (memória episódica e semântica):** `config/contracts/memory-gate.yaml` +
  `config/memory_gate/` (`load`, `append`, `prefetch`, `extract`; CLI
  `prefetch|append|extract`, sem LLM); store versionado `.harness/memory/sessions.jsonl`
  e `.harness/memory/MEMORY.md`; `append` é a única escrita do JSONL; `extract` chama
  `append` e acrescenta o bloco; segundo extract duplica; `prefetch --slug` devolve
  blocos daquele slug e no máximo 20 linhas JSONL; store ausente sai 0 com corpo vazio;
  JSONL teto 2 MiB rotate keep-tail (aviso, exit 0); `MEMORY.md` não rotaciona;
  wiring por instrução fail-soft (`harness-build` prefetch no enter, `harness-ship`
  extract no fechamento); hook Cursor `stop` pede o extract uma vez e `sessionEnd`
  só audita se faltar carimbo, sem chamar extract; sem Dev Loop; sem agent “memory officer”;
  install foundation + seed `.harness/memory/` KEEP; ortogonal a evidence-gate,
  fluxo-events, agent-policies e `metrics/entregas.jsonl`; §1.3 honesty (exit 0 não
  prova ausência de PII; sem scanner); skill ou KB só por promoção humana
- **Context-builder (contexto por fase SDD):** `config/contracts/context-builder.yaml` +
  `config/context_builder/` (`load`, `render`, `write`; CLI `render|write`, sem LLM);
  manifesto `context-manifest.yaml` e handoff `HANDOFF.md` em `projetos/{slug}/`
  do runtime Claude; se a pasta de projetos do runtime Cursor existir, a mesma
  chamada grava a cópia; `## Context` substitui só a chave presente;
  path ausente ou fase desconhecida sai 1 e não grava; segundo write substitui; skill
  `context-handoff` só roteia o write; a skill `handoff` antiga permanece;
  wiring por instrução sem `|| true` (define enter `render --phase 1`, build enter
  `render --phase 3 --task`, exit de brainstorm, define, design, build e ship chama
  `write`); prefetch do memory-gate continua texto no manifesto da fase 3 e
  fail-soft separado no build; a lista orienta e, com fase ativa, o hook preToolUse
  nega a execução; a tool continua no catálogo; sem fase ativa a chamada é permitida;
  sem Dev Loop; sem agent “context officer”; install foundation sem seed em
  `.harness/`; ortogonal a memory-gate, evidence-gate, fluxo-events, agent-policies
  e `metrics/entregas.jsonl`; §1.3 honesty (exit 0 do write não prova ausência de
  PII; sem scanner)
- **Eval-gate (eval offline):** `config/contracts/eval-gate.yaml` + `config/eval_gate/` (CLI
  `run|report`, sem LLM e sem rede); o `expect` é o único pino; `run` sai 1 na
  divergência ou com suíte vazia; `report` imprime `matched` e `total` e sai 0;
  três rubricas (DE, infra, refactor) com casos em `tests/eval_golden/` só no
  canônico; agent `eval-judge` em sessão limpa, call site fail-soft no
  `harness-build` depois do `run`, veredito fora do pytest e do ship; o
  fechamento roda a prova e bloqueia resultado ausente, antigo, vazio ou
  divergente, salvo waiver com motivo, responsável e referência (ADR 018);
  mudar o `expect` exige `tests/eval_golden/expect-approvals.json`; close
  grava `eval.matched` e `eval.total`; `evidence-gate check` não exige o campo;
  `collect` não executa o eval; install foundation sem seed e sem
  `.harness/eval-gate`; ortogonal a evidence-gate, `/validar`, `revisor-codigo`
  e `adversarial-judge`; §1.3 honesty (`judge.md` e a linha de entregas são
  locais; o veredito não impede merge)
- **Budget-gate (contador local):** `config/contracts/budget-gate.yaml` + `config/budget_gate/` (CLI
  `check|status`, só leitura, sem rede); sessão 120/480 e slug 160/960, soft 0.8;
  estado gitignored em `.harness/budget/`; o hook soma e falha aberto; eventos
  `budget_warning` e `budget_exhausted` uma vez por ledger e por métrica;
  `custo_estimado` é delta `{turns, minutes}` sem moeda; o `/scorecard` mostra
  o par ou declara sem dado; `evidence-gate check` não exige o campo; `collect`
  não executa o budget; install foundation copia o YAML e os hooks, sem seed
  do estado; ortogonal a `/validar`, evidence-gate, eval-gate e agent-policies;
  §1.3 honesty (ledger local forjável; recusar o prompt não impede merge);
  sem agent “budget officer”
- **Tool-registry (dispatcher local):** `config/contracts/tool-registry.yaml` + `config/tool_registry/`
  (CLI `dispatch`, sem rede); catálogo v1 com effect read|write; valida nome, mount,
  schema, teto de 2097152 bytes e flag `--escalated`; stdout `{"ok": true}` ou um
  único error shape (`retryable` exit 1, `permission` e `schema_violation` exit 2);
  não invoca tool e não sobe processo; `.mcp.json` nasce sem `context7` e
  `postgres` (ADR 020); `extras-apply` liga só a integração pedida e
  `clear-phase` desliga; sem seed e
  sem `.harness/tool-registry/`; install foundation copia o YAML; ortogonal ao
  Context Builder, evidence-gate e agent-policies; a lista de tools do ADR 007
  não bloqueia o IDE; sem agent “tool officer”
- **Reliability-gate (side effect do Dev Loop):** `config/contracts/reliability-gate.yaml` +
  `config/reliability_gate/` (CLI `python -m config.reliability_gate`
  `check|record|status|skip|rerun|reset`, sem rede e sem shell); ledger append-only
  `LEDGER_{NOME}.jsonl` com hashes, `pattern_id`, status e timestamps; `pending` antes
  do shell, `committed` no exit 0, `cleared` no `rerun`; breaker de 3 falhas de
  `/validar` ortogonal ao `circuit_breaker` de ausência de progresso; lock só no
  `check` + gravação de `pending`; fail closed em teto e I/O, sem rotação; não chama
  agent-policies; sem hook; sem seed; sem `.harness/reliability-gate/`; install
  foundation copia o YAML; sem agent “reliability officer”; pipeline e fluxo
  têm cadernos `LEDGER_PIPELINE_` e `LEDGER_FLUXO_`, perguntam se o passo
  ficou no meio e não guardam o comando (ADR 019); a trava de três `/validar`
  continua só no Dev Loop
- **Tasks por slug:** issues locais em `tasks/{slug}/NN-*.md` (mesmo `{slug}` de
  `.cursor/projetos/{slug}/`) — **não** flat na raiz de `tasks/`; numeração global `NN`

## Onde fica o quê

| O que | Onde | Qtd |
|---|---|---|
| Agents | `.cursor/agents/` | 34 (4 categorias: `workflow/`, `architect/`, `dev/`, `data-engineering/`) |
| Skills | `.cursor/skills/` | 29 |
| Rules | `.cursor/rules/` | 12 |
| KBs | `.cursor/kb/` | 21 domínios |
| Commands | `.cursor/commands/` | 24 (10 na raiz + `data-engineering/` + `visual-explainer/` + `/evidencias` + `/fluxo-live`) |
| Tasks (to-tasks) | `tasks/{slug}/NN-*.md` | alinhado a `.cursor/projetos/{slug}/` — não flat na raiz |
| Dev Loop | `.cursor/dev/` | progress/logs/templates (conceitual `docs/get-started/DEV-LOOP.md`) — **≠** `tasks/{slug}/` do SDD |
| Design docs | `.cursor/design/` | features/, archive/, reports/ |
| Projetos do harness | `.cursor/projetos/` | histórico de evoluções |
| Guias passo-a-passo | `.cursor/guias/` | tutoriais didáticos via `/novo-guia` — ver `docs/get-started/GUIA-PASSO-A-PASSO.md` |
| Guias HTML | `docs/guia/` | 16 slides (01–16) |
| Contrato Git hygiene | `config/contracts/git-hygiene.yaml` | fonte única de regex (branch + título PR) |
| Rule Git hygiene | `.cursor/rules/git-hygiene.mdc` | invariantes SCM-agnósticos (espelho `.mdc`) |
| Cheatsheet Git | `docs/git-hygiene-cheatsheet.md` | 1 página + declaração §1.3 |
| Adapter SCM / PR híbrido | `config/git_hygiene/` · `docs/scm-pr-hibrido.md` | azure \| github |
| Githooks locais | `.githooks/` | pre-commit (segredos), commit-msg, pre-push |
| Template PR Azure | `.azuredevops/pull_request_template.md` | checklist versionado |
| Testes Git hygiene | `tests/git_hygiene/` | contrato + fixtures + scm |
| Norma DE (Loops 1–2 + E) | `config/contracts/data-engineering.yaml` | Universal + `spark-yarn-airflow` + perfis `databricks-*` + pacotes D/E |
| Loader DE | `config/data_engineering/` | contrato tipado (padrão `git_hygiene`) |
| CLI DE | `config/canonical_data_check/` | validate / baseline / compare / report / explain (+ RO report); registry A–E |
| Detect / marker DE | `config/canonical_data_check/de_marker.py` | marker + auto-detect SDP/DLT/DAB + vault (`secret_store`); resolve perfil/cofre |
| Checks cloud (D) | `config/canonical_data_check/checks/package_d.py` | DAB, SDP, DLT+quarentena, schema rescue, UC FS |
| Checks vault (E) | `config/canonical_data_check/checks/package_e.py` | facade, map IDs/URIs, consumidores sem SDK |
| Seed data-check | `config/canonical_data_check/templates/data-check/` | → `.harness/data-check/` no filho (`seed: true`); SCHEMA com `profiles[]` + `secret_store` |
| Scaffold cloud-secrets | `config/templates/cloud-secrets/` | facade dual + maps placeholders |
| Examples DE | `examples/spark-yarn-airflow-min/` · `examples/databricks-sdp-min/` · `examples/databricks-dlt-min/` · `examples/keyvault-oci-min/` · `examples/keyvault-azure-min/` | greenfield A+B(+C), A+D e A+B+E; fora do `stack_map` |
| Testes DE | `tests/data_engineering/` | contrato, CLI, baseline `profiles[]`, detect, packages D/E, install vault, `/validar` |
| Contrato agent-policies | `config/contracts/agent-policies.yaml` | famílias / patterns / severity (deny\|pr\|ask); núcleo inclui `airflow` e `databricks-uc` |
| Engine agent-policies | `config/agent_policies/` | load · match · generate · guard · CLI · hooks adapters |
| Seed policies | `config/agent_policies/templates/policies/` | → `.harness/policies/` (`seed: true` KEEP) |
| Cheatsheet policies | `docs/agent-policies-cheatsheet.md` | 1 página + §1.3 (três estados) + cross-link DE-A002 |
| Playbook de portal | `docs/governance-playbook.md` | Azure DevOps e GitHub; três policies; sem API; sem tag `prod-*` |
| Skill `pii-scan` | `.cursor/skills/pii-scan/` | diff preparado; CPF e e-mail mascarados; não é git hook |
| ADR 010 | `docs/adr/010-governance-reforcada.md` | severidade `pr`; WON'T; três estados da §1.3 |
| Hooks dual | `.claude/hooks/` · `.cursor/hooks.json` + `.cursor/hooks/` | PreToolUse + beforeShellExecution |
| Contrato evidence-gate | `config/contracts/evidence-gate.yaml` | schema manifesto · cap 2 MiB · fator 2× · check rules |
| Engine evidence-gate | `config/evidence_gate/` | load · collect · check · close · audit · CLI |
| Seed evidence-gate | `config/evidence_gate/templates/evidencias/` | → `.harness/evidence-gate/` (`seed: true` KEEP) |
| Cheatsheet evidence-gate | `docs/evidence-gate-cheatsheet.md` | 1 página + §1.3 + cross-link policies/`/validar` |
| Testes evidence-gate | `tests/evidence_gate/` | contrato · collect · check · audit · wiring · install |
| Contrato fluxo-events | `config/contracts/fluxo-events.yaml` | schema eventos · cap 2 MiB · rotate keep-tail · `sdd_map` 0–4 · `dev_loop_map` 0–6 · IDs causais aditivos |
| Engine fluxo-events | `config/fluxo_events/` | load · emit · stack · render Opção C + dual-map · slug_from_prompt · rotate · truncate · CLI (`build_causal_svg` testável) |
| Seed fluxo-events | `config/fluxo_events/templates/fluxo/` | → `.harness/fluxo-events/` (`seed: true` KEEP) |
| Cheatsheet fluxo-events | `docs/fluxo-events-cheatsheet.md` | 1 página + Opção C + delegação task/subagente + Dev Loop + naming PT-BR + §1.3 |
| Command `/fluxo-live` | `.cursor/commands/fluxo-live.md` | abrir/servir `live.html` do slug |
| Testes fluxo-events | `tests/fluxo_events/` | contrato · emit · stack · exec trail · delegação · causal SVG · dual-map · Dev Loop · naming · wiring · install · dogfood |
| Contrato memory-gate | `config/contracts/memory-gate.yaml` | teto 2 MiB · prefetch 20 linhas · campos da lição |
| Engine memory-gate | `config/memory_gate/` | load · append · prefetch · extract · CLI sem LLM |
| Seed memory-gate | `config/memory_gate/templates/memory/` | → `.harness/memory/` (`seed: true` KEEP) |
| Cheatsheet memory-gate | `docs/memory-gate-cheatsheet.md` | ortogonalidade + promoção humana a skill/KB |
| Testes memory-gate | `tests/memory_gate/` | contrato · append · extract · prefetch · cap · seed · wiring · docs |
| Contrato context-builder | `config/contracts/context-builder.yaml` | fases 0–4 · kb · skills · tools · sources |
| Engine context-builder | `config/context_builder/` | load · render · write · CLI sem LLM |
| Skill context-handoff | `.cursor/skills/context-handoff/SKILL.md` | só o write; cópia no outro runtime |
| Spec context-builder | `docs/context-builder.md` | write · select · compress · isolate |
| Cheatsheet context-builder | `docs/context-builder-cheatsheet.md` | ortogonalidade + limite da lista de tools |
| ADR context-builder | `docs/adr/007-kernel-context-builder.md` | referencia memory-gate; gate com fase ativa (ADR 013); catálogo permanece |
| Testes context-builder | `tests/context_builder/` | contrato · render · write · espelho · skill · wiring · install · docs |
| Contrato eval-gate | `config/contracts/eval-gate.yaml` | três rubricas · asserções fechadas · `expect` é o pino |
| Engine eval-gate | `config/eval_gate/` | load · run · report · close · CLI sem LLM e sem rede |
| Casos golden | `tests/eval_golden/` | DE · infra · refactor · só no canônico · fora do install |
| Agent eval-judge | `.cursor/agents/workflow/eval-judge.md` | sessão limpa · diff + rubrica · fail-soft · não trava o ship |
| Cheatsheet eval-gate | `docs/eval-gate-cheatsheet.md` | ortogonalidade + pino `expect` + judge fail-soft |
| ADR eval-gate | `docs/adr/008-kernel-eval-gate.md` | um kernel · WON'T · §1.3 |
| Testes eval-gate | `tests/eval_gate/` | contrato · CLI · golden · wiring · close · install · docs |
| Contrato tool-registry | `config/contracts/tool-registry.yaml` | nove entradas · effect read\|write · schema fechado |
| Engine tool-registry | `config/tool_registry/` | load · validate · CLI dispatch · sem rede |
| Cheatsheet tool-registry | `docs/tool-registry-cheatsheet.md` | extras desligadas · entrada não sobe processo |
| ADR tool-registry | `docs/adr/011-kernel-tool-registry.md` | dispatcher local · WON'T · ortogonal |
| Testes tool-registry | `tests/tool_registry/` | contrato · dispatch · install · docs · só no canônico |
| Contrato reliability-gate | `config/contracts/reliability-gate.yaml` | version 1 · cap 2097152 · validar_failures 3 |
| Engine reliability-gate | `config/reliability_gate/` | load · ledger · lock · CLI sem rede e sem shell |
| Cheatsheet reliability-gate | `docs/reliability-gate-cheatsheet.md` | ortogonal ao freio · fail closed · sem hook |
| ADR reliability-gate | `docs/adr/012-kernel-reliability-dev-session.md` | Dev Loop durável · WON'T · §1.3 |
| Testes reliability-gate | `tests/reliability_gate/` | exit · JSON · sem comando cru · só no canônico |
| Template CLAUDE.md | `.cursor/skills/harness-architect/references/claude-dir-templates.md` | — |
| Schema do manifest | `.cursor/skills/install-harness/references/install-manifest-schema.md` | — |
| Guia de uso do harness | `docs/get-started/HARNESS-GUIDE.md` | — |
| Guia de uso da V3 | `docs/harness-v3-guia.md` | instalação · validação · conformidade · modos A–D · clientes (inclui Grok Build e Hermes) |
| Homologação V3 (estado) | `.cursor/projetos/harness-v3-qualification/PENDENCIAS.md` · `05-retro.md` · `qualificacao-2026-12-24.json` | **concluída com bloqueios** em 2026-12-25 · gate `BLOCKED` · produção não autorizada · P1–P5 abertas |
| Serviço medidor V3 | `docs/harness-v3-medidor.md` | contrato de reserva e recibo · requisitos · esqueleto |
| Guia de agentes V3 no Orca | `docs/harness-v3-orca.md` · `scripts/v3-agente` · `scripts/v3-orca.sh` | caso de uso `textkit-01` · coordenador + workers em worktrees · `v3-agente` (registrar, planejar, next, entregar, conferir; sem `source`; recusa operações humanas) entregue pelo install · teste `tests/factory/test_orca_helpers.py` (fluxo, comando e plano dos três guias) |
| Guia de agentes V3 no Grok Build e no Hermes | `docs/harness-v3-grok-build.md` · `docs/harness-v3-hermes.md` | mesmo caso de uso, sem Orca · sessões `grok -w` · perfis do Hermes · Hermes como executor em contêiner (apêndice) |
| Setup de template (clone) | `docs/get-started/COMO-USAR.md` | — |
| Guia da CLI de install (standalone) | `.cursor/skills/install-harness/INSTALL-HARNESS-CLI.md` | — |
| Conceito Dev Loop (execução ágil de tarefa pontual) | `docs/get-started/DEV-LOOP.md` | — |

<!-- agents-only:start -->
## Como usar no Cursor

Todos os artefatos estão espelhados em `.cursor/` para acesso via `@`-mention:

```
@.cursor/agents/workflow/harness-brainstorm.md      → entrevista inicial de projeto
@.cursor/agents/workflow/harness-build.md           → implementar tasks com gates
@.cursor/skills/install-harness/SKILL.md   → processo de install em outro projeto
@.cursor/skills/harness-architect/SKILL.md → montar .claude/ de um projeto
@.cursor/skills/grill-me/SKILL.md          → aprofundar requisitos
@.cursor/skills/excalidraw-diagram/SKILL.md → gerar diagramas Excalidraw com argumentação visual
@.cursor/skills/make-slide-bootcamp-style/SKILL.md → deck, guia de leitura ou estudo em HTML (pt-BR)
@.cursor/skills/azure-boards/SKILL.md       → work items no padrão Icatu (board, cycle time, tipos)
@.cursor/skills/find-skills/SKILL.md        → descobrir skills no catálogo aberto (skills.sh)
@.cursor/kb/fastapi/                        → KB de FastAPI
@.cursor/kb/langgraph/                      → KB de LangGraph
@.cursor/kb/rag/                            → KB de RAG e busca semântica
@.cursor/rules/                             → todas as rules como contexto adicional
```

## Referência rápida de agents e skills

Ver `HARNESS-GUIDE.md` para a lista completa com descrição de cada agent e skill.
<!-- agents-only:end -->
