# Contrato e dispatch de leitura

**Status:** done  
**Blocked by:** none

## What to build

O contrato do kernel carrega as nove entradas do catálogo, cada uma com efeito de leitura ou de escrita. Uma tool de leitura que está nessa lista e na lista montada, com argumentos que cabem no schema, passa na CLI: exit 0 e um JSON de sucesso. Repetir a mesma chamada devolve o mesmo par e não grava estado.

## Acceptance criteria

- [x] O contrato carrega as nove entradas com o efeito fechado no grill — tested by: `tests/tool_registry/test_contract.py::test_catalog_v1_effects`
- [x] Leitura válida, sem flag de escalação, sai 0 com sucesso — tested by: `tests/tool_registry/test_dispatch_read.py::test_read_valid_exits_0`
- [x] A mesma chamada duas vezes devolve o mesmo exit e o mesmo JSON, sem arquivo de estado — tested by: `tests/tool_registry/test_dispatch_read.py::test_repeat_is_idempotent`

## Notes

Decisões 1, 5, 7, 8 e 10 do grill. Efeito de leitura: Read, AskUserQuestion, context7, postgres. Efeito de escrita: Write, Edit, Bash, TodoWrite, Task. A flag na leitura e a recusa de escrita ficam na task 143. SI nível a: o teste não grava connection string nem valor de argumento no stdout.

Red inicial: `ModuleNotFoundError: config.tool_registry` antes do pacote. O loader mínimo não aceita item de lista que seja mapping, então cada tool é uma chave do mapping `tools`. Gate: verde na 1ª tentativa oficial (`ruff` no pacote e nos testes, `mypy` nos dois, `pytest -q tests/tool_registry` — 30 passed). Revisor: aprovado, sem bloqueantes. Ressalva: o pacote importa `_parse_block` do loader mínimo, o mesmo seam do context-builder. Evidence check: verde (3 critérios: catalog, read-valid, idempotent). Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não foi appendado.
