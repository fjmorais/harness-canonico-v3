# Context Engineering — Grill & Requisitos

Slug: `context-engineering`  
Branch: `feat/context-engineering`  
Grill fechado em: 2026-10-11  
SI: **a** · Tipo: **e** (evolução do canônico)  
Fontes: `00-ideia.md`, `00b-codebase.md`, `sketch/harness-evolution/plan.md` (Loop 2), `sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md` §6.2  
Define enriquecido em: 2026-10-11

> Decisões 1–19 fechadas no `/grill-me`. Decisões 20–21 fechadas no `harness-define`. Não reabrir.

## Checklist de completude (qualquer tipo)

| Dimensão | Status |
|---|---|
| Problema real (não sintoma) | OK — contexto estático (rules/KBs sempre carregados); sessões longas degradam |
| Usuários / personas | OK — ver seção abaixo |
| Critérios de sucesso mensuráveis | OK — ver seção abaixo |
| Out of scope | OK — ver WON'T |
| Restrições técnicas | OK — um kernel, CLI sem LLM, foundation sem seed |
| SLA / performance | OK — best effort em arquivo local; sem alvo numérico de latência |

## Contexto (da sessão /grill-me)

### Problema

O contexto de sessão é estático: rules e KBs carregam sem recorte por fase e task, e a sessão longa degrada. Não existe Context Builder. A skill `handoff` grava no diretório temporário do sistema. O `HANDOFF.md` da raiz é outro arquivo, do `/sync-context`. O prefetch do memory-gate sai no stdout e não entra num manifesto.

### Usuários

| Persona | Pain / necessidade |
|---|---|
| Mantenedor do canônico | Um kernel no formato já shipado (YAML + `config/` + CLI + foundation), sem fundir com memory-gate, evidence-gate, fluxo-events ou agent-policies |
| `harness-define` e `harness-build` | No enter, gerar o manifesto da fase (e da task, no build) sem colar o corpo dos KBs |
| Agents de exit (brainstorm, define, design, build, ship) | No exit, gravar o handoff da fase e citar o path |
| Humano na sessão nova | Ler só o `HANDOFF.md` do slug e seguir; o manifesto nasce de novo no enter de define ou build |

### Objetivos (MoSCoW)

**MUST:**

- Um kernel: `context-builder.yaml` + `config/context_builder/` + CLI `render` e `write`, sem LLM
- `render --slug --phase [--task]` grava `.claude/projetos/{slug}/context-manifest.yaml` com paths de KB e skill, nomes de tools e, só na fase de implementar, a linha do comando `python -m config.memory_gate prefetch --slug {slug}`
- O pacote não importa `memory_gate`. O define não ganha prefetch
- Default de kb, skills e tools por fase SDD 0–4 no contrato. Seção opcional `## Context` na task substitui essas três listas. Sem a seção, vale o default. Tasks antigas seguem sem edição
- Path listado que não existe no disco: `render` sai 1 e não grava o manifesto
- Fase desconhecida: `render` sai 1
- `write` persiste as quatro seções que o agent redige: Decisões tomadas, Pendências, Arquivos alterados, Próximo passo. A CLI não inventa texto
- Seção vazia ou só com espaço: `write` sai 1. Sem teto de bytes neste loop
- Um único `HANDOFF.md` por slug. Cada `write` substitui o arquivo. Cada `render` substitui o manifesto. Sem append
- `render` no enter de `harness-define` e `harness-build`. `write` no exit de `harness-brainstorm`, `harness-define`, `harness-design`, `harness-build` e `harness-ship`, com citação do path
- Compress é ler o `HANDOFF.md` numa sessão nova. Sem subcomando `compact`
- O manifesto não lista `CLAUDE.md`, `AGENTS.md`, `CONTEXT.md`, o `HANDOFF.md` da raiz nem `.claude/dev/progress/`
- Rules always-on (`seguranca`, `git-hygiene`, `definicao-de-pronto`) continuam always-on e fora do manifesto
- A lista de tools orienta o agent e não bloqueia tool no IDE
- Se `.cursor/projetos/` existir, a mesma chamada grava o espelho. Se não existir, sai 0 só com `.claude/`
- Skill `context-handoff` só roteia o `write`. A skill `handoff` permanece
- Install foundation copia contrato, pacote e skill. Sem seed em `.harness/`
- Spec `docs/context-builder.md` com as quatro estratégias. ADR 007 curto, referenciando memory-gate
- Testes pytest
- `write` e `render` ficam fora do `/validar` e do evidence-gate

**SHOULD:**

- Cheatsheet de uma página na fase 4
- Mensagem de stderr que nomeia a seção vazia ou o path ausente

**COULD:**

- Nada neste loop

**WON'T:**

