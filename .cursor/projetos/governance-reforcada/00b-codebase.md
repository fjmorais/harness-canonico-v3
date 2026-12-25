# Mapa do repositório — anel Governance

Gerado no brainstorm (2026-10-12) pelo codebase-explorer, antes de gravar a ideia. Somente leitura. O disco vence o sketch.

## Executive Summary

O anel Governance do canônico é um conjunto de freios **locais**. O kernel `agent-policies` (`agent-policies.yaml` + `config/agent_policies/`) classifica shell em `deny` ou `ask`, com bypass `HARNESS_ALLOW_DESTRUCTIVE=1` e hooks de IDE. Git hygiene (`git-hygiene.yaml`, `.githooks/`) cobre nome de branch, título de PR e heurística de segredo. Evidence-gate prova aceite de task e aponta o manifesto em `metrics/entregas.jsonl` via `evidencias_ref`. SI/LGPD vive em regra de prosa (`.claude/rules/seguranca.md` e o espelho `.cursor/rules/seguranca.mdc`), sem skill de scan.

A declaração **§1.3**, repetida nos cheatsheets e nos ADRs 003, 004 e 009, diz que esses gates não são Edit policies nem branch protection. Contornos documentados no próprio repo: `--no-verify`, clone sem `core.hooksPath`, bypass de ambiente e manifesto forjado à mão. O código não configura proteção de branch no remote.

O Loop 5 (`sketch/harness-evolution/plan.md`, fase 0) quer fechar o buraco com ADR **010** (número livre; 009 é o último arquivo em `docs/adr/`), matriz auto/ask/PR/deny, famílias Airflow prod e writes UC, playbook de Edit policies fora do código, skill de scan PII/LGPD e uma trilha única ligando evidence, fluxo e entregas. Tag `prod-*` fica fora deste loop.

## Deep Dive

### 1. agent-policies — famílias, severidade, bypass, fail modes, hooks

Contrato: `agent-policies.yaml` (`version: 1`). CLI: `config/agent_policies/cli.py` (`python -m config.agent_policies check|generate`). Decisão: `config/agent_policies/matcher.py`. Guard: `config/agent_policies/guard.py`.

`core_families` (linhas 23–30), todas `core: true` e `enabled_by_default: true`:

| Família | Severidade | Patterns |
|---|---|---|
| `shell` | deny | `rm-rf`, `mkfs` |
| `docker` | deny | `compose-down-v`, `compose-down-volumes`, `volume-rm`, `volume-prune` |
| `git` | ask | `push-force`, `reset-hard`, `clean-fdx` |
| `sql-cli` | deny | `dropdb`, `mysqladmin-drop`, `sql-drop-table` |
| `databricks-cli` | ask | `workspace-delete`, `clusters-delete`, `jobs-delete` |
| `terraform` | deny | `destroy`, `apply-destroy` |
| `k8s` | deny | `delete-all`, `delete-ns`, `drain` |

Extra opt-in, `core: false`: `cloud-cli-extra` / `aws-s3-rb` (deny). Não há família Airflow nem writes em Unity Catalog. O schema só aceita `deny | ask` (`config/agent_policies/contract.py` ~141–144). Não existe `propose`, `apply` nem `PR`.

Bypass (`guard.py` 15, 75–83, 124–125): `HARNESS_ALLOW_DESTRUCTIVE=1` só curto-circuita **deny** para `allow` e imprime `AUDIT bypass` em stderr (family, pattern, comando truncado ou `<redacted-credential-like>`). Ask não passa por esse short-circuit.

Fail modes (`guard.py` 94–120): se o engine quebra, severity assumida `deny` (ou omitida) → `action=deny`, `fail_mode=closed`; severity `ask` → `action=allow`, `fail_mode=open`.

Hooks:

| Runtime | Fio | Adapter |
|---|---|---|
| Claude | `.claude/settings.json` 102–111, `PreToolUse` matcher `Bash` → `.claude/hooks/agent_policies_pretooluse.sh` | `config/agent_policies/hooks/claude_pretooluse.py` — deny sai **exit 2**; ask/allow saem 0 |
| Cursor | `.cursor/hooks.json` 4–8, `beforeShellExecution` → `.cursor/hooks/agent_policies_before_shell.sh` | `config/agent_policies/hooks/cursor_before_shell.py` — permissão no JSON; o processo sai **0** mesmo no deny |

JSON inválido no stdin: os dois adapters negam (`claude_pretooluse.py` 54–57, exit 2; `cursor_before_shell.py` 46–54, exit 0 com `permission: deny`). Cheatsheet: `docs/agent-policies-cheatsheet.md` 10–48. O bypass **não** substitui ADR + confirmação humana para DDL/prod (`.claude/rules/seguranca.md` 74–78).

