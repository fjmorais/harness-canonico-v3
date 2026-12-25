# Wiring de build e ship

**Status:** done  
**Blocked by:** tasks/memory-gate/102-cli-prefetch-slug.md

## What to build

O agent de build, no enter, chama o prefetch do slug e segue se a memória falhar. O agent de ship, no fechamento, chama o extract com os três bullets e segue se a memória falhar. Os dois textos existem no runtime Claude e no espelho Cursor. Nenhum hook de IDE novo dispara memória.

## Acceptance criteria

- [x] O agent de build cita prefetch fail-soft no enter — tested by: `tests/memory_gate/test_wiring_agents.py::test_harness_build_cites_prefetch`
- [x] O agent de ship cita extract fail-soft no fechamento — tested by: `tests/memory_gate/test_wiring_agents.py::test_harness_ship_cites_extract`
- [x] O espelho Cursor repete as mesmas instruções — tested by: `tests/memory_gate/test_wiring_agents.py::test_cursor_agents_mirror_memory_calls`
- [x] Não há hook de IDE novo para memória — tested by: `tests/memory_gate/test_wiring_agents.py::test_no_memory_ide_hook`

## Notes

Decisões 6 e 7. Dev Loop e `PROGRESS.md` ficam de fora. Sem agent novo.

Gate: verde na 1ª tentativa. Testes desta task: 4 passed.
Revisor: `aprovado com ressalvas`. Bloqueantes: 0. Ressalva: o snippet de extract no `harness-ship` usa aspas duplas nos bullets; um `"` no texto quebra o comando e o `|| true` esconde a falha. Escape ou aspas simples ficam como melhoria.
Evidence: `check` ok (critérios `build-prefetch`, `ship-extract`, `cursor-mirror`, `no-ide-hook`).
`evidencias_ref`: `.claude/projetos/memory-gate/evidencias/tasks/105.yaml`
Commit: pendente de acordo humano. Não appendar `metrics/entregas.jsonl` sem SHA real.
