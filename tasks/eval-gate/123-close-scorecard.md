# Close e fração no scorecard

**Status:** done  
**Blocked by:** tasks/eval-gate/118-cli-run-report.md

## What to build

O fechamento da entrega grava os dois inteiros da contagem na linha. O scorecard mostra a fração quando o par existe e declara ausência de dado quando a linha antiga não o tem. O check de aceite continua verde sem esse campo. A coleta do manifesto não dispara o eval.

## Acceptance criteria

- [x] O close grava eval.matched e eval.total inteiros — tested by: `tests/eval_gate/test_close.py::test_close_writes_eval_counts`
- [x] O scorecard mostra a fração quando o par existe — tested by: `tests/eval_gate/test_close.py::test_scorecard_shows_eval_fraction`
- [x] Linha antiga sem o par permanece válida para o check — tested by: `tests/eval_gate/test_close.py::test_evidence_check_ignores_missing_eval`
- [x] O collect não executa o eval — tested by: `tests/eval_gate/test_close.py::test_collect_does_not_run_eval`

## Notes

Decisão 16. A fração é calculada na leitura. A linha guarda inteiros, não float. Evidencias_ref continua obrigatório no schema já existente; o par de eval é aditivo.

- Gate: `pytest -q` (609 passed). tentativas_ate_verde: 1. O teste do close falhou antes (módulo ausente). Os critérios de check e collect são trava de regressão: já eram verdade no kernel e continuam verdes com o campo aditivo.
- Revisor: aprovado. Bloqueantes 0. Ressalvas 0. Float rejeitado em runtime. `collect.py` não referencia `eval_gate`.
- Evidence check da task 123 verde, sem `--entregas`.
- Commit pendente de acordo humano. `metrics/entregas.jsonl` não appendado (sem SHA).