- Compaction automática via LLM e subcomando que resume o chat
- Tool registry, dispatcher e MCP on-demand (Loop 6)
- Dev Loop / `EXIT_COMPLETE` / `PROGRESS.md`
- Seed em `.harness/` e store global de contexto
- Import de `config.memory_gate`
- Tirar `alwaysApply` de segurança, git hygiene ou definição de pronto
- Colar o corpo dos KBs no HANDOFF ou no manifesto
- Substituir a skill `handoff` ou o `HANDOFF.md` da raiz
- Teto de bytes no `write`
- Hook de IDE
- Agent “context officer”
- Unificar com memory-gate, evidence-gate, fluxo-events, agent-policies ou `metrics/entregas.jsonl`

### Out of Scope

Tudo em WON'T. O conteúdo concreto das listas por fase (quais KBs, skills e nomes de tools em cada fase 0–4) não foi escolhido no grill. O mecanismo está fechado. O `harness-design` preenche essas listas no contrato antes da implementação.

### Restrições

- Escopo de um kernel, CLI determinística, sem LLM
- SI nível **a**. Sem `[AVISO_LGPD]` novo. A CLI não varre PII no texto das seções. O agent não coloca PII no handoff (§1.3: o gate não prova ausência de PII)
- Ortogonal ao memory-gate: o manifesto só cita o comando de prefetch na fase de implementar
- Sem commit/push sem acordo. Branch local `feat/context-engineering` em `cab6a89`; fetch Azure falhou; remoto não tratado como sincronizado
- Dev Loop fora

## Decisões (1–19) — fechadas no grill

| # | Tema | Escolha |
|---|---|---|
| 1 | Forma | Kernel determinístico. YAML + CLI sem LLM. Agents chamam por instrução |
| 2 | Path do handoff | `.claude/projetos/{slug}/HANDOFF.md` e espelho `.cursor/`. Raiz segue no `/sync-context`. Skill `handoff` permanece |
| 3 | Select | Manifesto de paths. A CLI não cola o texto dos KBs |
| 4 | Autoria | O agent redige as quatro seções. A CLI persiste. Seção vazia sai 1. Fora do `/validar` e do evidence-gate |
| 5 | Arquivo do select | `context-manifest.yaml` irmão do HANDOFF |
| 6 | Memory-gate | Ortogonal. O manifesto do build cita o prefetch. Sem import. Define sem prefetch |
| 7 | Tools | Lista de nomes por fase. Sem registry e sem desligar MCP. Não bloqueia tool no IDE |
| 8 | Call sites | `render` no enter de define e build. `write` no exit de brainstorm, define, design, build e ship |
| 9 | Dev Loop | Fora. Continua em `.claude/dev/progress/` |
| 10 | Rules always-on | Fora do manifesto. Continuam always-on |
| 11 | Fase + task | Default por fase. `## Context` opcional na task substitui kb, skills e tools |
| 12 | Superfície | `context-builder.yaml`, `config/context_builder/`, `render` e `write`. Fase desconhecida sai 1. `--task` opcional |
| 13 | Install | Foundation copia contrato, pacote e skill. Sem seed |
| 14 | Skill | `context-handoff` só roteia o write |
| 15 | Compress | É o HANDOFF. A sessão nova lê esse arquivo. Manifesto nasce de novo no enter. Sem `compact` |
| 16 | Isolate | O manifesto não lista CLAUDE, AGENTS, CONTEXT, HANDOFF da raiz nem Dev Loop |
| 17 | Escrita | Um arquivo por slug, substituído. Sem append |
| 18 | Documento | Spec em `docs/context-builder.md`. ADR 007 curto. Cheatsheet na fase 4 |
| 19 | Espelho | A CLI grava `.claude/` e, se existir, `.cursor/`. Sem a pasta, sai 0 |

## Decisões (20–21) — fechadas no define

| # | Tema | Escolha |
|---|---|---|
| 20 | Path ausente | `render` sai 1 e não grava o manifesto se algum path listado não existe |
| 21 | Teto | Sem teto de bytes. Seção vazia ou só espaço sai 1 |

## Vault / secrets cloud

- Usa cofre cloud?: **não**
- Provedor: N/A
- SI nível **a** — sem key vault

## Especificações implícitas detectadas

