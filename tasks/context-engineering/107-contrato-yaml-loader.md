# Contrato das cinco fases

**Status:** done  
**Blocked by:** none

## What to build

O contrato do kernel carrega o catálogo das fases 0 a 4. Cada fase declara KB, skills, tools e fontes. O loader recusa contrato inválido. Ainda não grava manifesto nem handoff.

## Acceptance criteria

- [x] O contrato das cinco fases carrega — tested by: `tests/context_builder/test_contract.py::test_contract_loads_five_phases`
- [x] A fase 1 traz a skill de grill e nenhuma KB — tested by: `tests/context_builder/test_contract.py::test_phase_1_grill_skill_and_no_kb`
- [x] A fase 3 traz o index de testing, a skill de testes, as tools do build e a linha de prefetch — tested by: `tests/context_builder/test_contract.py::test_phase_3_testing_and_prefetch_source`
- [x] A fase 4 lista a skill de handoff de contexto, mesmo antes de ela existir no disco — tested by: `tests/context_builder/test_contract.py::test_phase_4_lists_context_handoff_skill`
- [x] As fases 0 e 2 não trazem KB — tested by: `tests/context_builder/test_contract.py::test_phases_0_and_2_have_no_kb`

## Notes

Catálogo fechado em `.claude/projetos/context-engineering/03-harness.md`. Não reabrir as decisões 1–21. O prefetch é texto no contrato, não import do memory-gate.

- Fetch Azure em 2026-10-11 falhou de novo (HTTP 403 no proxy). Acordo `branch-local` mantido: sem fetch útil e sem pull --ff-only. Não houve sync.
- Gate: `ruff check` + `mypy` + `pytest -q` (549 passed). `uv` não está no PATH; o gate usou os binários do ambiente. tentativas_ate_verde: 2 (mypy `attr-defined` em `contract.py`, corrigido sem type ignore).
- Revisor: aprovado com ressalvas. `PhaseCatalog.replacing` aceita `tools` vazio e ainda não tem teste; o merge por chave da task 109 é quem substitui a lista. O loader do contrato default continua recusando tools vazio.
- commit pendente de acordo humano; entregas.jsonl não appendado.
