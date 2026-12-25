# Contrato, check ausente e pending

**Status:** done  
**Blocked by:** none

## What to build

O contrato do kernel nasce com versão, teto de bytes e limite de falhas de validação. Com o ledger vazio, o check de um shell que o freio classifica como destrutivo devolve execução. Na sequência, a gravação do pending acontece antes do shell e a linha guarda só hashes, identificador do pattern, status e timestamps. O texto do comando não aparece no arquivo nem no stdout.

## Acceptance criteria

- [x] O contrato default traz versão 1, teto 2097152 e limite 3 — tested by: `tests/reliability_gate/test_contract.py::test_default_contract_cap_and_failures`
- [x] Ledger vazio devolve exit 0 e ação de executar — tested by: `tests/reliability_gate/test_check_pending.py::test_absent_key_returns_run`
- [x] O pending gravado não contém o texto do comando — tested by: `tests/reliability_gate/test_check_pending.py::test_pending_omits_raw_command`

## Notes

Decisões 4, 5, 7, 9 e 10. A chave junta PROMPT, hash da linha da task, pattern e hash do comando com espaço colapsado. Comando fora de deny, pr ou ask não chama o ledger. SI nível a.

Gate: ruff do repositório verde. mypy do pacote e dos testes verde na 2ª tentativa (a 1ª CLI devolvia `io` porque `--command` sobrescrevia o verbo). `mypy .` segue vermelho pelo `consumer_stub` duplicado, pré-existente. `pytest --import-mode=importlib tests/reliability_gate`: 29 passed. Seis falhas em `tests/budget_gate/` vêm do diff alheio em `budget-gate.yaml`, não editado aqui. `uv` não está no PATH; o gate rodou com ruff, mypy e pytest do pyenv.

Revisor: aprovado com ressalvas, bloqueantes 0. Depois do parecer, encoding inválido passa a `reason: io`. Ressalva aceita: `committed`, `skip` e `rerun` gravam fora do lock, como o contrato (lock só em check + pending).

Evidence check: verde, sem `--entregas`. Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não appendado.
