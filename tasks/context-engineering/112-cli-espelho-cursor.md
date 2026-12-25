# Espelho opcional no Cursor

**Status:** done  
**Blocked by:** tasks/context-engineering/108-cli-render-default.md, tasks/context-engineering/111-cli-write-handoff.md

## What to build

Render e write gravam o lado Claude e, quando a pasta de projetos do Cursor existe, o mesmo conteúdo no espelho. Se essa pasta não existe, os dois comandos saem 0 e gravam só o lado Claude.

## Acceptance criteria

- [x] Com a pasta Cursor presente, manifesto e handoff ficam iguais nos dois lados — tested by: `tests/context_builder/test_mirror.py::test_mirror_writes_both_trees`
- [x] Sem a pasta Cursor, o comando sai 0 e só o lado Claude existe — tested by: `tests/context_builder/test_mirror.py::test_missing_cursor_tree_exits_0`

## Notes

Decisão 19. O espelho é cópia do arquivo gerado, não uma segunda lista de paths.

- Gate: ruff + mypy + pytest -q (567 passed na suíte da época; os testes do espelho seguem verdes). tentativas_ate_verde: 1. `uv` ausente no PATH.
- Revisor: aprovado. Sem bloqueantes e sem ressalvas.
- commit pendente de acordo humano; entregas.jsonl não appendado.
