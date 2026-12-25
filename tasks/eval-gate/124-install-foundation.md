# Install foundation sem seed

**Status:** done  
**Blocked by:** tasks/eval-gate/117-contrato-yaml-loader.md, tasks/eval-gate/122-judge-wiring-build.md

## What to build

O install da foundation copia o contrato e o agent de judge. O pacote entra porque o diretório de config já é copiado. Não há seed. Os casos golden não vão para o projeto filho.

## Acceptance criteria

- [x] A foundation lista o contrato e o agent — tested by: `tests/eval_gate/test_install.py::test_foundation_copies_contract_and_judge`
- [x] Não há seed true para este kernel — tested by: `tests/eval_gate/test_install.py::test_eval_gate_has_no_seed`
- [x] Os casos golden não entram no mapa de install — tested by: `tests/eval_gate/test_install.py::test_golden_cases_stay_on_canonical`

## Notes

Decisão 13. Sem diretório `.harness` deste kernel.

- Gate: `pytest -q tests/eval_gate` (36 passed) e `mypy config/eval_gate` sem issues. tentativas_ate_verde: 1.
- Revisor: aprovado. Bloqueantes 0. Ressalvas 0. Foundation copia o YAML e o agent; não há `seed: true` nem `tests/eval_golden` no mapa.
- Evidence check da task 124 verde, sem `--entregas`.
- Commit pendente de acordo humano. `metrics/entregas.jsonl` não appendado (sem SHA).
