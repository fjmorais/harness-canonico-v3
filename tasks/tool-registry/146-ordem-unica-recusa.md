# Uma recusa por chamada

**Status:** done  
**Blocked by:** tasks/tool-registry/141-recusa-nome-mount.md, tasks/tool-registry/142-recusa-argumentos.md, tasks/tool-registry/143-escalacao-escrita.md, tasks/tool-registry/144-teto-bytes-args.md, tasks/tool-registry/145-retryable-oserror.md

## What to build

Cada chamada devolve um único shape. O primeiro defeito vence, nesta ordem: contrato, manifesto, teto de bytes, parse dos argumentos, nome no catálogo, nome na lista montada, schema dos argumentos e, por último, permissão de escrita. O teste olha o exit e o JSON, não a ordem interna de funções.

## Acceptance criteria

- [x] Defeito de contrato ou manifesto vence um argumento inválido posterior — tested by: `tests/tool_registry/test_dispatch_order.py::test_file_defect_wins_over_later_args`
- [x] Teto de bytes vence texto que também não seria JSON válido — tested by: `tests/tool_registry/test_dispatch_order.py::test_size_wins_over_parse`
- [x] Nome desconhecido vence ausência na lista montada e vence escrita sem flag — tested by: `tests/tool_registry/test_dispatch_order.py::test_unknown_name_wins_over_mount_and_permission`
- [x] Argumento inválido vence escrita sem flag — tested by: `tests/tool_registry/test_dispatch_order.py::test_bad_args_win_over_permission`

## Notes

Story 26 do PRD. Não reabrir a ordem. Cada asserção continua sendo exit e um JSON, com um único type.

Revisor: aprovado com ressalvas. Sem bloqueantes. Ressalva: o caso do teto contra o parse usa `main`, pelo limite de argv do SO. Os outros três casos usam subprocess. Evidence check: verde (4 critérios: file-defect, size-wins, unknown-wins, bad-args-win). Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não foi appendado.
