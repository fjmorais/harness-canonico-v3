# Executive Summary

O canônico já tem quatro kernels no padrão **YAML na raiz + pacote `config/` + CLI `python -m` + seed `KEEP` + install**. Três deles entram na categoria `foundation` de `.claude/skills/install-harness/scripts/stack_map.json` (`agent-policies`, `evidence-gate`, `fluxo-events`). O de dados entra em `pipeline_dados` (também `always`); o engine viaja porque a foundation copia `config/` inteiro. Re-install de seed vira `KEEP` em `install_harness.py` (por volta da linha 362).

Não há `memory-gate.yaml`, `config/memory_gate/` nem `.harness/memory/` no disco. Sessão e continuidade vivem em prosa e JSONL soltos: `tasks/{slug}/`, `metrics/entregas.jsonl`, `.claude/projetos/{slug}/` (espelho parcial em `.cursor/projetos/`), `HANDOFF.md` na raiz, e a “memory bridge” do Dev Loop em `.claude/dev/progress/` — pasta que hoje só tem `.gitkeep`.

Hooks de IDE só freiam shell (`PreToolUse` / `beforeShellExecution`). Não existe hook pós-`harness-ship`. O ship é o agent `.claude/agents/workflow/harness-ship.md`, que revalida evidence-gate e trunca fluxo-events por instrução, não por hook.

# Deep Dive

## 1. Kernels e o padrão repetível

O `KEEP` é o mesmo para todo artefato com `"seed": true`: se o destino já existe, a ação é `KEEP` e o filho permanece dono (`install_harness.py`, comentário “seed runtime” ~362–368).

| Kernel | Contrato (raiz) | Pacote | CLI | Seed (template → destino) | Install | Testes |
|---|---|---|---|---|---|---|
| agent-policies | `agent-policies.yaml` | `config/agent_policies/` | `check`, `generate` | `config/agent_policies/templates/policies` → `.harness/policies` | foundation, `stack_map.json` ~116–139 | `tests/agent_policies/` |
| evidence-gate | `evidence-gate.yaml` | `config/evidence_gate/` | `collect`, `check` | `config/evidence_gate/templates/evidencias` → `.harness/evidence-gate` | foundation, ~120–146 | `tests/evidence_gate/` |
| fluxo-events | `fluxo-events.yaml` | `config/fluxo_events/` | `emit`, `render`, `truncate`, `check` | `config/fluxo_events/templates/fluxo` → `.harness/fluxo-events` | foundation, ~148–159 (+ command `/fluxo-live`) | `tests/fluxo_events/` |
| canonical_data_check | `data-engineering.yaml` | `config/canonical_data_check/` (+ loader `config/data_engineering/`) | `validate`, `baseline`, `compare`, `report`, `explain` | `config/canonical_data_check/templates/data-check` → `.harness/data-check` | categoria `pipeline_dados` (~637–641), condição `always`; engine chega com o copy de `config/` da foundation (~104–106) | `tests/data_engineering/` |

Entrypoints: `config/<pacote>/__main__.py` delega para `cli.py`. Prog do DE: `canonical-data-check`.

**Ortogonalidade já escrita no disco**

- `agent-policies.yaml` (cabeçalho): `DE-A002` é código versionado DE; este kernel é sessão Bash. Cheatsheet `docs/agent-policies-cheatsheet.md` ~50–57: “Não unificar kernels”.
- `evidence-gate.yaml` ~19: ortogonal a agent-policies e a `/validar`. Cheatsheet `docs/evidence-gate-cheatsheet.md` ~3–4 e ~45–46: Bash deny ≠ aceite; revisor soft não substitui o gate.
- `fluxo-events.yaml` ~14–15: ortogonal a evidence-gate (aceite hard) e agent-policies (Bash deny). Cheatsheet `docs/fluxo-events-cheatsheet.md` ~3–6 e ~80–81: live é complementar; STATUS / scorecard / PROGRESS / entregas permanecem. Cap 2 MiB aqui é rotate keep-tail; no evidence-gate é fail-on-exceed.
- `data-engineering.yaml` ~14–15: pacote E (vault) é ortogonal ao perfil DE.
- `harness-ship.md` ~219: “Telemetria ≠ evidence-gate ≠ agent-policies.”

## 2. ADRs 003, 004 e 005

Índice em `docs/adr/README.md` (linhas 14–16). Os três estão **Aceitos**, data 2026-08-13. Não há ADR 006 no índice.

**003 — Kernel agent-policies dual-runtime.** Kernel separado, paralelo a git-hygiene e data-engineering: contrato `agent-policies.yaml` e engine `config/agent_policies/`. Híbrido deny-hard / ask, bypass `HARNESS_ALLOW_DESTRUCTIVE=1`, fail closed no deny e fail open no ask. Paridade Claude (`PreToolUse`) e Cursor (`beforeShellExecution`), install foundation always-on com seed `.harness/policies` KEEP. Sem “policy officer”; `DE-A002` fica de fora.

**004 — Kernel evidence-gate.** Kernel separado (`collect|check`), sem fundir com `/validar`, agent-policies ou DE. Foundation always-on e seed `.harness/evidence-gate/` KEEP. `collect` executa o comando; cap 2 MiB com fail-on-exceed; prova atual é LWW e `audit.jsonl` é append-only. `evidencias_ref` passa a ser obrigatório em `metrics/entregas.jsonl`. Sem “evidence officer” e sem Stop dual.

