# ADR, spec e guia do canônico

**Status:** done  
**Blocked by:** tasks/context-engineering/114-wiring-agents-exit.md, tasks/context-engineering/115-install-foundation.md

## What to build

O loop fecha com a spec das quatro estratégias, a cheatsheet de uma página, o ADR do kernel e o guia do canônico descrevendo o que passou a existir. O ADR referencia o memory-gate e registra que a lista de tools não bloqueia o IDE. O guia Claude e o espelho de agents ficam alinhados.

## Acceptance criteria

- [x] A spec nomeia write, select, compress e isolate — tested by: `tests/context_builder/test_docs.py::test_spec_names_four_strategies`
- [x] A cheatsheet registra ortogonalidade e o limite da lista de tools — tested by: `tests/context_builder/test_docs.py::test_cheatsheet_orthogonality_and_tool_limit`
- [x] O ADR 007 referencia o memory-gate e o limite das tools — tested by: `tests/context_builder/test_docs.py::test_adr_007_references_memory_gate`
- [x] O guia do canônico e o espelho citam o kernel — tested by: `tests/context_builder/test_docs.py::test_context_guides_mention_context_builder`

## Notes

ADR 007 está livre. O último aceito é o 006. Não reabrir decisões 1–21. `AGENTS.md` sai do script de sync, não de edição manual. Commit continua exigindo acordo humano.

- Gate: pytest -q = 579 passed antes do ajuste de redação; docs revalidados depois do sync. tentativas_ate_verde: 2. `uv` ausente no PATH. `AGENTS.md` gerado por `sync_agents_from_claude.py --apply` (`--check` verde).
- Revisor: aprovado com ressalvas. O sync colapsava manifesto e espelho no mesmo path `.cursor/projetos/`. O invariante no `CLAUDE.md` passou a falar em runtime Claude e runtime Cursor, e o sync foi reaplicado.
- commit pendente de acordo humano; entregas.jsonl não appendado.
