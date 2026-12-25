# Prefetch filtra o slug

**Status:** done  
**Blocked by:** tasks/memory-gate/101-cli-extract-memory.md

## What to build

O prefetch devolve só os blocos semânticos daquele slug e no máximo as últimas 20 linhas de episódio daquele slug. Outro slug não aparece. Store ausente ou ilegível produz corpo vazio e exit 0, com aviso, sem bloquear quem chama.

## Acceptance criteria

- [x] Prefetch devolve só o slug pedido — tested by: `tests/memory_gate/test_prefetch.py::test_prefetch_filters_by_slug`
- [x] Prefetch devolve no máximo 20 linhas do slug — tested by: `tests/memory_gate/test_prefetch.py::test_prefetch_limits_to_twenty_lines`
- [x] Store ausente sai 0 com corpo vazio — tested by: `tests/memory_gate/test_prefetch.py::test_prefetch_missing_store_exits_zero`

## Notes

Decisão 5. Fail-soft. Esta fatia não liga o texto dos agents. Isso é a task de wiring.

Gate: verde na 1ª tentativa. Testes desta task: 3 passed.
Revisor: `aprovado com ressalvas`. Bloqueantes: 0. Ressalva: o `except` de `prefetch` em `cli.py` não cobre contrato inválido do mesmo jeito que append/extract (esses saem 1). Store ausente continua exit 0.
Evidence: `check` ok (critérios `filters-slug`, `max-twenty`, `missing-store`).
`evidencias_ref`: `.claude/projetos/memory-gate/evidencias/tasks/102.yaml`
Commit: pendente de acordo humano. Não appendar `metrics/entregas.jsonl` sem SHA real.
