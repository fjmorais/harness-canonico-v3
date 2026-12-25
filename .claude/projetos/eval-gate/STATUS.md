# Eval Gate
Slug: eval-gate
Iniciado em: 2026-10-11

## SI Assessment: Nível b

Sim — dados de usuários, sem PII direto (logs de acesso, métricas). Sem identificador direto em métricas e logs de sessão. Sem log de PII. Harness mínimo de SI (`rules/seguranca.md`) continua valendo. Sem `[AVISO_LGPD]` (isso é nível c).

## Tipo: e — evolução de framework

Kernel eval-gate no canônico, sem produto. Sem gates de pipeline, Medallion ou AI-DEV-KIT.

## Git
- Branch: `feat/eval-gate` (criada no brainstorm; nome validado por `GitHygieneContract`)
- Base: `0a8d7b3` (`0a8d7b3aead82256b819483a3cc55631546bdb75`, `master` = `origin/master` em 2026-10-11)
- Fetch: 2026-10-11, fora do sandbox, `feat/eval-gate` = `origin/master` em `0a8d7b3`. O sandbox sozinho devolve 403 do proxy.
- Tronco: nunca commitar SDD direto no master/main

## Fase atual: CONCLUÍDO — Projeto arquivado

## Checklist
- [x] 0. Ideia + SI assessment (2026-10-11)
- [x] 1. Grill concluído (2026-10-11)
- [x] 2. PRD gerado (2026-10-11)
- [x] 3. Harness montado (/harness-architect) (2026-10-11)
- [x] 4. Tasks criadas (2026-10-11)
- [x] 5. Implementação concluída (2026-10-11)
- [x] 6. Ship / retrospectiva (2026-10-11)

## Resultado final

Kernel `eval-gate` no canônico: CLI `run|report` com pino `expect`, três rubricas golden, judge fail-soft e fração `eval.matched`/`eval.total` no close. ADR 008. Commit `5c20642`. `metrics/entregas.jsonl` tem as issues 117–125, cada uma com eval 9/9. Sem push.
