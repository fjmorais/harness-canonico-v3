# Mapa do repositório — Context Engineering

Mapeado em 2026-10-11 pelo codebase-explorer, antes dos artefatos finais da fase 0. Foco: superfícies que o Loop 2 (Context) vai tocar. Nenhum Context Builder, skill ou ADR foi implementado neste mapa.

## Executive Summary

O Agent Harness Canônico é o framework que propaga agents, skills, KBs, rules e kernels para projetos filhos. Não há aplicação, servidor nem `docker-compose`. O contexto de sessão é prosa versionada mais um kernel de memória sem LLM.

O fluxo SDD monta contexto por instrução nos agents, não por um montador de prompt. `harness-define` (fase 1) lê `00-ideia.md`, `00b-codebase.md` se existir, e o grill da conversa, e grava `01-grill.md`. `harness-build` (fase 3) lê a task em `tasks/{slug}/`, o PRD e os invariantes do `CLAUDE.md`, e no enter pede `python -m config.memory_gate prefetch --slug {slug}`. O fechamento (`harness-ship`, fase 4) roda `/sync-context` e `extract`.

Rules always-on são as que não têm `paths:` no Claude (`seguranca`, `git-hygiene`, `definicao-de-pronto`); no Cursor isso vira `alwaysApply: true`. KBs roteiam por `.claude/kb/_index.yaml` (21 domínios). A skill `handoff` manda gravar no diretório temporário do SO. O `HANDOFF.md` da raiz é outro arquivo, gerado vazio no install e hoje preenchido na raiz deste clone.

## Deep Dive

### Entry points

| Entrada | Onde | Papel no contexto |
|---|---|---|
| `./install-harness` | `install-harness:9-10` | Chama `install_harness.py` |
| `python3 .claude/skills/install-harness/scripts/install_harness.py` | `install_harness.py:529` `generate_content` | Gera `CLAUDE.md`, `AGENTS.md`, `CONTEXT.md`, `HANDOFF.md` |
| `python -m config.memory_gate` | `config/memory_gate/__main__.py:5` → `cli.py:19` | `prefetch` \| `append` \| `extract` |
| Agent `harness-define` | `.claude/agents/workflow/harness-define.md:1` | Fase requisitos; espelho em `.cursor/agents/workflow/` |
| Agent `harness-build` | `.claude/agents/workflow/harness-build.md:1` | Fase implementar; prefetch no enter |
| Agent `harness-ship` | `.claude/agents/workflow/harness-ship.md:53` | Sync de contexto + extract |
| `check_context_drift.py` | `.claude/skills/sync-context/scripts/check_context_drift.py:20` | Drift, só leitura |
| `sync_agents_from_claude.py` | `.claude/skills/sync-context/scripts/sync_agents_from_claude.py:2` | Deriva `AGENTS.md` com `--apply` |

Não há `main.py`, `app.py` nem porta exposta. `requirements.txt:1-6` declara que o install usa só a standard library.

### Serviços / kernels relevantes ao Context

**`harness-define`** (`.claude/agents/workflow/harness-define.md:38-44`, `:182`, `:275-279`). Lê `.claude/projetos/{slug}/00-ideia.md` e, se existir, `00b-codebase.md`. Captura o Q&A do `/grill-me` no histórico da conversa. Grava `.claude/projetos/{slug}/01-grill.md` e marca `STATUS.md` como fase 1. Telemetria em `:291-296` usa `--phase <0-4>` (placeholder). O mapa canônico da fase 1 é `fluxo-events.yaml:29-33` (`REQUISITOS`: `grill-me`, `harness-define`). Este agent não chama `memory_gate`.

**`harness-build`** (`.claude/agents/workflow/harness-build.md:37-75`, `:202-208`, `:234-236`). Resolve `tasks/{slug}/NN-{titulo}.md` e lê Status, Blocked by, What to build, Acceptance criteria. Consulta KBs em `.claude/kb/`, rules da área e invariantes do `CLAUDE.md`. No enter, antes da primeira task:

```bash
python -m config.memory_gate prefetch --slug {slug} || true
```

