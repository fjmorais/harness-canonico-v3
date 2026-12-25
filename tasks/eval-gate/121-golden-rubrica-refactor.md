# Golden da rubrica refactor

**Status:** done  
**Blocked by:** tasks/eval-gate/118-cli-run-report.md

## What to build

A rubrica refactor passa a ter uma suíte congelada de uma árvore só. A superfície esperada (verbos, chaves públicas e node ids) está declarada no caso. As duas polaridades existem. O mínimo é três casos.

## Acceptance criteria

- [x] Há pelo menos três casos refactor, com um expect pass e um expect fail — tested by: `tests/eval_gate/test_golden_refactor.py::test_refactor_has_three_cases_and_both_polarities`
- [x] O caso pass compara a árvore com a surface declarada — tested by: `tests/eval_gate/test_golden_refactor.py::test_refactor_pass_matches_declared_surface`
- [x] O caso fail que coincide com a surface faz o run sair 1 — tested by: `tests/eval_gate/test_golden_refactor.py::test_refactor_expected_fail_matching_surface_is_divergence`
- [x] O caso não exige uma segunda árvore before — tested by: `tests/eval_gate/test_golden_refactor.py::test_refactor_case_is_single_tree`

## Notes

Decisão 6. Sem par before/after.

- Casos: `pass-surface`, `fail-extra-verb`, `fail-nodeid`. Uma árvore, `surface` no caso.
- `tests/conftest.py` ignora `tests/eval_golden` na coleta do pytest, para o `test_*.py` do fixture não colidir com a suíte. O `run` continua lendo esses arquivos.
- Gate: `ruff` + `mypy` + `pytest -q` (601 passed). tentativas_ate_verde: 1 na suíte inteira, depois do ignore. A coleta direta de `tests/eval_golden` tinha colidido antes do ignore.
- Revisor: aprovado. Bloqueantes 0. Ressalvas 0.
- Evidence check da task 121 verde, sem `--entregas`.
- Commit pendente de acordo humano. `metrics/entregas.jsonl` não appendado (sem SHA).
