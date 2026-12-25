# Context Engineering — Decisões de Harness

Slug: `context-engineering`  
Branch: `feat/context-engineering`  
Data: 2026-10-11  
PRD: `02-prd.md`  
Judge: grill (b) + PRD (b) pulados — sem `01b-judge.md` / `02b-judge.md`  
Plano confirmado pelo humano em 2026-10-11.

> Este ship evolui o canônico (framework). Não cria `.claude/` de produto-filho.
> CONTEXT_REBIND não se aplica. Implementação fica para `/to-tasks` → `harness-build`.

## Invariantes (sempre valem)

- Um kernel, uma autoridade. Contexto não se funde com memory-gate, evidence-gate, fluxo-events, agent-policies nem `metrics/entregas.jsonl`
- SI **a**. Sem scanner de PII. A CLI não prova ausência de PII nas seções
- CLI determinística, sem LLM
- `render` grava o manifesto. `write` grava o handoff. Os dois substituem. Nenhum acumula
- Prefetch do memory-gate é uma linha no manifesto da fase 3. Este pacote não importa `memory_gate`
- `render` no enter de define (fase 1) e build (fase 3, com task). `write` no exit de brainstorm, define, design, build e ship
- Sem `|| true` nesses dois comandos. Sem hook de IDE. Sem Dev Loop. Sem agent “context officer”
- Rules always-on permanecem always-on e fora do manifesto
- Lista de tools orienta o agent e não bloqueia tool no IDE
- KB de domínio não entra no default instalado. Entra na seção `## Context` da task
- Chave presente nessa seção substitui a lista. Chave ausente mantém o default da fase
- Install foundation, sem seed. Espelho `.claude/` ↔ `.cursor/` feito pela CLI quando a pasta `.cursor/projetos/` existe
- Commit e push só com acordo explícito
- §1.3: path ausente faz o render sair 1; a lista de tools não esconde tool; fetch Azure deste SDD não foi sincronizado

## Naming fechado no architect

| Item | Escolha | Motivo |
|---|---|---|
| CLI | `python -m config.context_builder render\|write` | PRD e grill, decisão 12 |
| Contrato | `context-builder.yaml` na raiz | Fonte única versionada |
| Pacote | `config/context_builder/` com `load`, `render`, `write` | Duas operações públicas |
| Handoff | `.claude/projetos/{slug}/HANDOFF.md` | Decisão 2. Espelho em `.cursor/` se a pasta existir |
| Manifesto | `.claude/projetos/{slug}/context-manifest.yaml` | Decisão 5 |
| Skill | `.claude/skills/context-handoff/SKILL.md` | Só roteia o write. Espelho em `.cursor/skills/` |
| Spec | `docs/context-builder.md` | Quatro estratégias: write, select, compress, isolate |
| Cheatsheet | `docs/context-builder-cheatsheet.md` | Uma página na fase 4 |
| ADR | `docs/adr/007-kernel-context-builder.md` | 007 livre; último aceito é o 006 |
| Testes | `tests/context_builder/` | Costura na CLI, prior art memory-gate e evidence-gate |

## Catálogo que o contrato carrega

| Fase | KB | Skills | Tools | Fonte |
|---|---|---|---|---|
| 0 | nenhuma | nenhuma | Read, Write, Edit, Bash, AskUserQuestion, Task | nenhuma |
| 1 | nenhuma | `.claude/skills/grill-me/SKILL.md` | Read, Write, Edit, Bash, AskUserQuestion | nenhuma |
| 2 | nenhuma | to-prd, harness-architect, new-adr (`SKILL.md` de cada uma) | Read, Write, Edit, Bash, AskUserQuestion | nenhuma |
| 3 | `.claude/kb/testing/index.md` | `.claude/skills/gen-tests/SKILL.md` | Read, Write, Edit, Bash, TodoWrite | `python -m config.memory_gate prefetch --slug {slug}` |
| 4 | nenhuma | sync-context e context-handoff (`SKILL.md`) | Read, Write, Edit, Bash | nenhuma |

