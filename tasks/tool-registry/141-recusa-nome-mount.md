# Recusa de nome e de mount

**Status:** done  
**Blocked by:** tasks/tool-registry/140-contrato-dispatch-leitura.md

## What to build

A CLI recusa, com um único JSON de erro, a tool cujo nome não está no catálogo e a tool que está no catálogo mas não está na lista montada. As duas recusas são fatais e usam o shape de violação de schema. O texto do erro cita a tool, o shape e o campo, e não devolve o valor enviado.

## Acceptance criteria

- [x] Nome fora do catálogo sai 2 com violação de schema, e o shape não é retomável — tested by: `tests/tool_registry/test_dispatch_name.py::test_unknown_tool_is_schema_violation`
- [x] Nome no catálogo e fora da lista montada sai 2 com violação de schema — tested by: `tests/tool_registry/test_dispatch_name.py::test_tool_outside_mount_is_schema_violation`
- [x] A mensagem cita tool, shape e campo, e um valor sentinela dos argumentos não aparece no stdout — tested by: `tests/tool_registry/test_dispatch_name.py::test_name_error_omits_argument_value`

## Notes

Decisões 2, 3 e 11. O mount é a lista já resolvida; a CLI não recalcula a fase. ADR 007 permanece: a lista não barra o IDE. Essa frase é asserida na task 147.

Revisor: aprovado, sem bloqueantes e sem ressalvas. Evidence check: verde (3 critérios: unknown-tool, outside-mount, name-omits-value). Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não foi appendado.