**005 — Kernel fluxo-events.** Kernel separado (`emit|render|truncate`), sem fundir com evidence-gate, agent-policies ou `/validar`. Foundation always-on e seed `.harness/fluxo-events/` KEEP. Live sem SSE; cap 2 MiB com rotate keep-tail; no ship, truncate N=100; fail-soft (omitir emit não quebra DoD). Addendum de 2026-08-17 acrescenta `dev_loop_map` 0–6 e slug `dev-loop-*`, e mantém a mesma ortogonalidade.

## 3. Hooks

O que existe em `.claude/hooks/` e `.cursor/hooks/`:

- `.claude/hooks/agent_policies_pretooluse.sh` executa `python -m config.agent_policies.hooks.claude_pretooluse`. O fio está em `.claude/settings.json` ~102–111: `PreToolUse` com matcher `Bash`.
- `.cursor/hooks.json` só registra `beforeShellExecution` → `.cursor/hooks/agent_policies_before_shell.sh` → `python -m config.agent_policies.hooks.cursor_before_shell`. Famílias ativas no JSON: shell, docker, git, sql-cli, databricks-cli, terraform, k8s. `policy_source`: `agent-policies.yaml`.

No mesmo `settings.json` há `PostToolUse` (ruff format/check em `Edit|Write`, no-op se não existir `backend/` ou `src/`) e `Stop` (ruff+mypy+pytest no mesmo critério, mais um aviso de drift de contexto). Nenhum dos dois é ship.

**Hook pós-`harness-ship`: não existe.** O fechamento está escrito no agent `.claude/agents/workflow/harness-ship.md`: revalida `python -m config.evidence_gate check` (~41–48) e, em fail-soft, `python -m config.fluxo_events truncate --keep 100` (~210–216). Não há script de hook com esse papel em `.claude/hooks/` nem entrada correspondente em `.cursor/hooks.json`.

## 4. Onde sessão e memória vivem hoje

Arquivos e pastas abertos neste mapa:

- **`tasks/`** — issues locais por slug. `tasks/README.md` ~7–14: `tasks/{slug}/NN-*.md`, mesmo `{slug}` de `.claude/projetos/{slug}/`, numeração global `NN`. O índice vai de git-hygiene (01–08) até `tasks/pipeline-runtime-gates/` (94–98), todos marcados done.
- **`metrics/entregas.jsonl`** + **`metrics/README.md`**. Uma linha JSON por task para o `/scorecard`. Schema inclui gate, revisor, `intervencoes_humanas`, `commit`. `evidencias_ref` é obrigatório no README (~50); nas linhas lidas, issues antigas (ex. issue 1) não têm o campo; a partir da issue 53 o path do manifesto aparece.
- **`.claude/projetos/`** — um diretório por slug com `STATUS.md` (12 STATUS abertos, incluindo `dev-loop-dogfood`). Provas em `evidencias/tasks/*.yaml`. Telemetria em `{slug}/fluxo/events.jsonl` (7 slugs, entre eles `medallion-sdd-gates`, `fluxo-grafo-causal`, `dev-loop-dogfood`). Stack causal gitignored: `**/fluxo/stack.json` (`.gitignore` ~103).
- **`.cursor/projetos/`** — espelho dos mesmos slugs, sem `dev-loop-dogfood`. A CLI de fluxo-events tem `--mirror-cursor` para copiar append/render.
- **Handoff.** `HANDOFF.md` na raiz (lido): continuidade de sessão, atualizado em 2026-08-24, aponta `.claude/dev/tasks/PROMPT_FLUXO_EMIT_RUNTIME.md`. A skill `.claude/skills/handoff/SKILL.md` ~7 manda gravar o handoff de conversa no diretório temporário do SO, fora do workspace, e não duplicar PRD/ADR/issues.
- **Dev Loop.** `.claude/dev/readme.md` ~30 chama `progress/` de memory bridge. `.claude/dev/_index.md` ~56–80: `progress/PROGRESS_{NOME}.md` persiste iterações e `--resume` retoma dali; log previsto em `logs/LOG_{NOME}_{TS}.md`. No disco, `.claude/dev/progress/` e `.cursor/dev/progress/` só contêm `.gitkeep`. Não existe `.claude/dev/logs/` nem `.cursor/dev/logs/`. Prompts ativos estão em `.claude/dev/tasks/` (`PROMPT_FLUXO_EMIT_RUNTIME.md`, `PROMPT_FLUXO_TASK_DELEGATION.md`). `.cursor/dev/tasks/` só tem `.gitkeep`. Template lido: `.claude/dev/templates/PROGRESS_TEMPLATE.md`.

## 5. O que a memory-gate não deve duplicar

Cada um destes já tem dono, contrato e install. Um kernel de memória novo copia o **formato** (YAML + `config/` + CLI + seed KEEP + foundation), e deixa o **conteúdo** onde está:

- **evidence-gate** — aceite mecânico por task (`collect|check`, manifesto LWW, `audit.jsonl`, cap 2 MiB fail-on-exceed). ADR 004 e o cheatsheet deixam isso fora de `/validar` e do deny de shell.
- **fluxo-events** — telemetria live (`events.jsonl`, `live.html`, `emit|render|truncate`, fail-soft, rotate keep-tail). ADR 005 e `harness-ship.md` ~208: complementar a STATUS, scorecard e evidence-gate.
- **agent-policies** — deny/ask de shell na sessão (hooks acima). ADR 003 e o cheatsheet separam isso de `DE-A002` e de aceite.
- **`metrics/entregas.jsonl`** — registro de entrega que alimenta o `/scorecard` (`metrics/README.md` ~5–6). O cheatsheet de fluxo-events (~5–6) lista entregas entre o que o live não unifica.

Mapa produzido pelo codebase-explorer antes de gravar a ideia. Não é implementação do kernel.
