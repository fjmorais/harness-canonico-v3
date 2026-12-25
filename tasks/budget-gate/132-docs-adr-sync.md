# Cheatsheet, ADR e guia

**Status:** done  
**Blocked by:** tasks/budget-gate/129-custo-delta-scorecard.md, tasks/budget-gate/130-wiring-sdd-ship.md, tasks/budget-gate/131-install-hooks-gitignore.md

## What to build

O loop fecha com a cheatsheet de uma página, o ADR do kernel e o guia do canônico descrevendo o que passou a existir. O ADR registra contador local, ortogonalidade e a lista do que ficou de fora. O guia Claude e o espelho de agents ficam alinhados.

## Acceptance criteria

- [x] A cheatsheet registra contador local, os dois ledgers e a ortogonalidade — tested by: `tests/budget_gate/test_docs.py::test_cheatsheet_local_counter_and_orthogonality`
- [x] O ADR 009 registra um kernel e os WON'T do loop — tested by: `tests/budget_gate/test_docs.py::test_adr_009_scope_and_wonts`
- [x] O guia do canônico e o espelho citam o kernel — tested by: `tests/budget_gate/test_docs.py::test_guides_mention_budget_gate`

## Notes

ADR 009 é o próximo depois do 008. Sem model routing, sem dólar por token, sem Dev Loop com slug, sem verbo reset, sem mutex, sem agent budget officer. `AGENTS.md` sai do sync a partir do `CLAUDE.md` quando o build editar o guia.

Gate: verde na 1ª tentativa (`ruff` no pacote, `mypy` em `config/budget_gate`, `pytest` de `tests/budget_gate` — 48 passed, incluindo os 3 de `test_docs.py`). Revisor: aprovado, sem bloqueantes e sem ressalvas. Evidence check: verde (3 critérios). Eval-gate `run` saiu 0. Eval-judge fail-soft: veredito `ressalvas` em `.claude/projetos/budget-gate/eval/judge.md` (espelho `.cursor`); não bloqueia a task. Commit pendente de acordo humano; entregas.jsonl não appendado (sem SHA).
