# Memory Gate — Decisões de Harness

Slug: `memory-gate`  
Branch: `feat/memory-gate`  
Data: 2026-10-11  
PRD: `02-prd.md`  
Judge: define (b) + PRD (b) pulados — sem `01b-judge.md` / `02b-judge.md`  
Plano confirmado pelo humano em 2026-10-11.

> Este ship evolui o canônico (framework). Não cria `.claude/` de produto-filho.
> CONTEXT_REBIND não se aplica. Implementação fica para `/to-tasks` → `harness-build`.

## Invariantes (sempre valem)

- Um kernel, uma autoridade. Memória não se funde com evidence-gate, fluxo-events, agent-policies nem `metrics/entregas.jsonl`
- SI **a**. Sem scanner de PII. A CLI não prova ausência de PII nos bullets
- CLI determinística, sem LLM
- `append` é a única escrita de `sessions.jsonl`. `extract` chama `append` e acrescenta o bloco no `MEMORY.md`
- `harness-build` neste loop só faz prefetch. `harness-ship` faz extract. Fail-soft
- Sem hook de IDE. Sem Dev Loop. Sem agent “memory officer”
- Store versionado no git do repo. JSONL com teto 2 MiB e keep-tail. `MEMORY.md` não rotaciona sozinho
- Install foundation, seed KEEP. Re-install não apaga a memória do filho
- Espelho `.claude/` ↔ `.cursor/` na mesma sessão em que o build editar agents
- Commit e push só com acordo explícito
- §1.3: segundo extract repete a lição; fetch Azure deste SDD não foi sincronizado

## Naming fechado no architect

| Item | Escolha | Motivo |
|---|---|---|
| CLI | `python -m config.memory_gate prefetch\|append\|extract` | Mesmo padrão dos outros kernels |
| Contrato | `memory-gate.yaml` na raiz | Fonte única versionada |
| Pacote | `config/memory_gate/` com `load`, `append`, `prefetch`, `extract` | PRD e grill |
| Store | `.harness/memory/sessions.jsonl` e `.harness/memory/MEMORY.md` | Decisões 1 e 8 |
| Seed | `config/memory_gate/templates/memory/` → `.harness/memory/` (`seed: true` KEEP) | Como policies, evidence e fluxo |
| Docs | `docs/memory-gate-cheatsheet.md` | Uma página + ortogonalidade + regra procedural |
| ADR | `docs/adr/006-kernel-memory-gate.md` | 006 livre; último aceito é o 005 |
| Testes | `tests/memory_gate/` | Costura na CLI, prior art evidence e fluxo |

## Mapa decisão → artefato → pilar

| Decisão | Artefato | Pilar | Quem lê |
|---|---|---|---|
| Contrato do store, teto e prefetch | `memory-gate.yaml` | estado | loader + testes |
| Engine load/append/prefetch/extract | `config/memory_gate/` | estado | CLI |
| CLI sem LLM | `python -m config.memory_gate` | ferramentas | build, ship, maintainer |
| Prefetch no enter | instrução em `harness-build` (espelho `.cursor/`) | execução | agent de build |
| Extract no fechamento | instrução em `harness-ship` (espelho `.cursor/`) | execução | agent de ship |
| Seed KEEP | template → `.harness/memory/` | ferramentas | install-harness |
| Foundation always-on | `stack_map` foundation | ferramentas | `/install-harness` |
| Ortogonalidade e promoção manual a skill/KB | `docs/memory-gate-cheatsheet.md` | estado | humano + próximo agente |
| ADR 006 | `docs/adr/006-kernel-memory-gate.md` | estado | humano + agent |
| Pytest do comportamento externo | `tests/memory_gate/` | validação | `/validar` |
| Contagem no guia do canônico | `CLAUDE.md` / `AGENTS.md` no ship | estado | próximo agente |

## O que o architect NÃO gera agora

Código, contrato YAML, seed, cheatsheet, ADR e o texto novo dentro de `harness-build` / `harness-ship` ficam para o `harness-build`, depois de `/to-tasks`. Este arquivo é o contrato do plano.

### Agentes criados

Nenhum. O mapa de escalação já cobre build e ship. Um agent de memória repetiria a CLI.

### Agents a estender no build

- `harness-build`: prefetch no enter, fail-soft, `--slug`
- `harness-ship`: extract no fechamento, fail-soft, três bullets redigidos pelo agent
- Espelho `.cursor/agents/workflow/` na mesma sessão
- `install-harness`: entrada foundation com seed KEEP. Sem skill nova

### Rules

Nenhuma rule nova. A cheatsheet carrega a ortogonalidade e a regra procedural.

### KBs

Nenhum KB novo.

### Skills

Nenhuma skill nova.

### Settings / hooks

Nenhum hook de IDE. `settings.json` e `hooks.json` não mudam por causa deste kernel.

## O que não entra neste loop

- Embeddings, vector DB, sync entre máquinas
- LLM na CLI
- Dev Loop e `PROGRESS.md`
- Arquivo de candidatos e skill nascendo sozinha
- Scanner de PII, idempotência, commit automático
- Rebind de `CLAUDE.md` para produto-filho

## Próximo passo

Rode `/to-tasks` para fatiar o PRD em tasks locais (`tasks/memory-gate/`). Depois diga `harness-build` para implementar. `/to-issues` não se aplica: o `CLAUDE.md` não declara issue tracker.
