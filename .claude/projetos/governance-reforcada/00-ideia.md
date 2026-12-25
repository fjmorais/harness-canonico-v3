# Governance Reforçada

## Ideia

Quero evoluir o projeto harness v2 canônico, pois temos diversos pontos de evolução que vão desde:

- Orchestration
- Context
- Memory
- Tools
- Reliability
- Evaluation
- Cost
- Governance

Baseado nos arquivos que estão na pasta `/DATALAKE/workspace/fabiano/agent-harness-canonico-v2/sketch/harness-evolution`, o quarto ponto a evoluir seria Governance reforçada (anel Governance) — P1. Loop 5.

O usuário confirmou atacar este anel: "Vamos atacar o Governance reforçada (anel Governance) — P1?"

Problema: §1.3 — gates locais contornáveis.

| Fase SDD | Entregáveis | Critério de sucesso |
|---|---|---|
| 0 — Ideia | ADR 010; matriz propose/apply por risco | Tabela: auto / ask / PR / deny |
| 1 — Requisitos | Expandir `agent-policies.yaml`; doc branch protection | Novas famílias (Airflow prod, writes UC) |
| 2 — Design | Playbook Azure DevOps/GitHub Edit policies | Passo a passo fora do código |
| 3 — Implementar | PII/LGPD scan skill; audit trail unificado | evidence + fluxo + entregas correlacionados |
| 4 — Encerrar | Update `seguranca.md`; guia `06-seguranca.html` | §1.3 atualizado com o que ficou server-side |

Não fazer neste loop: tag `prod-*` (já marcada Fase 2 git hygiene).

Fonte: `sketch/harness-evolution/plan.md` (Loop 5), `INVENTARIO-E-EVOLUCAO-HARNESS.md` §6.7, `passo-a-passo.md` (seção Governance). O disco vence se divergir do sketch. O mapa do que o código prova hoje está em `00b-codebase.md`.

### Problema

§1.3 — gates locais contornáveis. Sem Edit policies / branch protection, nada impede de fato; `--no-verify` e clone sem hooks contornam; `HARNESS_ALLOW_DESTRUCTIVE` existe.

### Fora deste loop

Tag `prod-*` (Fase 2 do git hygiene). Não criar essa tag neste SDD.

ADR 010 é o entregável citado da fase 0, junto com a matriz auto / ask / PR / deny. Criar o ADR só depois do grill, não neste arquivo. O kernel não foi expandido neste turno.

## Alvo

Evolução do anel Governance no canônico (Agent Harness v2), em cima do kernel `agent-policies`. Não é produto-filho. CONTEXT_REBIND não se aplica. `CLAUDE.md` e `AGENTS.md` não foram reescritos neste turno.

## SI Assessment

Nível: a — Não; apenas dados abertos, sintéticos ou públicos.

Declaração humana em 2026-10-12.

Implicações:
- Harness mínimo de SI já presente em `rules/seguranca.md` continua valendo.
- Sem `[AVISO_LGPD]` neste nível. Esse aviso é do nível c.
- Sem `rules/pii.md` neste canônico por causa deste assessment.
- A skill de scan PII/LGPD pedida na fase 3 é capacidade do framework para projetos-filhos. Ela não reclassifica este SDD como nível c.

## Tipo de Projeto

e — Outro: evolução de framework no canônico, sem produto.

O pedido descreve evolução do harness, não aplicação, pipeline nem dashboard. Gates de pipeline, Medallion e AI-DEV-KIT não se aplicam.

Stack prevista: expandir o contrato `agent-policies.yaml` (hoje só `deny|ask`) com matriz auto / ask / PR / deny; novas famílias (Airflow prod, writes UC); playbook de Edit policies Azure DevOps/GitHub fora do código; skill de scan PII/LGPD; correlação evidence-gate + fluxo-events + `metrics/entregas.jsonl`; atualizar `seguranca.md` e `docs/guia/06-seguranca.html` com o que ficar server-side.

## Loops anteriores (disco)

Loop 5 expande `agent-policies` e é independente dos kernels de memória, contexto, eval e budget. O sketch ainda marca os Loops 1–3 como foco e o 4 como "só documentado". No disco, os quatro já estão shipados:

- Loop 1 `memory-gate`: `.claude/projetos/memory-gate/STATUS.md` está `CONCLUÍDO — Projeto arquivado`.
- Loop 2 `context-engineering`: `.claude/projetos/context-engineering/STATUS.md` está `CONCLUÍDO — Projeto arquivado` (kernel `context-builder`).
- Loop 3 `eval-gate`: `.claude/projetos/eval-gate/STATUS.md` está `CONCLUÍDO — Projeto arquivado`.
- Loop 4 `budget-gate`: `.claude/projetos/budget-gate/STATUS.md` está `CONCLUÍDO — Projeto arquivado`. ADR 009. O próximo número livre em `docs/adr/` é 010.

## Git

- Branch: `feat/governance-reforcada` (criada no brainstorm com acordo explícito; nome validado por `GitHygieneContract` contra `git-hygiene.yaml`).
- Base: SHA de `master` no momento da criação — `df15730` (`df15730fcbd51008da90df7a16c0baaedb5848df`). `git pull --ff-only origin master` ficou "Already up to date". `refs/remotes/origin/HEAD` não é symbolic ref neste clone; o tronco usado foi `master` (tracking `origin/master`).
- Fetch: o sandbox devolveu 403 do proxy; fora do sandbox o `git fetch origin` concluiu em 2026-10-12. `master` local estava igual a `origin/master`.
- Working tree: `.claude/projetos/alpha/` (não rastreado) ficou de fora por acordo. Não entra neste fluxo.
- Tronco: nunca commitar SDD direto no `master`/`main`.
- Título de PR sugerido (não aberto): `feat(governance-reforcada): matriz de risco e controle server-side`.

## Próximos passos

0. Repo já mapeado — ver `00b-codebase.md` antes do grill.
1. Rode `/grill-me` para aprofundar a ideia.
2. Ao terminar, use `harness-define` para estruturar os requisitos.
3. Depois: `harness-design` → PRD + harness-architect.
4. ADR 010 permanece o entregável citado da fase 0; criar só depois do grill, não neste arquivo.
