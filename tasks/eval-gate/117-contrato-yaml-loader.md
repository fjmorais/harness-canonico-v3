# Contrato das três rubricas

**Status:** done  
**Blocked by:** none

## What to build

O contrato do kernel carrega as três rubricas e a lista fechada de asserções de cada uma. O loader recusa asserção desconhecida e rubrica desconhecida. Ainda não executa caso nem grava veredito.

## Acceptance criteria

- [x] O contrato carrega as rubricas DE, infra e refactor — tested by: `tests/eval_gate/test_contract.py::test_contract_loads_three_rubrics`
- [x] DE declara import live, literal de segredo e rule id na norma — tested by: `tests/eval_gate/test_contract.py::test_de_assertion_ids`
- [x] Infra declara espelho, entrada de install e coerência de seed — tested by: `tests/eval_gate/test_contract.py::test_infra_assertion_ids`
- [x] Refactor declara verbos de CLI, chaves públicas e node ids, com superfície no caso — tested by: `tests/eval_gate/test_contract.py::test_refactor_assertion_ids_and_surface`
- [x] Asserção ou rubrica desconhecida recusa o contrato — tested by: `tests/eval_gate/test_contract.py::test_unknown_assertion_rejected`

## Notes

Decisões 4–8 e 13 do grill. Não reabrir. O próprio kernel não declara seed; a asserção de seed vale para o fixture, não para o install deste loop. SI nível b.

- Fetch 2026-10-11 fora do sandbox: `feat/eval-gate` = `origin/master` em `0a8d7b3`. Sem pull.
- Gate: `ruff check` + `mypy` + `pytest -q` (584 passed na suíte, depois do `__init__.py` do pacote de teste). `uv` ausente no PATH. tentativas_ate_verde: 2 (a primeira coleta colidiu `test_contract` com `tests/memory_gate` porque o diretório novo não era pacote).
- Revisor: aprovado. Bloqueantes 0. Ressalvas 0. SI sem PII/secret. Teste falhou antes da implementação (módulo ausente).
- Evidence check da task 117 verde, sem `--entregas`.
- Commit pendente de acordo humano. `metrics/entregas.jsonl` não appendado (sem SHA).
