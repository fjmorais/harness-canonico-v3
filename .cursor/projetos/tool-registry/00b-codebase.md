# Tool Registry — mapa do código

Mapa do codebase-explorer em 2026-10-13, antes de fechar a ideia. Somente leitura. O disco vence o sketch.

## Executive Summary

Este repositório é a fonte de verdade do Agent Harness Method. Ele guarda agents, skills, KBs, rules, commands e kernels, e o `/install-harness` copia esse conjunto para projetos filhos. Não há aplicação de produto, API HTTP nem banco próprio.

Stack: Python 3.10+ (stdlib) nos kernels em `config/`; Markdown/YAML como contrato; pytest nos testes. `requirements.txt` declara que o instalador não pede pip. Não existe `pyproject.toml` na raiz nem `docker-compose.yml`.

Entry point: `install-harness` chama `.claude/skills/install-harness/scripts/install_harness.py`. Cada kernel entra por `python -m config.<kernel>`. O IDE lê `.mcp.json`, `.claude/settings.json` e `.cursor/hooks.json`.

Nenhuma porta escutada por este repo. Os MCPs em `.mcp.json` são processos que o IDE sobe (`context7`, `postgres`).

`config/tool_registry/`, schema JSON de tool, dispatcher e ADR 011 não existem.

## Deep Dive

### Entry points

| Entrada | Arquivo | Função |
|---|---|---|
| Instalador | `install-harness` | wrapper → `install_harness.py` |
| Foundation | `.claude/skills/install-harness/scripts/stack_map.json` | categoria `foundation`, `condition: always` |
| Context Builder | `config/context_builder/cli.py` | `render` \| `write` |
| Agent-policies | `config/agent_policies/cli.py` | `check` \| `generate` |
| Evidence-gate | `config/evidence_gate/cli.py` | `collect` \| `check` |
| Hook Claude | `.claude/hooks/agent_policies_pretooluse.sh` | `python -m config.agent_policies.hooks.claude_pretooluse` |
| Hook Cursor | `.cursor/hooks/agent_policies_before_shell.sh` | `python -m config.agent_policies.hooks.cursor_before_shell` |
| MCP | `.mcp.json` | `mcpServers.context7` e `mcpServers.postgres` |

Não há `main.py`, `app.py` nem router HTTP.

### Kernels em `config/`

| Módulo | Contrato | CLI | Papel |
|---|---|---|---|
| `context_builder` | `context-builder.yaml` | `render\|write` | Catálogo por fase SDD 0–4 |
| `agent_policies` | `agent-policies.yaml` | `check\|generate` | Freio de shell dual-runtime |
| `evidence_gate` | `evidence-gate.yaml` | `collect\|check` | Prova de aceite por task |
| `memory_gate` | `memory-gate.yaml` | `prefetch\|append\|extract` | Memória episódica, sem LLM |
| `fluxo_events` | `fluxo-events.yaml` | `check\|emit\|render\|truncate` | Telemetria local do fluxo |
| `eval_gate` | `eval-gate.yaml` | `run\|report` | Eval offline |
| `budget_gate` | `budget-gate.yaml` | `check\|status` | Contador local de sessão |
| `canonical_data_check` | `data-engineering.yaml` | `validate\|baseline\|…` | Norma DE |
| `git_hygiene` | `git-hygiene.yaml` | adapter SCM | Regex de branch e título de PR |

O pacote `config/` inteiro entra na foundation (`stack_map.json`, `kind: copy`).

### Modelos de dados

Não há ORM. Os modelos são dataclasses congeladas carregadas do YAML.

| Modelo | Arquivo | Campos-chave |
|---|---|---|
| `PhaseCatalog` | `config/context_builder/contract.py` | `kb`, `skills`, `tools`, `sources` |
| `PolicyPattern` | `config/agent_policies/contract.py` | `severity`, `match`, `tool_deny`, `prod_gate` |
| `GuardResult` | `config/agent_policies/guard.py` | `action` deny/pr/ask/allow, `bypassed`, `fail_mode` |
| `ManifestSchema` | `config/evidence_gate/contract.py` | `required_fields`, `criterion_required` |
| MCP estático | `.mcp.json` | `command`, `args`, `env` — sem schema de tool |

