# Teto e falha de I/O

**Status:** done  
**Blocked by:** tasks/reliability-dev-session/148-contrato-check-pending.md

## What to build

Se o próximo pending faria o ledger passar do teto, o check para com reason cap e o shell não fica autorizado. O arquivo não é rotacionado e linhas committed antigas permanecem. Se o ledger existe e não pode ser lido, ou se o pending não pode ser gravado, o check para com reason io. Ledger ainda inexistente continua sendo o caso de primeira execução, que devolve executar.

## Acceptance criteria

- [x] Append que estouraria 2097152 bytes devolve exit 2 e reason cap — tested by: `tests/reliability_gate/test_cap_io.py::test_over_cap_returns_ask`
- [x] O arquivo acima do teto não perde a linha committed já gravada — tested by: `tests/reliability_gate/test_cap_io.py::test_over_cap_does_not_rotate`
- [x] Ledger existente ilegível devolve exit 2 e reason io — tested by: `tests/reliability_gate/test_cap_io.py::test_unreadable_ledger_fail_closed`
- [x] Arquivo ausente na primeira execução devolve executar — tested by: `tests/reliability_gate/test_cap_io.py::test_missing_file_is_first_run`

## Notes

Decisões 12 e 14. O teto é deste kernel. O teste de cap pode pré-preencher um ledger temporário até o limite. Fail closed: exit 2 não é sinal de executar. Bytes que não são UTF-8 também devolvem `reason: io`, sem traceback.

Gate: verde na 2ª tentativa do pacote. Suíte `tests/reliability_gate`: 29 passed.

Revisor: aprovado com ressalvas, bloqueantes 0. A ressalva de encoding foi endereçada depois do parecer.

Evidence check: verde, sem `--entregas`. Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não appendado.
