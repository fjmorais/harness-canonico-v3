# Wiring de render e write

**Status:** done  
**Blocked by:** tasks/context-engineering/111-cli-write-handoff.md, tasks/context-engineering/113-skill-context-handoff.md

## What to build

O define, no enter, chama o render da fase 1. O build, no enter, chama o render da fase 3 com a task. Brainstorm, define, design, build e ship, no exit, chamam o write e citam o path do handoff. Os textos existem nos dois runtimes. Esses comandos não usam sucesso forçado. Nenhum hook de IDE novo dispara contexto. O Dev Loop não muda.

## Acceptance criteria

- [x] Define cita render da fase 1 no enter e write no exit — tested by: `tests/context_builder/test_wiring_agents.py::test_define_cites_render_and_write`
- [x] Build cita render da fase 3 com task no enter e write no exit — tested by: `tests/context_builder/test_wiring_agents.py::test_build_cites_render_and_write`
- [x] Brainstorm, design e ship citam write no exit e o path do handoff — tested by: `tests/context_builder/test_wiring_agents.py::test_other_phase_exits_cite_write`
- [x] O espelho Cursor repete as mesmas instruções — tested by: `tests/context_builder/test_wiring_agents.py::test_cursor_agents_mirror_context_calls`
- [x] Não há sucesso forçado nem hook de IDE novo para contexto — tested by: `tests/context_builder/test_wiring_agents.py::test_no_forced_success_and_no_ide_hook`

## Notes

Decisão 8. O prefetch do memory-gate no build continua fail-soft e separado. Sem agent novo.

- Gate: ruff não se aplica aos markdown; pytest -q = 572 passed. tentativas_ate_verde: 1. `uv` ausente no PATH.
- Revisor: aprovado com ressalvas. Faltava linha em branco antes do heading seguinte. A linha foi inserida nos cinco agents, nos dois runtimes.
- commit pendente de acordo humano; entregas.jsonl não appendado.
