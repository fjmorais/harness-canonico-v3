# Escalação de escrita

**Status:** done  
**Blocked by:** tasks/tool-registry/140-contrato-dispatch-leitura.md

## What to build

Tool de escrita com nome, mount e argumentos válidos, e sem a flag de escalação, é recusada com o shape de permissão. A mesma chamada com a flag passa. Tool de leitura ignora a flag e continua passando quando o resto é válido. O erro de permissão não ecoa o valor dos argumentos.

## Acceptance criteria

- [x] Escrita sem flag sai 2 com permissão, e um valor sentinela não aparece no stdout — tested by: `tests/tool_registry/test_dispatch_write.py::test_write_without_flag_is_permission`
- [x] Escrita com flag, nome, mount e args válidos sai 0 — tested by: `tests/tool_registry/test_dispatch_write.py::test_write_with_flag_exits_0`
- [x] Leitura com flag sai 0 — tested by: `tests/tool_registry/test_dispatch_write.py::test_read_ignores_escalated_flag`

## Notes

Decisões 4, 7 e 13. Sem hook novo e sem chamar o freio de Bash. A flag é declaração do chamador; não há autenticação.

Revisor: aprovado, sem bloqueantes e sem ressalvas. Evidence check: verde (3 critérios: write-without-flag, write-with-flag, read-ignores-flag). Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não foi appendado.
