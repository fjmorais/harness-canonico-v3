# Breaker de validação

**Status:** done  
**Blocked by:** tasks/reliability-dev-session/148-contrato-check-pending.md

## What to build

Três falhas consecutivas de validação na mesma task abrem o breaker e o check para com reason breaker. Uma passagem na mesma task zera o contador e fecha o breaker. O verbo de reset fecha um breaker aberto. Ler o ledger de novo, como um resume, não zera o contador sozinho. O contador de ausência de progresso que o executor já tem permanece outro mecanismo.

## Acceptance criteria

- [x] A terceira falha consecutiva devolve exit 2 e reason breaker — tested by: `tests/reliability_gate/test_breaker.py::test_third_failure_opens`
- [x] Uma passagem zera o contador e o check volta a executar — tested by: `tests/reliability_gate/test_breaker.py::test_pass_resets_counter`
- [x] Reset fecha o breaker aberto — tested by: `tests/reliability_gate/test_breaker.py::test_reset_closes`
- [x] Uma segunda leitura não zera o breaker aberto — tested by: `tests/reliability_gate/test_breaker.py::test_reread_does_not_reset`

## Notes

Decisões 6 e 8. O limite default é 3, lido do contrato. O registro do breaker não recebe o texto do comando. Este contador não substitui o circuit breaker de ausência de progresso do executor.

Gate: verde na 2ª tentativa do pacote. Suíte `tests/reliability_gate`: 29 passed.

Revisor: aprovado com ressalvas, bloqueantes 0.

Evidence check: verde, sem `--entregas`. Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não appendado.
