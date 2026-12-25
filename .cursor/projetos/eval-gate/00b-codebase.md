# Eval Gate — mapa focado do código

Mapa do codebase-explorer em 2026-10-11, antes de fechar a ideia. Escopo: superfícies que o kernel `eval-gate` estende. O disco vence o sketch.

## Executive Summary

O canônico já separa três freios de entrega: `/validar` (ruff + mypy + pytest, com data-check só fora deste root), o evidence-gate (`collect|check`, manifesto, `evidencias_ref`) e o `revisor-codigo` (veredito soft). O `/scorecard` lê `metrics/entregas.jsonl` e mede processo de entrega. O `adversarial-judge` contesta grill ou PRD via OpenRouter e não trava o fluxo.

O buraco do anel Evaluation é um kernel de avaliação independente do autor da mudança: rubrica, conjunto golden e regressão em CI. Nada disso existe no disco (`eval-gate.yaml`, `config/eval_gate/`, agent `eval-judge`, `tests/eval_golden/`, ADR 008, `Makefile`).

Não confundir evidence-gate com eval: o primeiro prova que um comando saiu 0 e que o log cabe no manifesto. O revisor não substitui esse check. O judge não é gate. O scorecard declara que não mede qualidade de produto.

Loop 1 e Loop 2 estão shipados. `.claude/projetos/memory-gate/STATUS.md` está `CONCLUÍDO` (kernel `memory-gate`, ADR 006, tasks 99–106, commit `93f48bc`). `.claude/projetos/context-engineering/STATUS.md` está `CONCLUÍDO` (kernel `context-builder`, ADR 007, tasks 107–116, evidence-gate verde no ship, sem linha em `entregas.jsonl`). O sketch `sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md` ainda diz que os ADR 006 e 007 não existem e cita `make test`; o disco vence.

## Deep Dive

### 1. evidence-gate

| | |
|---|---|
| Contrato | `evidence-gate.yaml` (version 1; cap 2 MiB; fator 2×; `require_exit_zero`, `require_log_exists`, `require_test_path_or_waiver`, `require_evidencias_ref`) |
| Pacote | `config/evidence_gate/` — `cli.py`, `__main__.py`, `contract.py`, `collect.py`, `check.py`, `close.py`, `manifest.py`, `audit.py` |
| CLI | `python -m config.evidence_gate collect\|check` (`config/evidence_gate/cli.py`). Não há subcomando `close`. |
| Seed KEEP | `config/evidence_gate/templates/evidencias/` → `.harness/evidence-gate` com `"seed": true` em `.claude/skills/install-harness/scripts/stack_map.json` (foundation `always`) |
| Testes | `tests/evidence_gate/` — `test_contract.py`, `test_collect.py`, `test_check.py`, `test_audit.py`, `test_install_foundation.py`, `test_wiring.py`, `test_docs_dod.py` |
| Docs | `docs/evidence-gate-cheatsheet.md`, `docs/adr/004-kernel-evidence-gate.md`, DoD em `.cursor/rules/definicao-de-pronto.mdc` |

O que faz: `collect` executa o comando do critério, grava log e manifesto LWW e faz append em `audit.jsonl`. Log acima de 2 MiB falha (`fail_on_exceed: true`); não há `hard_timeout_seconds`. `check` exige exit 0, log existente e path de teste ou `waiver.human` com `reason`. Com `--entregas` e `--issue`, confere `evidencias_ref`. O close é helper Python: `close_task_evidence_gate`, `append_entrega_with_ref`, `revalidate_tasks_for_ship` (`config/evidence_gate/close.py`). O build chama isso em `.claude/agents/workflow/harness-build.md` (passo 5b); o ship revalida em `.claude/agents/workflow/harness-ship.md`.

O que prova hoje: o comando declarado rodou, saiu 0, o log existe e está sob o cap, e (quando `--entregas` entra) a linha da issue aponta para o manifesto.

O que não prova: qualidade da resposta do agente, rubrica, golden set, independência do juiz, nem que o manifesto não foi forjado (ADR 004, honesty §1.3). O `revalidate_tasks_for_ship` roda `check` sem `entregas_path`.

Ponto de extensão: o close do build/ship e a DoD (itens 2 e 9). O kernel permanece ortogonal; o eval-gate não entra dentro de `collect`.

### 2. `/validar`

Paths: `.claude/commands/validar.md` e `.cursor/commands/validar.md`. Install copia o comando Claude em `stack_map.json` (`dev_workflow` / foundation, path `.claude/commands/validar.md`).