A task da skill `context-handoff` vem antes do teste que executa `render --phase 4` no repo real. Até o arquivo existir, esse render sai 1.

## Mapa decisão → artefato → pilar

| Decisão | Artefato | Pilar | Quem lê |
|---|---|---|---|
| Defaults por fase e merge por chave | `context-builder.yaml` | estado | loader + testes |
| Engine load/render/write | `config/context_builder/` | estado | CLI |
| CLI sem LLM | `python -m config.context_builder` | ferramentas | define, build, exits de fase |
| Manifesto no enter | instrução em `harness-define` e `harness-build` | execução | esses agents |
| Handoff no exit | instrução nos cinco agents de fase | execução | brainstorm, define, design, build, ship |
| Roteiro do write | skill `context-handoff` | ferramentas | agent no exit |
| Foundation sem seed | `stack_map` foundation | ferramentas | `/install-harness` |
| Quatro estratégias | `docs/context-builder.md` | estado | humano + próximo agente |
| Ortogonalidade e limite das tools | `docs/context-builder-cheatsheet.md` | estado | humano + próximo agente |
| ADR 007 | `docs/adr/007-kernel-context-builder.md` | estado | humano + agent |
| Pytest do comportamento externo | `tests/context_builder/` | validação | `/validar` |
| Contagem no guia do canônico | `CLAUDE.md` / `AGENTS.md` no ship | estado | próximo agente |

## O que foi gerado pelo /harness-architect

Nenhum arquivo de kernel. Este documento é o contrato do plano. Código, YAML, skill, spec, cheatsheet, ADR e o texto novo nos agents ficam para o `harness-build`, depois de `/to-tasks`.

### Agentes criados

Nenhum. O mapa de escalação já cobre define, build e os exits de fase. Um agent de contexto repetiria a CLI.

### Agents a estender no build

- `harness-define`: `render --phase 1` no enter; `write` no exit; citar o path do handoff
- `harness-build`: `render --phase 3 --task` no enter; `write` no exit; citar o path
- `harness-brainstorm`, `harness-design`, `harness-ship`: `write` no exit e citação do path
- Espelho `.cursor/agents/workflow/` na mesma sessão
- `install-harness`: entrada foundation com o contrato, o pacote e a skill. Sem seed

### Rules criadas/adaptadas

Nenhuma. Segurança, git hygiene e definição de pronto continuam always-on.

### KBs criados

Nenhum. O default da fase 3 aponta o index de testing que já existe. Domínio novo não nasce neste loop.

### Skills criadas

Nenhuma agora. O build cria `context-handoff`, só com o roteiro do write.

### Settings.json — ajustes específicos do projeto

Nenhum. Sem hook de IDE. `settings.json` e `hooks.json` não mudam por causa deste kernel.

## Decisões contestáveis (ver docs/adr/ para detalhes)

- Default sem KB de domínio: o install não pode devolver os 21 domínios. O index de testing é o único KB de fase, porque implementar testa.
- Merge por chave na seção `## Context`: a task acrescenta KB sem apagar as tools da fase.
- Lista de tools não bloqueia o IDE. O ADR 007 registra esse limite.

## O que NÃO entra agora (e por quê)

- Código do kernel, contrato YAML e testes: isso é `/to-tasks` e `harness-build`
- Compaction por LLM: o handoff manual é o compress deste loop
- Tool registry e MCP on-demand: Loop 6
- Dev Loop e `PROGRESS.md`: isolate já separou
- Seed em `.harness/`: não há store global
- Agent, rule, KB ou hook novos: o mínimo que cobre o PRD
- Rebind de `CLAUDE.md` para produto-filho: o alvo é o canônico

## Próximo passo

Rode `/to-tasks` para fatiar o PRD em tasks locais (`tasks/context-engineering/`). Depois diga `harness-build` para implementar. `/to-issues` não se aplica: o `CLAUDE.md` não declara issue tracker.
