# Override por chave da task

**Status:** done  
**Blocked by:** tasks/context-engineering/108-cli-render-default.md

## What to build

Quando a task traz a seção de contexto, cada chave presente substitui a lista da fase. Chave ausente mantém o default. Task sem a seção mantém o default inteiro.

## Acceptance criteria

- [x] Uma seção só com KB troca os KBs e mantém skills e tools — tested by: `tests/context_builder/test_render.py::test_context_section_replaces_only_present_keys`
- [x] Task sem a seção mantém o default da fase — tested by: `tests/context_builder/test_render.py::test_missing_context_section_keeps_phase_default`

## Notes

Decisão 11, fechada no design como merge por chave. Não fundir as listas. Não exigir as três chaves.

- Gate: ruff + mypy + pytest -q (558 passed, depois do parse em memória o arquivo de render ficou verde). tentativas_ate_verde: 2. `uv` ausente no PATH.
- Revisor: aprovado com ressalvas. O bloco `## Context` passou a ser lido em memória, sem `/tmp`. A CLI de render ainda não captura `RenderRejected` (traceback); a task 110 faz o render sair 1 nomeando a causa.
- commit pendente de acordo humano; entregas.jsonl não appendado.