`tools` no contrato da fase não pode ser lista vazia (`config/context_builder/contract.py`, `allow_empty=False`). No `## Context` da task, a chave presente substitui a lista e aí vazio é aceito (`config/context_builder/selection.py`).

### Como tools e MCPs são declarados hoje

**MCP.** Um único arquivo, `.mcp.json`. Dois servidores always-on: Context-7 (`npx @upstash/context7-mcp`) e Postgres placeholder com `--access-mode=restricted`. A foundation copia o arquivo como está. Não há loader on-demand, nem `.cursor/mcp.json`.

**Tools do IDE.** Nomes soltos no YAML do Context Builder (`context-builder.yaml`: Read, Write, Edit, Bash, AskUserQuestion, Task). O `render` grava essa lista em `projetos/{slug}/context-manifest.yaml`. A checagem de arquivos existentes cobre KB e skill; tools e sources não são arquivo.

**Permissões Claude.** `.claude/settings.json`: `allow` inclui Read, Edit, Write e prefixos de Bash; `deny` é gerado a partir de `tool_deny` do `agent-policies.yaml`. Deny vazio aborta o install.

**Hooks.** Claude: `PreToolUse` com matcher `Bash`. Cursor: `beforeShellExecution`. Os dois chamam o mesmo `evaluate_command`. Também há hooks de budget e, no Claude, `PostToolUse` (ruff) e `Stop` (ruff+mypy+pytest). Nenhum hook inspeciona Read, Write, Edit ou MCP.

**Skills e commands.** Skills são pastas com `SKILL.md`. Commands são Markdown invocados com `/nome`. Não há registry que valide argumentos nem despache execução.

**KB LangGraph.** `.claude/kb/langgraph/concepts/tool-design.md` é documentação de domínio para grafos em projetos filhos. Não é o kernel de tools deste framework.

### O que o agent-policies já barra

O matcher olha o texto do comando shell. Precedência: deny, depois `pr`, depois `ask`, senão allow. Fora do catálogo, allow.

| Severidade | Exemplos | Efeito |
|---|---|---|
| deny | `rm -rf`, `mkfs`, `docker compose down -v`, `dropdb`, `terraform destroy`, `kubectl delete --all` | Claude exit 2; Cursor `permission: deny`. Engine quebrado → fail closed |
| pr | `git push` em `main`/`master`; Airflow publish/unpause/trigger com marca `prod`; escrita UC com sufixo de catálogo | Bloqueia e pede pull request. `HARNESS_ALLOW_DESTRUCTIVE` não vale |
| ask | `git push --force`, `git reset --hard`, `databricks … delete` | Cursor pede confirmação. Claude devolve exit 0 + `permission=ask`. Engine quebrado → fail open |

Famílias `airflow` e `databricks-uc` estão no core, mas o pattern só casa com `prod_gate`. Extra `cloud-cli-extra` fica desligado até `.harness/policies/project_profile.yaml`.

### Install — foundation always-on

Categoria `foundation` em `stack_map.json`, `condition.type: always`. Copia, entre outros: `config/`, `docs/`, os YAML dos kernels, `.mcp.json`, hooks Claude/Cursor e a skill `context-handoff`.

Seeds `seed: true` (re-install = KEEP): `.harness/policies`, `.harness/evidence-gate`, `.harness/fluxo-events`, `.harness/memory`. O context-builder entra sem seed.

Para um registry aparecer no filho, o padrão já usado seria: YAML na raiz como item `copy` da foundation e o pacote Python dentro de `config/`, que já é copiado inteiro. Seed KEEP só se houver estado mutável do filho. Isso não está feito: não há entrada `tool-registry.yaml` nem `config/tool_registry/` no `stack_map.json`.

### Forma dos kernels de referência

