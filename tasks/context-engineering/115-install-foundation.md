# Foundation sem seed

**Status:** done  
**Blocked by:** tasks/context-engineering/107-contrato-yaml-loader.md, tasks/context-engineering/113-skill-context-handoff.md

## What to build

O install na foundation copia o contrato, o pacote e a skill de handoff de contexto. Não planta seed de handoff nem de manifesto. Re-install não apaga handoff de projeto, porque esse arquivo não vem de seed.

## Acceptance criteria

- [x] A foundation inclui contrato, pacote e skill — tested by: `tests/context_builder/test_install.py::test_foundation_includes_contract_package_and_skill`
- [x] Não há seed de contexto — tested by: `tests/context_builder/test_install.py::test_foundation_has_no_context_seed`
- [x] O install copia os três artefatos para o destino — tested by: `tests/context_builder/test_install.py::test_install_copies_context_builder`

## Notes

Decisão 13. Padrão diferente do memory-gate, que semeia store com KEEP. Aqui não há store global.

- Gate: pytest -q = 575 passed. tentativas_ate_verde: 1. `uv` ausente no PATH.
- Revisor: aprovado. Sem bloqueantes e sem ressalvas.
- commit pendente de acordo humano; entregas.jsonl não appendado.
