# Golden da rubrica DE

**Status:** done  
**Blocked by:** tasks/eval-gate/118-cli-run-report.md

## What to build

A rubrica DE passa a ter uma suíte congelada, sintética, com as duas polaridades. Um caso que deve passar exige as três asserções. Um caso que deve falhar diverge se todas passam. O mínimo é três casos.

## Acceptance criteria

- [x] Há pelo menos três casos DE, com um expect pass e um expect fail — tested by: `tests/eval_gate/test_golden_de.py::test_de_has_three_cases_and_both_polarities`
- [x] O caso pass recusa SDK live, literal de segredo e rule id ausente — tested by: `tests/eval_gate/test_golden_de.py::test_de_pass_holds_three_assertions`
- [x] O caso fail que satisfaz todas as asserções faz o run sair 1 — tested by: `tests/eval_gate/test_golden_de.py::test_de_expected_fail_passing_all_is_divergence`
- [x] O fixture não contém identificador direto — tested by: `tests/eval_gate/test_golden_de.py::test_de_fixtures_have_no_direct_identifier`

## Notes

Decisões 4, 7, 9 e 10. Import live cobre `databricks`, `oci` e `azure`. Rule id no formato `DE-A001`, chave no YAML da norma do fixture. Caso ilegível falha a asserção (lente 6).

- Casos: `pass-clean`, `fail-live-sdk`, `fail-secret`. O teste extra `test_de_unreadable_file_breaks_pass_case` cobre a lente 6.
- Gate: `pytest -q` da suíte. tentativas_ate_verde: 1 depois dos fixtures (o teste falhou antes, suíte ausente).
- Revisor: aprovado. Bloqueantes 0. Ressalvas 0. Fixtures sintéticos, sem identificador direto. Literal de segredo só no caso `expect: fail`.
- Evidence check da task 119 verde, sem `--entregas`.
- Commit pendente de acordo humano. `metrics/entregas.jsonl` não appendado (sem SHA).