### 2. Git hygiene e o que a §1.3 declara

`git-hygiene.yaml` só tem regex de branch (`feat|fix|chore` / escopo kebab ≤ 40) e título de PR (`tipo(escopo): resumo` ≤ 72). Não menciona hooks, `--no-verify` nem Edit policies.

A §1.3 está na prosa:

- `docs/git-hygiene-cheatsheet.md` 5–9: sem Edit policies (Azure DevOps) ou branch protection equivalente, nenhum gate impede de fato; contornos `--no-verify` e clone sem bootstrap de hooks.
- `.claude/rules/git-hygiene.md` 31–32 e 38 (espelho `.cursor/rules/git-hygiene.mdc`): a mesma frase; a rule não substitui Edit policies.
- `.githooks/README.md` 22–25: hooks locais, mesmos contornos.

Hooks (`.githooks/README.md` 3–7):

| Hook | Efeito |
|---|---|
| `pre-commit` | Heurística de segredo, exit ≠ 0. Patterns em `.githooks/pre-commit` linhas 8–16 (prefixo AKIA, bloco PEM, atribuição de password, atribuição de api key, prefixo ghp, prefixo xox). Não imprime o valor. |
| `commit-msg` | Aviso Conventional Commits, não bloqueia |
| `pre-push` | Aviso de push em `master`/`main`, não bloqueia neste MVP |

Bootstrap: `git config core.hooksPath .githooks` (cheatsheet linha 66; helper `./scripts/bootstrap-githooks.sh` citado no README dos hooks). Gitleaks está só como caminho futuro no README (linhas 32–41), não implementado.

`docs/scm-pr-hibrido.md` descreve detecção `azure|github|ambiguous` e abertura híbrida de PR (`az repos pr create` / `gh pr create`). Não contém §1.3, Edit policies nem branch protection. `/nova-branch` sugere título e não abre PR.

`GIT_PREFLIGHT` (cheatsheet 80–83) é soft-block de instrução nos agents: fetch → sync `--ff-only` → árvore limpa → branch isolada. Não é gate de servidor.

### 3. evidence-gate, fluxo-events e `metrics/entregas.jsonl`

Três trilhas paralelas. O único elo mecânico verificado é `evidencias_ref`.

| Trilha | Onde | O que grava | Chave |
|---|---|---|---|
| Aceite | `evidence-gate.yaml`; `config/evidence_gate/check.py` 89–156; `close.py` 28–43 | Manifesto `evidencias/tasks/<id>.yaml`, logs, `audit.jsonl` append-only (`config/evidence_gate/audit.py` 1–34: `task_id`, `criterion_id`, `exit_code`, `log_path`, `command_summary`) | `evidencias_ref` obrigatório (`evidence-gate.yaml` 42) |
| Entrega | `metrics/entregas.jsonl`; schema em `metrics/README.md` 10–52 | Uma linha por task: critérios, gate, revisor, `commit`, `evidencias_ref` | `issue` + path do manifesto |
| Telemetria | `fluxo-events.yaml`; `config/fluxo_events/emit.py` 24–41 e 228–241 | JSONL em `projetos/{slug}/fluxo/`; `event_id` e `run_id` UUID v4 se omitidos; `parent_event_id` opcional; `task_id` se passado | IDs causais locais |

`config/fluxo_events/` não referencia `evidencias`, `entregas.jsonl` nem `audit.jsonl`. `ALLOWED_KEYS` do emit não inclui `evidencias_ref`. Busca em `metrics/entregas.jsonl`: há `evidencias_ref`; zero linhas com `event_id`, `run_id` ou `custo_estimado`. O campo `custo_estimado` existe no código do budget (`config/budget_gate/custo.py` 18–48) e o evidence `check` não o exige (ADR 009, linhas 24–25).

Honesty de cada um: evidence — manifesto forjável (`docs/evidence-gate-cheatsheet.md` 49–52; ADR 004 linha 30); fluxo — telemetria local, emit omitível (`fluxo-events.yaml` 14–15); budget — JSON e linha de entregas forjáveis, recusar o prompt não é branch protection (ADR 009, 48–50).

Audit do bypass de policies vai para **stderr**, não para o `audit.jsonl` do evidence-gate.

### 4. SI/LGPD

Regra global: `.claude/rules/seguranca.md` (espelho `.cursor/rules/seguranca.mdc`, §1.3 na linha 79).