O emit de enter usa `--phase 3` (`harness-build.md:234-236`), alinhado a `fluxo-events.yaml:41-45` (`IMPLEMENTAR`). A saída do prefetch fica no stdout do comando; nenhum código injeta esse texto no prompt.

**`memory-gate`** (`config/memory_gate/prefetch.py:17-49`, `cli.py:106-121`). Store default `.harness/memory` (`cli.py:16`). Lê `MEMORY.md` (blocos do slug) e as últimas 20 linhas JSONL daquele slug (`memory-gate.yaml:17-31`). Store ausente: exit 0 e corpo vazio (`cli.py:114-116`). `append` é a única escrita do JSONL (`append.py:1`). `extract` (ship) chama append e acrescenta o bloco; um segundo extract duplica (`harness-ship.md:187-197`). Sem hook de IDE: `tests/memory_gate/test_wiring_agents.py:51-73`.

**`sync-context`** (`.claude/skills/sync-context/SKILL.md:16-24`). Arquivos geridos: `CLAUDE.md`, `AGENTS.md`, `HANDOFF.md`, `CONTEXT.md`, `docs/adr/`. Obrigatório no passo 2 do `harness-ship.md:57-74` e no step 11 do Dev Loop (`.claude/agents/dev/dev-loop-executor.md:49`). Hook `Stop` em `.claude/settings.json:93-98` roda `check_context_drift.py --warn` no máximo a cada 240 minutos e sai 0.

**`install-harness`**. Categoria `foundation` (`stack_map.json:4-170`, `condition: always`) gera os quatro arquivos de contexto e copia `config/`, `memory-gate.yaml` e o seed `.harness/memory` (`seed: true`, KEEP). Categoria `dev_workflow` (`stack_map.json:173-222`, always) copia as skills `sync-context` e `handoff`. Rules always-on saem em `code_quality` (`stack_map.json:359-383`: `estilo-codigo`, `testes`, `seguranca`, `definicao-de-pronto`). `pipeline.md` vai em `pipeline_dados` (also always, `stack_map.json:575`). Na cópia para `.cursor/rules`, `convert_rule_to_mdc` (`install_harness.py:668-699`) põe `alwaysApply: true` quando o markdown não tem `paths:`.

**KBs.** Índice único `.claude/kb/_index.yaml:1-12` (espelho `.cursor/kb/_index.yaml`). O cabeçalho manda ler o índice antes de abrir um concept. Tetos: quick-reference 100, concept 150, pattern 200. 21 domínios, de `airflow` (`_index.yaml:15`) a `testing` (`:365`). Nenhum loader Python seleciona KB por fase ou task.

### Modelos e artefatos de contexto

| Artefato | Path | O que carrega |
|---|---|---|
| Contexto estático | `CLAUDE.md` | Invariantes, comandos, kernels. Fonte do `AGENTS.md` |
| Espelho | `AGENTS.md` | Derivado; bloco `<!-- agents-only:start -->` preservado (`sync_agents_from_claude.py:39-44`) |
| Domínio | `CONTEXT.md:1-18` | Glossário do que já está implementado |
| Handoff de sessão na raiz | `HANDOFF.md:1-7` | Atualizado em 2026-08-24; aponta o Dev Loop `PROMPT_FLUXO_EMIT_RUNTIME` |
| Ideia / mapa / grill | `.claude/projetos/{slug}/00-ideia.md`, `00b-codebase.md`, `01-grill.md` | `harness-brainstorm.md:329-332` grava o `00b` se o explorer rodou |
| Task | `tasks/{slug}/NN-*.md` | Unidade que o build lê |
| Contrato de memória | `memory-gate.yaml:15-31` | `MemoryGateContract` em `contract.py:44-50` |
| Episódio | `.harness/memory/sessions.jsonl` | `LessonRecord`: `ts`, `slug`, `funcionou`, `falhou`, `nao_repetir` (`append.py:18-26`) |
| Semântica | `.harness/memory/MEMORY.md` | `SemanticBlock` por cabeçalho `## {slug} — {data}` (`semantic.py:14-20`) |
| Índice de KB | `.claude/kb/_index.yaml` | `domains.*.entry_points`, concepts, patterns |
| Fase SDD | `fluxo-events.yaml:24-50` | 0 IDEIA … 4 ENCERRAR |

