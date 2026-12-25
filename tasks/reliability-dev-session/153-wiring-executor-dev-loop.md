# Wiring do executor e do Dev Loop

**Status:** done  
**Blocked by:** tasks/reliability-dev-session/149-skip-ask-rerun.md, tasks/reliability-dev-session/150-breaker-reset.md

## What to build

O executor do Dev Loop, nos dois runtimes, passa a consultar a CLI antes de um shell que o freio classifica como deny, pr ou ask, grava pending só quando o shell vai rodar, grava committed só no exit 0, e para em ask tanto no modo com humano quanto no modo autônomo. O resultado de cada validação da task entra no contador do breaker. O guia do Dev Loop passa a descrever o resume com ledger e breaker. O contador antigo de ausência de progresso permanece no guia como outro mecanismo.

## Acceptance criteria

- [x] Os dois agents do executor citam a CLI e a parada em ask nos dois modos — tested by: `tests/reliability_gate/test_wiring.py::test_executor_calls_cli_and_stops_on_ask`
- [x] O guia do Dev Loop descreve ledger, breaker de validação e o resume que não escolhe sozinho — tested by: `tests/reliability_gate/test_wiring.py::test_dev_loop_doc_resume_and_breaker`
- [x] O guia mantém o contador de ausência de progresso distinto do breaker de validação — tested by: `tests/reliability_gate/test_wiring.py::test_progress_breaker_stays_distinct`

## Notes

Decisões 2, 8 e 10. Sem hook novo. O freio de shell não é chamado de dentro deste kernel. Espelho dos agents na mesma sessão. Sem command novo.

Gate: verde na 2ª tentativa do pacote. Suíte `tests/reliability_gate`: 29 passed.

Revisor: aprovado com ressalvas, bloqueantes 0.

Evidence check: verde, sem `--entregas`. Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não appendado.
