# Budget Gate
Slug: budget-gate
Iniciado em: 2026-10-11

## SI Assessment: Nível b

Sim — dados de usuários, sem PII direto (logs de acesso, métricas). Sem identificador direto em métricas e logs de sessão. Sem log de PII. Contadores locais (turns/minutos) não são billing nem secret. Harness mínimo de SI (`rules/seguranca.md`) continua valendo. Sem `[AVISO_LGPD]` (isso é nível c). Precedente: `.claude/projetos/eval-gate/STATUS.md` (nível b na série de evolução do canônico).

## Tipo: e — evolução de framework

Kernel budget-gate no canônico, sem produto. Sem gates de pipeline, Medallion ou AI-DEV-KIT.

## Git
- Branch: `feat/budget-gate` (criada no brainstorm; nome validado por `GitHygieneContract`)
- Base: `a76911e` (`a76911e87f18fd07f5e119f38d9f0af1514c95af`, `master` = `origin/master` em 2026-10-11)
- Fetch: 2026-10-11T21:37:36Z, fora do sandbox, depois de 403 do proxy no sandbox. `git pull --ff-only` já estava atualizado. `origin/HEAD` ausente; tronco = `master`.
- Tronco: nunca commitar SDD direto no master/main

## Fase atual: CONCLUÍDO — Projeto arquivado

## Acordos
- Adversarial judge (grill): **pulado** — sem `01b-judge.md`
- Adversarial judge (PRD): **pulado** — sem `02b-judge.md`

## Checklist
- [x] 0. Ideia + SI assessment (2026-10-11)
- [x] 1. Grill concluído (2026-10-11)
- [x] 2. PRD gerado (2026-10-11)
- [x] 3. Harness montado (/harness-architect) (2026-10-11)
- [x] 4. Tasks criadas (2026-10-11)
- [x] 5. Implementação concluída (2026-10-11)
- [x] 6. Ship / retrospectiva (2026-10-12)

## Resultado final

Kernel `budget-gate` no canônico: CLI `check|status` só leitura, sessão 15/90 e slug 80/480, hook fail open nos dois runtimes, eventos `budget_warning` e `budget_exhausted`, e `custo_estimado` opcional sem moeda. ADR 009. Commit `e6c0bf1`. `metrics/entregas.jsonl` tem as issues 126–132, cada uma com eval 9/9. Sem push. O fetch deste ship não autenticou no Azure DevOps; o `origin/master` em cache (`a76911e`) é ancestral do HEAD.