O que faz: sempre `uv run ruff check --fix`, `uv run mypy` e `uv run pytest -q`. Se existir `backend/` ou `src/`, o alvo é essa pasta; neste canônico (sem essas pastas) o alvo é a raiz. Data-check só se `data_check_validate_argv` (`config/canonical_data_check/de_marker.py`) devolver argv: marker `.harness/data-check/project_profile.yaml`, ou SDP/DLT, ou vault (`secret_store` / auto-detect). DAB isolado não ativa. O root canônico (`data-engineering.yaml` + `config/canonical_data_check` + `CLAUDE.md` + `AGENTS.md`) retorna `False` em `should_run_data_check` — este repo não dispara data-check em si mesmo.

Hook Claude `Stop` (`.claude/settings.json`): o mesmo trio ruff/mypy/pytest, mas sai 0 imediato quando não há `backend/` nem `src/`. Neste canônico o Stop de código é no-op. A rule `.claude/rules/testes.md` descreve o Stop como bloqueio de pytest; o `settings.json` é o comportamento real. Não há `pyproject.toml` nem `uv.lock` na raiz. `requirements.txt` é marcador de stdlib. As provas do evidence-gate usam `python3 -m pytest`, não `uv run`.

O que prova: a suíte que alguém executou ficou verde (e, num filho com sinal DE/vault, o `validate` do data-check).

O que não prova: aceite por critério, `evidencias_ref`, veredito do revisor, nem regressão de rubrica.

Ponto de extensão: o comando é a suite global. Um eval por task não substitui esse passo e não se esconde dentro do data-check.

### 3. revisor-codigo

Paths: `.claude/agents/dev/revisor-codigo.md` e `.cursor/agents/dev/revisor-codigo.md`. Relação fixa em `.claude/agents/README.md`: `harness-build` chama o revisor antes de fechar a task.

Veredito: `aprovado` | `aprovado com ressalvas` | `bloqueado`. Bloqueantes: SI, invariante do `CLAUDE.md`, teste ausente ou fake. Higiene de tronco é ressalva. O agent não edita. Não roda `python -m config.evidence_gate check` no lugar do parecer.

Soft vs hard: a própria description e a DoD (item 4) dizem que o revisor não substitui `/validar` nem o check do manifesto. `bloqueado` trava o build por instrução do agent (`harness-build.md`); não há engine Python que impeça o merge.

O que prova: um parecer LLM no mesmo runtime (`model: inherit`), com `arquivo:linha`.

O que não prova: segunda família de modelo, golden set, nem exit code do manifesto.

Ponto de extensão: o slot de revisão no build (antes do evidence-gate). Um `eval-judge` independente não herda esse agent.

### 4. adversarial-judge

Paths: `.claude/skills/adversarial-judge/SKILL.md`, script `.claude/skills/adversarial-judge/scripts/run_judge.py`, espelho `.cursor/skills/adversarial-judge/SKILL.md`. O script chama `https://openrouter.ai/api/v1/chat/completions` com `OPENROUTER_API_KEY` e `OPENROUTER_JUDGE_MODEL` (sem default). Artefatos: `01-grill.md` → `01b-judge.md`, `02-prd.md` → `02b-judge.md`. Call sites: `harness-define` e `harness-design`, pergunta opt-in (a/b).

Não bloqueia. A skill diz “sempre consultivo, nunca bloqueia”. Sem chave, sem modelo ou com falha de rede, o fluxo segue. Não está no `stack_map.json` pelo nome `adversarial-judge` (não é foundation always-on como os kernels). Não revisa diff de código nem rubrica de task.

Ponto de extensão: padrão de segundo modelo e de artefato `*b-judge.md`. O escopo atual é plano (grill/PRD), não o close do build.

### 5. `/scorecard`

Paths: `.claude/commands/scorecard.md` e `.cursor/commands/scorecard.md`. Argumentos de hint: `[--desde <data|tag>] [--issue <N>]`. Não há `config/scorecard/` nem CLI. O agent lê git, `gh` e `metrics/entregas.jsonl` e escreve markdown.

O que mede hoje (o comando): % de critérios atendidos, change-failure, distribuição de veredito do revisor, tentativas até gate verde, lead time, autonomia (`intervencoes_humanas == 0`). `metrics/README.md` deriva as mesmas taxas a partir do JSONL e deixa change-failure como sinal manual. O comando diz que não mede qualidade da resposta do produto.

O que não mede: score de rubrica, regressão de golden set, custo, nem se o evidence-gate foi revalidado (só o que estiver nos campos da linha).

Ponto de extensão: uma coluna nova só existe se o schema de `entregas.jsonl` ganhar campo. Hoje não há campo de eval.

### 6. `metrics/entregas.jsonl`

