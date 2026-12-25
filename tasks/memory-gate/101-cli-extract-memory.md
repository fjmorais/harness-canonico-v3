# Extract grava lição e bloco semântico

**Status:** done  
**Blocked by:** tasks/memory-gate/100-cli-append-jsonl.md

## What to build

No fechamento, o extract recebe os três bullets, grava o episódio chamando o append e acrescenta um bloco do slug no Markdown semântico. Um segundo extract grava de novo, sem deduplicar. O Markdown não é rotacionado.

## Acceptance criteria

- [x] Extract acrescenta a linha do episódio pela mesma forma do append — tested by: `tests/memory_gate/test_extract.py::test_extract_appends_lesson_line`
- [x] Extract acrescenta bloco com cabeçalho do slug e os três bullets — tested by: `tests/memory_gate/test_extract.py::test_extract_appends_semantic_block`
- [x] Dois extracts seguidos deixam duas linhas e dois blocos — tested by: `tests/memory_gate/test_extract.py::test_extract_is_not_idempotent`

## Notes

Decisões 3 e 4. O agent redige os bullets. A CLI não chama LLM. Sem arquivo procedural.

Gate: verde na 1ª tentativa. Testes desta task: 3 passed.
Revisor: `aprovado`. Bloqueantes: 0. Ressalvas: 0.
Evidence: `check` ok (critérios `appends-line`, `semantic-block`, `not-idempotent`).
`evidencias_ref`: `.claude/projetos/memory-gate/evidencias/tasks/101.yaml`
Commit: pendente de acordo humano. Não appendar `metrics/entregas.jsonl` sem SHA real.