PII listado nas linhas 18–34: CPF, RG, passaporte, email, telefone, nome, endereço, IP, localização, biometria, saúde, financeiro, menores. Invariantes de prosa: nunca em log nem em query string; UI só mascarada; processamento só para a finalidade declarada no `CLAUDE.md`. Se o projeto lida com PII, a rule pede `[AVISO_LGPD]` e `rules/pii.md` (linhas 86–90). Não há `rules/pii.md` neste canônico.

Não existe skill de scan PII/LGPD. Skills que citam PII só proíbem logar (`cloud-secrets`, `de-conformidade`) ou pedem metadados sem prompt (`grill-me`, `to-prd`, `to-tasks`).

Guia didático: `docs/guia/06-seguranca.html`. Busca nesse HTML não achou `Edit policies`, `agent-policies`, `§1.3` nem `scan`. O Loop 5, fase 4, pede atualizar esse guia — isso ainda não está no arquivo.

### 5. ADRs e o próximo número

Índice `docs/adr/README.md` 10–20: 001–009, todos Aceitos. Não há `docs/adr/010-*.md`.

| ADR | O que fixa para governança |
|---|---|
| `docs/adr/003-kernel-agent-policies-dual-runtime.md` | Kernel deny/ask, bypass, fail closed/open, hooks dual, foundation always-on. Sem Edit policies server-side. §1.3 nas linhas 50 e 55. |
| `docs/adr/004-kernel-evidence-gate.md` | `collect\|check`, cap 2 MiB, audit append-only, `evidencias_ref`. Gate local ≠ manifesto impossível de forjar. |
| `docs/adr/009-kernel-budget-gate.md` | Contador local; §1.3: ledger e entregas forjáveis; recusar o prompt não é branch protection. |

O sketch reserva o **010** para o Loop 5. O Loop 6 está marcado como ADR 011 no mesmo arquivo. 010 é ao mesmo tempo o próximo livre e o previsto no sketch.

### 6. O que o sketch pede e o repositório ainda não tem

Fonte: `sketch/harness-evolution/plan.md` 124–136 e `INVENTARIO-E-EVOLUCAO-HARNESS.md` 417–421.

| Pedido do Loop 5 | Estado verificado |
|---|---|
| Matriz auto / ask / PR / deny | Ausente. Severidade do contrato é só `deny \| ask`. |
| Famílias Airflow prod e writes UC | Ausentes em `agent-policies.yaml`. Databricks cobre só três deletes CLI em `ask`. |
| Playbook Azure DevOps/GitHub Edit policies | Ausente. `docs/scm-pr-hibrido.md` abre PR; não descreve policy de branch. |
| Skill PII/LGPD scan | Ausente. |
| Audit trail unificado (evidence + fluxo + entregas) | Ausente. Três stores, elo só por `evidencias_ref` entre manifesto e `entregas.jsonl`. |
| Atualizar `seguranca.md` e `06-seguranca.html` com o que ficou server-side | Os arquivos existem; não registram controle server-side. |
| Tag `prod-*` | Explicitamente fora deste loop (`plan.md` 136). Rule git-hygiene: fora da Fase 1. |

Ação manual que o inventário ainda recomenda: `/nova-branch`, proteger `main`, PII fora do chat, deploy só via PR humano. "Proteger `main`" está como passo humano em `sketch/harness-evolution/passo-a-passo.md`, não como código.

### 7. Testes que travam esses invariantes

| Invariante | Teste |
|---|---|
| Sete famílias core e amostras deny/ask | `tests/agent_policies/test_catalog.py` |
| Bypass + fail closed/open | `tests/agent_policies/test_guard.py` |
| Hooks Claude/Cursor e bypass no adapter | `tests/agent_policies/test_hooks.py` |
| §1.3 e `HARNESS_ALLOW_DESTRUCTIVE` na docs | `tests/agent_policies/test_docs_dogfood.py` |
| Contrato de branch/PR (não server-side) | `tests/git_hygiene/test_contract.py`, `tests/git_hygiene/test_scm.py` |
| `require_evidencias_ref` | `tests/evidence_gate/test_contract.py`; falha se ref quebrado em `tests/evidence_gate/test_check.py` |
| Audit append-only | `tests/evidence_gate/test_audit.py` |
| §1.3 do evidence | `tests/evidence_gate/test_docs_dod.py` |
| `event_id` / `run_id` gerados e opcionais no legado | `tests/fluxo_events/test_emit_causal_ids.py` |
| §1.3 do fluxo | `tests/fluxo_events/test_dogfood.py`, `tests/fluxo_events/test_docs_dev_loop.py` |

Não há teste de Edit policies, branch protection, família Airflow/UC, scan de PII, nem de correlação `event_id` ↔ `evidencias_ref`.