| Lente | Registro |
|---|---|
| **I1** Falha de dependência | Prefetch continua fail-soft no memory-gate; este kernel só cita o comando. Contrato ou fase inválidos, e path ausente: `render` sai 1 e não grava. Pasta `.cursor/projetos/` ausente: sai 0 |
| **I2** Concorrência | Sem mutex. Dois `write` no mesmo slug: o último arquivo permanece (decisão 17) |
| **I3** Idempotência | Repetir `render` ou `write` substitui. Não duplica bloco |
| **I4** Auth / multi-tenant | N/A — arquivos locais do repo, por `slug` |
| **I5** PII | SI **a**. Sem scanner. Proibido colocar PII nas seções; a CLI não prova isso |
| **I6** Abuso / limites | Sem teto de bytes (decisão 21). O vazio e o espaço em branco saem 1 |
| **I7** Auditoria | A trilha é o git do `HANDOFF.md`, se o humano commitar. Sem `audit.jsonl`. A substituição apaga a versão anterior no working tree |
| **I8** Erro UX | Exit 1 com stderr nomeando a seção vazia, a fase desconhecida ou o path ausente. O agent não usa `\|\| true` nesses comandos. Não entra em `/validar` nem no evidence-gate |
| **I9** Ciclo de vida | Um handoff corrente por slug. Sem arquivo de histórico e sem expiração |
| **I10** Terceiros | N/A para API de modelo. Path de KB que mudou de lugar quebra o `render` com exit 1 (decisão 20) |

## Esboço de contrato

```text
context-builder.yaml                 # defaults por fase 0–4: kb, skills, tools
config/context_builder/              # load, render, write, CLI

.claude/projetos/{slug}/HANDOFF.md
.claude/projetos/{slug}/context-manifest.yaml
# espelho em .cursor/projetos/{slug}/ quando a pasta existir

HANDOFF.md (substituído a cada write):
  # HANDOFF — {fase} — {data}
  ## Decisões tomadas
  ## Pendências
  ## Arquivos alterados
  ## Próximo passo

context-manifest.yaml (substituído a cada render):
  fase, slug, task opcional
  kb: [paths existentes]
  skills: [paths existentes]
  tools: [nomes]
  sources: []  # na fase de implementar, o comando de prefetch

CLI:
  python -m config.context_builder render --slug {slug} --phase {0-4} [--task path]
  python -m config.context_builder write --slug {slug} --phase {0-4} \
    --decisoes "..." --pendencias "..." --arquivos "..." --proximo "..."

Call sites (instrução, espelho pela própria CLI):
  harness-define enter   → render
  harness-build enter    → render --task
  exit de fase SDD       → write + citar o path do HANDOFF
```

As listas concretas de cada fase ficam para o `harness-design` preencher no YAML. O grill fechou o mecanismo, não o catálogo.

## Critérios de sucesso mensuráveis

- **pytest** `tests/context_builder/`: `render` grava o manifesto do default da fase; `## Context` substitui as listas; path ausente sai 1 e não cria arquivo; fase desconhecida sai 1; `write` com seção vazia ou só espaço sai 1; `write` substitui o arquivo; segundo `write` não acumula; espelho nasce quando `.cursor/projetos/` existe; ausência dessa pasta sai 0; o pacote não importa `memory_gate`
- **Wiring:** define e build citam `render` no enter; os cinco agents de fase citam `write` no exit; a skill `context-handoff` cita só o `write`; a skill `handoff` segue gravando no temp
- **Install:** foundation copia contrato, pacote e skill; não há seed `context` em `.harness/`
- **Spec:** `docs/context-builder.md` nomeia write, select, compress e isolate como neste grill
- **ADR 007:** referencia o memory-gate e registra que a lista de tools não bloqueia o IDE

## Invariantes que se mantêm

- Um kernel, CLI sem LLM
- Memory-gate permanece a única escrita de memória
- Rules always-on permanecem always-on
- SI nível a, sem scanner novo
- Git hygiene: commit só com acordo; SDD fora do tronco
- §1.3: manifesto e handoff são arquivos locais; a lista de tools não esconde tool no IDE; a CLI não detecta PII

## Define (2026-10-11)

O `harness-define` releu `00-ideia.md`, `00b-codebase.md` e o grill. Duas perguntas novas (20 e 21). Pipeline, Medallion e AI-DEV-KIT não se aplicam.

| Gate | Resultado |
|---|---|
| Completude (passo 2) | Seis dimensões OK |
| Pipeline / Medallion / AI-DEV-KIT | N/A — tipo e, sem escopo de pipeline |
| Vault | N/A — sem key vault (SI a) |
| Lentes I1–I10 | Registradas. I6 e I10 fecharam nas decisões 21 e 20 |
| Git | Branch `feat/context-engineering` ≠ tronco. Fetch Azure segue falho; acordo `branch-local` de 2026-10-11 permanece. Working tree só com este slug, ainda sem commit |

## Judge define

- Status: **pulado (b)** em 2026-10-11 — sem `01b-judge.md`

## Próximo passo

Diga `harness-design` para gerar o PRD. O ADR 007 continua entregável citado da fase 0, agora com as decisões 1–21 fechadas. As listas concretas de KB por fase nascem no design.
