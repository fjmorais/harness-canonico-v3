# Golden da rubrica infra

**Status:** done  
**Blocked by:** tasks/eval-gate/118-cli-run-report.md

## What to build

A rubrica infra passa a ter uma suíte congelada com as duas polaridades. O caso confronta espelho dos dois runtimes, entrada no mapa de install e coerência entre a flag de seed e o diretório de template. O mínimo é três casos.

## Acceptance criteria

- [x] Há pelo menos três casos infra, com um expect pass e um expect fail — tested by: `tests/eval_gate/test_golden_infra.py::test_infra_has_three_cases_and_both_polarities`
- [x] O caso pass exige espelho, entrada no mapa e seed coerente com o template — tested by: `tests/eval_gate/test_golden_infra.py::test_infra_pass_holds_three_assertions`
- [x] O caso fail que satisfaz todas as asserções faz o run sair 1 — tested by: `tests/eval_gate/test_golden_infra.py::test_infra_expected_fail_passing_all_is_divergence`
- [x] Rule do fixture usa `.md` num runtime e `.mdc` no outro — tested by: `tests/eval_gate/test_golden_infra.py::test_infra_mirror_maps_md_to_mdc`

## Notes

Decisões 5, 7 e 10. `seed: true` só com o diretório `from` presente no fragmento do fixture. Isso não cria seed para o próprio eval-gate.

- Casos: `pass-mirror`, `fail-rule-extension` (`.md` nos dois runtimes), `fail-seed-without-from`.
- Gate: `pytest -q` (suíte verde). tentativas_ate_verde: 1 depois dos fixtures. O teste falhou antes, diretório ausente.
- Revisor: aprovado. Bloqueantes 0. Ressalvas 0. Sem identificador direto. `seed: true` do caso pass aponta `templates/demo`.
- Evidence check da task 120 verde, sem `--entregas`.
- Commit pendente de acordo humano. `metrics/entregas.jsonl` não appendado (sem SHA).
