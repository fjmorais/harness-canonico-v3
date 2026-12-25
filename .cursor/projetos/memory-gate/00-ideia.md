# Memory Gate

## Ideia

eu quero evoluir o projeto harness v2 canonico, pois temos diversos pontos de evolucao que vai desde: Orchestration, Context, Memory, Tools, Reliability, Evaluation, Cost, Governance. Baseado nos arquivos que estão na pasta /DATALAKE/workspace/fabiano/agent-harness-canonico-v2/sketch/harness-evolution, o primeiro ponto a evoluir seria a memória. Problema: conhecimento morre na sessão; projetos multi-dia repetem erros.

Fase SDD | Entregáveis | Critério de sucesso
0 — Ideia | ADR 006; escopo: episodic + semantic mínimo | ADR aceita; escopo ≤ 1 kernel
1 — Requisitos | memory-gate.yaml; schema .harness/memory/ | Contrato versionado; camadas definidas
2 — Design | config/memory_gate/ (load, append, prefetch, extract) | Seed KEEP via install; orthogonality documentada
3 — Implementar | CLI prefetch | append | extract; hook pós-harness-ship | Testes pytest; lesson extraction em ship
4 — Encerrar | Cheatsheet; wiring harness-build/harness-ship | Re-install propaga; retrospectiva no canônico

Camadas mínimas:
working: janela atual (efêmera)
episodic: .harness/memory/sessions.jsonl
semantic: .harness/memory/MEMORY.md
procedural: candidatos a skill/KB (manual review)

Não fazer neste loop: embeddings, vector DB, sync cross-machine.

Vamos atacar a memory-gate?

### Problema

Conhecimento morre na sessão; projetos multi-dia repetem erros.

### Fases 0–4 (texto do usuário)

| Fase SDD | Entregáveis | Critério de sucesso |
|---|---|---|
| 0 — Ideia | ADR 006; escopo: episodic + semantic mínimo | ADR aceita; escopo ≤ 1 kernel |
| 1 — Requisitos | memory-gate.yaml; schema .harness/memory/ | Contrato versionado; camadas definidas |
| 2 — Design | config/memory_gate/ (load, append, prefetch, extract) | Seed KEEP via install; orthogonality documentada |
| 3 — Implementar | CLI prefetch \| append \| extract; hook pós-harness-ship | Testes pytest; lesson extraction em ship |
| 4 — Encerrar | Cheatsheet; wiring harness-build/harness-ship | Re-install propaga; retrospectiva no canônico |

### Camadas mínimas

| Camada | Onde vive |
|---|---|
| working | janela atual (efêmera) |
| episodic | `.harness/memory/sessions.jsonl` |
| semantic | `.harness/memory/MEMORY.md` |
| procedural | candidatos a skill/KB (manual review) |

Fora deste loop: embeddings, vector DB, sync cross-machine.

ADR 006 é o próximo entregável da fase 0, depois do grill. Não foi criado neste turno. O kernel não foi implementado.

## Alvo

Evolução do framework canônico (kernel `memory-gate`), não produto-filho. CONTEXT_REBIND não se aplica.

## SI Assessment

Nível: a — Não; apenas dados abertos, sintéticos ou públicos.

Implicações:
- Harness mínimo de SI já presente em `rules/seguranca.md`. Sem `[AVISO_LGPD]` novo só por causa deste nível.
- Texto de sessão não deve virar PII em log. Isso é invariante existente de SI, não expansão de escopo deste loop.

## Tipo de Projeto

e — Outro: evolução de framework (kernel memory-gate no canônico, sem produto).

Stack prevista: mesmo formato dos kernels já shipados — contrato YAML na raiz (`memory-gate.yaml`), pacote `config/memory_gate/` (load, append, prefetch, extract), CLI, seed KEEP via install foundation, testes pytest. Gates de pipeline, Medallion e AI-DEV-KIT não se aplicam.

## Git

- Branch: `feat/memory-gate` (criada no brainstorm; nome validado por `GitHygieneContract`).
- Base: SHA local atual de `master` no momento da criação — `4872207` (`4872207c14a3b6991d6df864f62f2df7a065cf8a`).
- Fetch Azure falhou (403/senha). Humano aceitou branch local sem sync em 2026-10-11 (acordo explícito `branch-local`). Sem `git fetch` e sem `git pull --ff-only`. O remoto não está tratado como sincronizado.
- Tronco: nunca commitar SDD direto no `master`/`main`.

## Próximos passos

0. Repo já mapeado — ver `00b-codebase.md` antes do grill.
1. Grill concluído — ver `01-grill.md` (decisões 1–8, 2026-10-11).
2. Define concluído — ver `01-grill.md` (judge do grill pulado, 2026-10-11).
3. PRD em `02-prd.md`. Harness Plan confirmado em `03-harness.md` (2026-10-11).
4. ADR 006 permanece o entregável citado da fase 0; criar só depois do grill, não neste arquivo.
