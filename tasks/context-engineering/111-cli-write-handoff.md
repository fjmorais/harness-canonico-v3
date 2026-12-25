# Write substitui o handoff

**Status:** done  
**Blocked by:** tasks/context-engineering/107-contrato-yaml-loader.md

## What to build

O comando de write grava as quatro seções redigidas pelo agent num único handoff do slug. Seção vazia ou só com espaço sai com código 1 e não grava. Um segundo write substitui o arquivo. Não há teto de bytes e não há resumo de modelo.

## Acceptance criteria

- [x] O write grava as quatro seções — tested by: `tests/context_builder/test_write.py::test_write_persists_four_sections`
- [x] Seção vazia ou só espaço sai 1 e não grava — tested by: `tests/context_builder/test_write.py::test_blank_section_exits_1_without_writing`
- [x] O segundo write substitui o arquivo — tested by: `tests/context_builder/test_write.py::test_second_write_replaces_file`

## Notes

Decisões 4, 17 e 21. Seções: decisões tomadas, pendências, arquivos alterados, próximo passo. Fora do `/validar` e do evidence-gate como gate do comando em si; o pytest desta task continua no suite.

- Gate: ruff + mypy + pytest -q (556 passed). tentativas_ate_verde: 1. `uv` ausente no PATH.
- Revisor: aprovado. Sem bloqueantes e sem ressalvas.
- commit pendente de acordo humano; entregas.jsonl não appendado.
