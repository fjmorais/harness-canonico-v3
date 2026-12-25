# Skip, ask, rerun e skip humano

**Status:** done  
**Blocked by:** tasks/reliability-dev-session/148-contrato-check-pending.md

## What to build

Uma chave cuja última linha é committed faz o check pular o shell. Uma chave pending faz o check parar e perguntar, e o resume não escolhe o desfecho. O verbo de rerun acrescenta uma linha cleared sem truncar o arquivo, e o check seguinte volta a permitir execução. O verbo de skip humano acrescenta committed sem rodar o shell. Exit 0 do shell grava committed. Qualquer outro exit deixa a última linha pending.

## Acceptance criteria

- [x] Última linha committed devolve exit 0 e ação de pular — tested by: `tests/reliability_gate/test_transitions.py::test_committed_returns_skip`
- [x] Última linha pending devolve exit 2 e reason pending — tested by: `tests/reliability_gate/test_transitions.py::test_pending_returns_ask`
- [x] Rerun acrescenta cleared e o check seguinte devolve executar — tested by: `tests/reliability_gate/test_transitions.py::test_rerun_clears_then_run`
- [x] Skip humano grava committed sem exigir execução — tested by: `tests/reliability_gate/test_transitions.py::test_skip_marks_committed`
- [x] Registro depois de exit diferente de 0 permanece pending — tested by: `tests/reliability_gate/test_transitions.py::test_nonzero_stays_pending`

## Notes

Decisões 3, 8 e 10. hitl e afk param em ask. O resume não chama skip nem rerun. A última linha vale. committed na última linha vence um pending anterior.

Gate: mesma tentativa 2 do pacote (verde). Suíte `tests/reliability_gate`: 29 passed. O teste de exit diferente de zero não grava um segundo pending; a linha do check permanece pending. Colapso de espaço coberto em `test_collapsed_whitespace_is_same_key`.

Revisor: aprovado com ressalvas, bloqueantes 0. Ressalva aceita: gravação de `committed` fora do lock, conforme o contrato.

Evidence check: verde, sem `--entregas`. Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não appendado.