Schema em `metrics/README.md`: `issue`, `titulo`, `data`, `criterios_aceite.{total,atendidos}`, `gate.{resultado,tentativas_ate_verde}`, `revisor.{veredito,bloqueantes,ressalvas}`, `intervencoes_humanas`, `commit`, `evidencias_ref` (obrigatório no schema e em `append_entrega_with_ref`).

No arquivo: 99 linhas; a última é a issue 106 (memory-gate, 2026-10-11). `evidencias_ref` aparece em 54 linhas, a partir da issue 53. As issues 49–52 (ship do próprio evidence-gate) estão sem o campo; as anteriores também. O STATUS do context-engineering confirma zero linhas para as tasks 107–116. Não há campo de score, rubrica ou golden.

Ponto de extensão: o append no close (`append_entrega_with_ref`) e a leitura do `/scorecard`. O campo `evidencias_ref` continua sendo do evidence-gate.

### 7. `make test` / CI

Não existe `Makefile`, `pyproject.toml` na raiz, `uv.lock`, `.github/workflows/`, `azure-pipelines.yml` nem `pytest.ini`. `.azuredevops/` tem só `pull_request_template.md`. A suíte é `tests/` (pytest por pacote), disparada por quem roda pytest ou por `/validar` quando executado. O `make test` citado no sketch não existe.

Ponto de extensão: não há alvo de CI para pendurar uma regressão de eval. O que existe é a convenção de `tests/<pacote>/` e o comando `/validar`.

## Padrão de kernel

Contrato que memory-gate e context-builder repetem, já no disco:

| Peça | memory-gate (Loop 1, shipado) | context-builder (Loop 2, shipado) |
|---|---|---|
| YAML na raiz | `memory-gate.yaml` | `context-builder.yaml` |
| Pacote | `config/memory_gate/` (`contract.py`, `cli.py`, `__main__.py`, `append.py`, `extract.py`, `prefetch.py`, `rotate.py`, `semantic.py`) | `config/context_builder/` (`contract.py`, `cli.py`, `__main__.py`, `render.py`, `handoff.py`, `selection.py`, `yaml_io.py`) |
| CLI | `python -m config.memory_gate prefetch\|append\|extract` | `python -m config.context_builder render\|write` |
| Seed KEEP | sim — `config/memory_gate/templates/memory/` → `.harness/memory`, `"seed": true` | não — ADR 007: install foundation sem seed; `stack_map.json` copia só `context-builder.yaml` e `.claude/skills/context-handoff` |
| Testes | `tests/memory_gate/` (`test_contract`, `test_append`, `test_extract`, `test_prefetch`, `test_cap`, `test_install_seed`, `test_wiring_agents`, `test_docs`) | `tests/context_builder/` (`test_contract`, `test_render`, `test_write`, `test_install`, `test_mirror`, `test_skill`, `test_wiring_agents`, `test_docs`) |
| Install | foundation `always` em `stack_map.json` | idem, sem seed |
| Cheatsheet | `docs/memory-gate-cheatsheet.md` | `docs/context-builder-cheatsheet.md` + spec `docs/context-builder.md` |
| ADR | `docs/adr/006-kernel-memory-gate.md` | `docs/adr/007-kernel-context-builder.md` |
| Agent “officer” | não existe | não existe |
| Espelho | engines únicos em `config/`; markdown de agent/skill/command em `.claude/` e `.cursor/` | igual |

O evidence-gate já segue o mesmo desenho (YAML + `config/evidence_gate/` + CLI + seed KEEP + `tests/evidence_gate/` + cheatsheet + ADR 004), com close em helper Python e sem subcomando extra. Os dois exemplares declaram ortogonalidade a evidence-gate, fluxo-events, agent-policies e `metrics/entregas.jsonl`. Nenhum dos dois avalia rubrica.

## Lacunas para o eval-gate

- Não existe `eval-gate.yaml`.
- Não existe `config/eval_gate/`.
- Não existe CLI `run`/`report` (nem outro subcomando) de eval.
- Não existe agent `eval-judge` em `.claude/agents/` nem em `.cursor/agents/`.
- Não existe `tests/eval_golden/` nem outro conjunto golden versionado no canônico.
- Não existe ADR 008 (o índice `docs/adr/README.md` para em 007).
- Não existe cheatsheet de eval-gate.
- Não existe entrada de eval-gate no `stack_map.json`.
- `metrics/entregas.jsonl` e `metrics/README.md` não têm campo de score ou rubrica.
- `/scorecard` não calcula regressão de avaliação.
- `adversarial-judge` não é bloqueante e não olha diff de task.
- `revisor-codigo` usa `model: inherit` e é soft.
- Não existe `Makefile` nem workflow de CI para um alvo `make test`.
- O sketch `sketch/harness-evolution/` descreve o Loop 3 como plano; não é código nem STATUS.
