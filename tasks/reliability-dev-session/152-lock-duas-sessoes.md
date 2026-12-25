# Lock de duas sessões

**Status:** done  
**Blocked by:** tasks/reliability-dev-session/148-contrato-check-pending.md

## What to build

Duas chamadas simultâneas da mesma chave disputam um lock só em volta do check e da gravação do pending. Uma fica pending. A outra, ao obter o lock, vê esse pending e devolve ask. O shell não segura o lock. Se o processo que segurou o lock morre, a sessão seguinte consegue ler o ledger.

## Acceptance criteria

- [x] Duas CLI simultâneas deixam uma pending e a outra em ask — tested by: `tests/reliability_gate/test_lock.py::test_second_session_sees_pending`
- [x] O texto do comando continua fora do ledger depois da corrida — tested by: `tests/reliability_gate/test_lock.py::test_race_omits_raw_command`

## Notes

Decisão 13. O lock é do sistema operacional e cai com o processo. Não há timeout de aplicação em volta do shell. O teste sobe dois processos da CLI.

Gate: verde na 2ª tentativa do pacote. Suíte `tests/reliability_gate`: 29 passed.

Revisor: aprovado com ressalvas, bloqueantes 0. Ressalva aceita: `committed`, `skip` e `rerun` gravam fora do lock. O contrato limita o lock a check + pending. Duas sessões de `check` ficam uma pending e a outra em ask.

Evidence check: verde, sem `--entregas`. Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não appendado.
