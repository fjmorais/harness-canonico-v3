# Teto de bytes dos argumentos

**Status:** done  
**Blocked by:** tasks/tool-registry/140-contrato-dispatch-leitura.md

## What to build

O texto dos argumentos tem teto de 2097152 bytes neste kernel. Tamanho igual ao teto segue para as checagens seguintes. Um byte acima é recusa fatal de schema, e um trecho distintivo desse corpo não aparece no stdout. O número não é importado de outro kernel.

## Acceptance criteria

- [x] Argumentos com 2097152 bytes e o restante válido não são recusados por tamanho — tested by: `tests/tool_registry/test_dispatch_size.py::test_size_at_cap_is_not_a_size_refusal`
- [x] Argumentos com 2097153 bytes saem 2 com violação de schema — tested by: `tests/tool_registry/test_dispatch_size.py::test_size_over_cap_is_schema_violation`
- [x] Um prefixo distintivo do corpo recusado não aparece no stdout — tested by: `tests/tool_registry/test_dispatch_size.py::test_over_cap_omits_body`

## Notes

Decisão 18. O patamar acompanha o de arquivo de outros kernels; o código deste pacote não reutiliza o cap deles.

Revisor: aprovado com ressalvas. Sem bloqueantes. Ressalva: o teto é exercido pela função `main` da CLI, não por subprocess, porque o SO recusa um único argv acima de `MAX_ARG_STRLEN`. O número 2097152 mora em `config/tool_registry/refusal.py` e o teste confirma que o pacote não importa evidence-gate nem fluxo-events. Evidence check: verde (3 critérios: size-at-cap, size-over-cap, size-omits-body). Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não foi appendado.
