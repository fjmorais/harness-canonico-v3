# Skill e render da fase 4

**Status:** done  
**Blocked by:** tasks/context-engineering/108-cli-render-default.md

## What to build

A skill de handoff de contexto nasce e ensina só o write: as quatro seções, as flags e o path do slug. Não ensina o render. O espelho da skill existe no outro runtime. Com o arquivo no disco, o render da fase 4 passa e lista essa skill junto da skill de sync.

## Acceptance criteria

- [x] A skill existe nos dois runtimes e cita o write sem citar o render — tested by: `tests/context_builder/test_skill.py::test_context_handoff_skill_routes_write_only`
- [x] Render da fase 4 grava sync-context e context-handoff — tested by: `tests/context_builder/test_render.py::test_render_phase_4_after_skill_exists`
- [x] A skill handoff antiga continua mandando gravar fora do workspace — tested by: `tests/context_builder/test_skill.py::test_legacy_handoff_skill_still_targets_temp`

## Notes

Decisões 2 e 14. Esta task vem antes do wiring e antes de qualquer teste de fase 4 no repo real. Enquanto a skill não existe, o render da fase 4 sai 1.

- Gate: pytest -q falhou uma vez no inventário congelado de 24 skills (`test_freeze_stackmap_regressao.py`). O inventário passou a 25 com `context-handoff`. Segunda suíte: 565 passed. tentativas_ate_verde: 2. `uv` ausente no PATH.
- Revisor: aprovado com ressalvas. A skill citava o espelho Cursor antes da task 112 gravar os dois lados. A frase saiu da skill; a task 112 devolve a menção junto com o comportamento.
- commit pendente de acordo humano; entregas.jsonl não appendado.
