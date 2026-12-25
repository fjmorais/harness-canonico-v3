# Wiring do SDD e do ship

**Status:** done  
**Blocked by:** tasks/budget-gate/127-slug-trecho-ativo.md

## What to build

No enter, cada agent do mapa SDD grava o ponteiro do slug ativo. O Dev Loop não grava esse ponteiro. No ship, a instrução apaga o ponteiro e chama o fechamento do trecho, sem zerar o acumulado do slug.

## Acceptance criteria

- [x] Os agents das fases 0 a 4 do mapa SDD mandam gravar o ponteiro no enter — tested by: `tests/budget_gate/test_wiring.py::test_sdd_agents_write_active_slug`
- [x] O Dev Loop não grava o ponteiro — tested by: `tests/budget_gate/test_wiring.py::test_dev_loop_does_not_write_active_slug`
- [x] O ship apaga o ponteiro e fecha o trecho sem zerar o acumulado — tested by: `tests/budget_gate/test_wiring.py::test_ship_clears_pointer_and_closes_slice`

## Notes

Decisões 11, 12 e 14. Espelhar `.claude` e `.cursor` na mesma sessão em que o texto do agent mudar. O prompt do Dev Loop continua contando na sessão pelo hook; esta task só prova que aqueles agents não declaram slug.

Gate verde na 1ª tentativa. Revisor: aprovado com ressalvas; a ressalva do default sem teste foi coberta por `test_default_root_follows_cwd`. Evidence check verde (3 critérios). Commit pendente de acordo humano; entregas.jsonl não appendado (sem SHA).
