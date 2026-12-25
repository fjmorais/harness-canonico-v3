# Context Engineering

## Ideia

Ele quer evoluir o projeto harness v2 canônico. Há vários pontos de evolução: Orchestration, Context, Memory, Tools, Reliability, Evaluation, Cost, Governance.

Base: arquivos em `/DATALAKE/workspace/fabiano/agent-harness-canonico-v2/sketch/harness-evolution` (`plan.md`, `passo-a-passo.md`, `INVENTARIO-E-EVOLUCAO-HARNESS.md`, `README.md`).

O segundo ponto a evoluir é Context Engineering (anel Context). Ele confirmou: "Vamos atacar a Context Engineering (anel Context)?"

Problema: contexto estático (rules/KBs sempre carregados); sessões longas degradam.

Fases que ele declarou:

| Fase SDD | Entregáveis | Critério de sucesso |
|---|---|---|
| 0 — Ideia | ADR 007; depende de Loop 1 (prefetch memória) | ADR referencia memory-gate |
| 1 — Requisitos | Spec Context Builder; política de compaction | Documento com 4 estratégias: write/select/compress/isolate |
| 2 — Design | Template HANDOFF.md; skill context-handoff | Handoff entre fases SDD padronizado |
| 3 — Implementar | Context Builder em harness-build/harness-define | KB/tools montados por fase+task, não always-on |
| 4 — Encerrar | Guia HTML ou cheatsheet; update agents workflow | Agents citam handoff no exit de fase |

Não fazer neste loop: compaction automática via LLM em runtime (só spec + handoff manual primeiro).

### Problema

Contexto estático (rules/KBs sempre carregados); sessões longas degradam.

### Fases 0–4 (texto do usuário)

| Fase SDD | Entregáveis | Critério de sucesso |
|---|---|---|
| 0 — Ideia | ADR 007; depende de Loop 1 (prefetch memória) | ADR referencia memory-gate |
| 1 — Requisitos | Spec Context Builder; política de compaction | Documento com 4 estratégias: write/select/compress/isolate |
| 2 — Design | Template HANDOFF.md; skill context-handoff | Handoff entre fases SDD padronizado |
| 3 — Implementar | Context Builder em harness-build/harness-define | KB/tools montados por fase+task, não always-on |
| 4 — Encerrar | Guia HTML ou cheatsheet; update agents workflow | Agents citam handoff no exit de fase |

### Fora deste loop

Sem compaction automática via LLM em runtime. Neste loop entram só a spec e o handoff manual primeiro.

ADR 007 é o próximo entregável da fase 0, depois do grill. Não foi criado neste turno. O Context Builder, a skill `context-handoff` e o template `HANDOFF.md` não foram implementados.

## Alvo

Evolução do framework canônico (kernel de Context Engineering, anel Context), não produto-filho. CONTEXT_REBIND não se aplica.

## SI Assessment

Nível: a — Não; apenas dados abertos, sintéticos ou públicos.

Implicações:
- Harness mínimo de SI já presente em `rules/seguranca.md`. Sem `[AVISO_LGPD]` novo só por causa deste nível.

## Tipo de Projeto

e — Outro: evolução de framework (kernel no canônico, sem produto).

Stack prevista: o próprio canônico — spec do Context Builder, política de compaction (write/select/compress/isolate), template `HANDOFF.md` de projeto e skill `context-handoff`, com montagem de KB/tools por fase e task em `harness-build` e `harness-define`. Gates de pipeline, Medallion e AI-DEV-KIT não se aplicam.

## Dependência

Loop 1 memory-gate (prefetch) já shipado. A fase 0 exige que o ADR 007 referencie memory-gate. O ADR ainda não foi escrito.

## Git

- Branch: `feat/context-engineering` (criada no brainstorm; nome validado por `GitHygieneContract`).
- Base: SHA local atual de `master` no momento da criação — `cab6a89` (`cab6a89b389a4171f7192e78b9abf77e68bcb681`).
- Fetch Azure falhou (403 no sandbox; fora do sandbox, senha sem device). Humano aceitou branch local sem sync em 2026-10-11 (acordo explícito `branch-local`). Sem `git fetch` e sem `git pull --ff-only`. O remoto não está tratado como sincronizado.
- Tronco: nunca commitar SDD direto no `master`/`main`.

## Próximos passos

0. Repo já mapeado — ver `00b-codebase.md` antes do grill.
1. Rode `/grill-me` para aprofundar a ideia.
2. Ao terminar, use `harness-define` para estruturar os requisitos.
3. Depois: `harness-design` → PRD + harness-architect.
4. ADR 007 permanece o entregável citado da fase 0; criar só depois do grill, não neste arquivo.