O template de `HANDOFF.md` no filho é stub (`install_harness.py:578-582`): estado atual e próximos passos em branco.

### Convenções

- Espelho `.claude/` → `.cursor/` na mesma sessão; rules `.md` viram `.mdc`.
- Rule Claude sem `paths:` carrega sempre: `seguranca.md:1-2`, `git-hygiene.md:1-2`, `definicao-de-pronto.md:1-2`. Com `paths:`, carrega por glob (exemplo `pipeline.md:1-8`).
- No Cursor, `alwaysApply: true` está em `definicao-de-pronto.mdc:3`, `seguranca.mdc:4` e `git-hygiene.mdc:4`. As demais rules com glob têm `alwaysApply: false`.
- `.cursor/rules/pipeline.mdc:1-9` ainda está no frontmatter Claude (`paths:`), sem `alwaysApply`.
- Não há loader Python de rules. O IDE aplica o frontmatter; `settings.json` não lista rules.
- Memória é fail-soft e só no build/ship, por instrução no markdown do agent. Dev Loop não faz prefetch.
- `AGENTS.md` não se edita à mão; o script deriva do `CLAUDE.md`.
- KB é disclosure progressivo pelo índice, não carga do domínio inteiro.

### Testes

- **Estratégia:** unitários de contrato e wiring por texto. Pytest, sem suíte e2e de prompt.
- **Memória:** `tests/memory_gate/` — `test_contract.py`, `test_prefetch.py`, `test_append.py`, `test_extract.py`, `test_cap.py`, `test_install_seed.py`, `test_docs.py`, `test_wiring_agents.py`. O wiring exige a string do prefetch no `harness-build` e a ausência de `memory-gate` nos hooks.
- **Install de contexto:** `tests/install_harness/test_context_rebind.py` — o `CLAUDE.md` do filho não pode herdar o título do canônico.
- **sync-context e handoff:** sem pacote de teste próprio. O gate `/validar` (`.claude/commands/validar.md:13-18`) roda ruff, mypy e pytest na raiz quando não existe `src/` nem `backend/`.

### Infraestrutura

Não há `docker-compose`, Dockerfile de produto nem portas. Python 3.10+ e stdlib. Seed de memória em `config/memory_gate/templates/memory/` → `.harness/memory/` com KEEP no reinstall. Store deste clone: `.harness/memory/sessions.jsonl` e `MEMORY.md`. Hook de drift no `Stop` (`.claude/settings.json:84-98`). O install no filho inclui permissão `Bash(python3 .claude/skills/sync-context/scripts/*)` (`install_harness.py:47`, `:593`).

### O que o Loop 2 ainda não tem

O plano em `sketch/harness-evolution/plan.md:76-88` descreve Context Builder, política de compaction e skill `context-handoff`. No código isso está ausente:

- Nenhum módulo, skill ou agent com nome context builder ou `context-handoff`.
- Nenhum motor de compaction de conversa. A skill `handoff` (`.claude/skills/handoff/SKILL.md:7`) é instrução de prosa: gravar no diretório temporário do SO, fora do workspace. Não há command `/handoff` em `.claude/commands/`.
- `COMO-USAR.md:235-249` descreve outro comportamento: `/handoff` criaria `HANDOFF.md` na raiz. O arquivo da raiz existe e é o que `sync-context` trata como estado de sessão (`SKILL.md:22`; `check_context_drift.py:37-40` marca `HANDOFF.md` como opcional). São dois destinos diferentes.
- `harness-define` não faz prefetch nem handoff de fase. `harness-build` não seleciona KB, rule ou tool por fase e task; a seleção continua manual na prosa do agent.
- O prefetch não entra no prompt por código. O agent é que deve ler o stdout.
- Rules e KBs continuam always-on ou por glob de path. Não há montagem por fase.
