# Render do default

**Status:** done  
**Blocked by:** tasks/context-engineering/107-contrato-yaml-loader.md

## What to build

O comando de render grava o manifesto da fase pedida com o default do contrato. As fases 0, 1, 2 e 3 funcionam com os arquivos que já existem. A fase 4 fica para a task da skill. O corpo dos KBs não entra no manifesto.

## Acceptance criteria

- [x] Render da fase 1 grava a skill de grill e nenhuma KB — tested by: `tests/context_builder/test_render.py::test_render_phase_1_default`
- [x] Render da fase 3 grava o index de testing, a skill de testes, as tools do build e o comando de prefetch — tested by: `tests/context_builder/test_render.py::test_render_phase_3_default`
- [x] Render das fases 0 e 2 grava tools e nenhuma KB — tested by: `tests/context_builder/test_render.py::test_render_phases_0_and_2_default`
- [x] O manifesto não contém o corpo de um KB — tested by: `tests/context_builder/test_render.py::test_render_does_not_inline_kb_body`

## Notes

Call site real da fase 1 é o enter do define. Call site real da fase 3 é o enter do build, com task. Esta fatia não liga os agents.

- Gate: ruff + mypy + pytest -q (553 passed na suíte, depois 4 passed no arquivo de render com a asserção de `Bash` na fase 2). tentativas_ate_verde: 1. `uv` ausente no PATH; gate com os binários do ambiente.
- Revisor: aprovado com ressalvas. A fase 2 passou a afirmar `Bash` e `AskUserQuestion`. O docstring da CLI já cita `write` e exit 1; o comando chega na task 111 e a recusa de fase/path na task 110.
- commit pendente de acordo humano; entregas.jsonl não appendado.
