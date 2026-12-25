# CLI append grava o episódio

**Status:** done  
**Blocked by:** tasks/memory-gate/99-contrato-yaml-loader.md

## What to build

O comando de append é a única escrita do episódio. Ele acrescenta uma linha com instante, slug obrigatório e os três textos (funcionou, falhou, não repetir). Quem chama vê a linha no arquivo e exit 0. O Markdown semântico não muda nesta fatia. O teto de 2 MiB fica na task seguinte.

## Acceptance criteria

- [x] Append grava uma linha com slug e os três campos — tested by: `tests/memory_gate/test_append.py::test_append_writes_lesson_line`
- [x] Append sem slug sai com erro e não grava linha — tested by: `tests/memory_gate/test_append.py::test_append_requires_slug`
- [x] Append não altera o Markdown semântico — tested by: `tests/memory_gate/test_append.py::test_append_leaves_semantic_file_unchanged`

## Notes

Decisão 4: append é a primitiva. A linha não inclui chamada de modelo. Campo de task continua fora do MUST.

Gate: verde na 1ª tentativa. Testes desta task: 3 passed.
Revisor: `aprovado com ressalvas`. Bloqueantes: 0. Ressalva: `append.py` recusa quebra de linha nos campos, e `test_append.py` não cobre esse caso.
Evidence: `check` ok (critérios `writes-line`, `requires-slug`, `semantic-unchanged`).
`evidencias_ref`: `.claude/projetos/memory-gate/evidencias/tasks/100.yaml`
Commit: pendente de acordo humano. Não appendar `metrics/entregas.jsonl` sem SHA real.
