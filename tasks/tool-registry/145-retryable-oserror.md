# Retryable só com arquivo que existe

**Status:** done  
**Blocked by:** tasks/tool-registry/140-contrato-dispatch-leitura.md

## What to build

A única recusa retomável é falha de leitura de um contrato ou manifesto que existe. Arquivo ausente, conteúdo inválido e manifesto sem a lista montada são recusas fatais de schema. O shape retomável não aparece nesses casos.

## Acceptance criteria

- [x] Leitura que levanta erro de I/O num arquivo que existe sai 1 com shape retomável — tested by: `tests/tool_registry/test_dispatch_io.py::test_oserror_on_existing_file_is_retryable`
- [x] Contrato ou manifesto ausente sai 2 e o shape não é retomável — tested by: `tests/tool_registry/test_dispatch_io.py::test_missing_file_is_not_retryable`
- [x] Conteúdo inválido, inclusive keyword fora do subconjunto do schema, sai 2 com violação de schema — tested by: `tests/tool_registry/test_dispatch_io.py::test_invalid_content_is_schema_violation`
- [x] Manifesto sem a lista montada sai 2 com violação de schema — tested by: `tests/tool_registry/test_dispatch_io.py::test_manifest_without_tools_is_schema_violation`

## Notes

Decisão 9. Exit 1 não cobre nome desconhecido. Sem retry automático dentro do kernel.

Revisor: aprovado com ressalvas. Sem bloqueantes. Ressalva: contrato ausente e contrato com `$ref` passam por `main` com o caminho default substituído no teste, porque a CLI fechada não tem flag de contrato. Manifesto ausente, YAML inválido e manifesto sem `tools` usam subprocess. O `OSError` do arquivo que existe é um diretório no lugar do manifesto (`IsADirectoryError`). Evidence check: verde (4 critérios: oserror, missing-file, invalid-content, manifest-without-tools). Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não foi appendado.
