# Render recusa path e fase

**Status:** done  
**Blocked by:** tasks/context-engineering/108-cli-render-default.md

## What to build

Se algum path listado não existe, o render sai com código 1 e não grava o manifesto. Fase desconhecida faz o mesmo. O stderr nomeia o path ou a fase.

## Acceptance criteria

- [x] Path ausente sai 1 e não cria o manifesto — tested by: `tests/context_builder/test_render.py::test_missing_path_exits_1_without_writing`
- [x] Fase desconhecida sai 1 — tested by: `tests/context_builder/test_render.py::test_unknown_phase_exits_1`
- [x] O stderr nomeia o path ausente ou a fase — tested by: `tests/context_builder/test_render.py::test_reject_stderr_names_the_cause`

## Notes

Decisões 12 e 20. Esta fatia não cobre seção vazia do write.

- Gate: ruff + mypy + pytest -q (561 passed antes do ajuste; a suíte foi reexecutada depois de resolver `--task` relativo contra `--root`). tentativas_ate_verde: 2. `uv` ausente no PATH.
- Revisor: aprovado com ressalvas. A ramificação de `--task` inexistente não resolvia contra `--root`. Ficou resolvida, com `test_relative_task_resolves_against_root`.
- commit pendente de acordo humano; entregas.jsonl não appendado.
