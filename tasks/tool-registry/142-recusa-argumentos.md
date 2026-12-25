# Recusa de argumentos

**Status:** done  
**Blocked by:** tasks/tool-registry/140-contrato-dispatch-leitura.md

## What to build

A CLI recusa argumentos que quebram o schema publicado da entrada: campo obrigatório omitido, tipo diferente do declarado ou chave extra. Texto que não é JSON também é recusa fatal de schema. A mensagem cita o campo e deixa o valor e o corpo de fora do stdout.

## Acceptance criteria

- [x] Campo obrigatório omitido sai 2 com violação de schema e o nome do campo na mensagem — tested by: `tests/tool_registry/test_dispatch_args.py::test_missing_required_field`
- [x] Tipo trocado e chave extra saem 2 com violação de schema — tested by: `tests/tool_registry/test_dispatch_args.py::test_wrong_type_and_extra_key`
- [x] Texto que não é JSON sai 2 com violação de schema, e o corpo não aparece no stdout — tested by: `tests/tool_registry/test_dispatch_args.py::test_invalid_json_omits_body`

## Notes

Decisão 8: o schema aceita required, type (string, number, boolean, object, array) e additionalProperties false. O teste lê o contrato publicado e monta o exemplo a partir dele. Keyword fora do subconjunto, no contrato, fica na task 145.

Revisor: aprovado, sem bloqueantes e sem ressalvas. Evidence check: verde (3 critérios: missing-required, wrong-type-extra, invalid-json). Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não foi appendado.