| Peça | evidence-gate | context-builder | agent-policies |
|---|---|---|---|
| YAML | `evidence-gate.yaml` | `context-builder.yaml` | `agent-policies.yaml` |
| Pacote | `config/evidence_gate/` | `config/context_builder/` | `config/agent_policies/` |
| CLI | `collect\|check` | `render\|write` | `check\|generate` |
| Testes | `tests/evidence_gate/` | `tests/context_builder/` | `tests/agent_policies/` |
| Seed | `.harness/evidence-gate/` KEEP | sem seed | `.harness/policies/` KEEP |
| ADR | `docs/adr/004-kernel-evidence-gate.md` | `docs/adr/007-kernel-context-builder.md` | `docs/adr/003-kernel-agent-policies-dual-runtime.md` |

### Testes e infraestrutura

Testes unitários de contrato, CLI, hooks, install e wiring. Pytest via `/validar` e hook `Stop`. O anel Tools não tem suíte porque o pacote não existe.

Sem Dockerfile, compose, k8s ou serviço escutando porta. O plano do Loop 6 está em `sketch/harness-evolution/plan.md`. ADR 011 não está em `docs/adr/`.

## Mapa específico para Tool Registry

### O que já existe

- MCPs estáticos always-on em `.mcp.json`, copiados pela foundation.
- Lista de nomes de tool por fase, advisory, em `context-builder.yaml`, gravada no manifesto.
- Override por task via `## Context`.
- Freio de Bash com error shape próprio: `permission` deny/pr/ask/allow.
- `tool_deny` como string de permissão Claude, gerada no install.
- Inventário do gap em `sketch/harness-evolution/plan.md` e `sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md`.

### Lacuna

- `config/tool_registry/`
- contrato YAML na raiz
- schema JSON de tool
- dispatcher validate → execute
- error shapes `retryable`, `permission`, `schema_violation` como contrato de tool
- mount on-demand por task
- escalação para tool de escrita
- ADR 011
- testes `tests/tool_registry/`
- entrada do registry no `stack_map.json`

O Context Builder documenta o limite: a lista orienta o agent, não bloqueia tool no IDE, e não há registry (`docs/context-builder-cheatsheet.md`, `docs/adr/007-kernel-context-builder.md`, `docs/context-builder.md`).

### Arquivos que o design posterior precisa ler

- `context-builder.yaml`, `config/context_builder/contract.py`, `selection.py`, `render.py`, `cli.py`
- `docs/context-builder.md`, `docs/context-builder-cheatsheet.md`, `docs/adr/007-kernel-context-builder.md`
- `agent-policies.yaml`, `config/agent_policies/matcher.py`, `guard.py`, `generate.py`, `hooks/claude_pretooluse.py`, `hooks/cursor_before_shell.py`
- `.claude/settings.json`, `.cursor/hooks.json`, `.claude/hooks/agent_policies_pretooluse.sh`
- `.mcp.json`, `stack_map.json`, `install_harness.py`
- `evidence-gate.yaml` + `config/evidence_gate/` como molde de contrato, CLI e seed
- `sketch/harness-evolution/plan.md` (Loop 6) — esboço, não código

## Riscos de duplicar mecanismo

**Policies e registry.** O agent-policies já decide allow/deny/ask sobre Bash e já emite `permission`. Um dispatcher com o mesmo shape no mesmo comando criaria dois vereditos. O hook só vê Bash. Read, Write, Edit e MCP passam por fora. Comando fora do catálogo vira allow. Tool desconhecida com erro `retryable` seria outra política, em outra camada.

**Context Builder e registry.** A lista `tools` já escolhe nomes por fase e a task pode substituí-la. Ela não executa, não valida schema e não esconde tool no IDE. Tratar o manifesto como mount real quebraria o ADR 007.

**Install.** `config/` é cópia wholesale. Um pacote novo em `config/tool_registry/` viajaria sozinho, mas o YAML de contrato na raiz só propaga se entrar no `stack_map.json`. `.mcp.json` continua always-on enquanto o install copiar o arquivo inteiro.

**Escrita.** `.claude/settings.json` permite Read, Edit e Write sem escalação. O freio de escrita que existe é regex de shell. Uma regra “tool de escrita exige escalação” não tem gancho hoje nesses três nomes.
