# ADR, cheatsheet e guia do canônico

**Status:** done  
**Blocked by:** tasks/memory-gate/104-seed-install-foundation.md, tasks/memory-gate/105-wiring-build-ship.md

## What to build

O loop fecha com ADR de um kernel só, cheatsheet de uma página e o guia do canônico descrevendo o que passou a existir. A cheatsheet diz que memória não é aceite, não é telemetria, não é deny de shell e não é scorecard, e que skill ou KB só nasce por promoção humana. O guia Claude e o espelho de agents ficam alinhados.

## Acceptance criteria

- [x] ADR 006 existe, com escopo de um kernel e os WON'T do PRD — tested by: `tests/memory_gate/test_docs.py::test_adr_006_records_scope_and_wonts`
- [x] A cheatsheet registra ortogonalidade e a promoção manual — tested by: `tests/memory_gate/test_docs.py::test_cheatsheet_orthogonality_and_procedural_rule`
- [x] O guia do canônico e o espelho citam o kernel — tested by: `tests/memory_gate/test_docs.py::test_context_guides_mention_memory_gate`

## Notes

ADR 006 está livre. O último aceito é o 005. Não reabrir decisões 1–8. Commit continua exigindo acordo humano.

Gate: verde na 1ª tentativa. Testes desta task: 3 passed.
Revisor: `aprovado`. Bloqueantes: 0. Ressalvas: 0.
`AGENTS.md` saiu de `sync_agents_from_claude.py --apply`, não de edição manual.
Evidence: `check` ok (critérios `adr-006`, `cheatsheet`, `context-guides`).
`evidencias_ref`: `.claude/projetos/memory-gate/evidencias/tasks/106.yaml`
Commit: pendente de acordo humano. Não appendar `metrics/entregas.jsonl` sem SHA real.
