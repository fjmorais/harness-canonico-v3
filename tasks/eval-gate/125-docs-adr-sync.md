# ADR, cheatsheet e guia

**Status:** done  
**Blocked by:** tasks/eval-gate/119-golden-rubrica-de.md, tasks/eval-gate/120-golden-rubrica-infra.md, tasks/eval-gate/121-golden-rubrica-refactor.md, tasks/eval-gate/123-close-scorecard.md, tasks/eval-gate/124-install-foundation.md

## What to build

O loop fecha com a cheatsheet de uma página, o ADR do kernel e o guia do canônico descrevendo o que passou a existir. O ADR registra a ortogonalidade, o pino único e a lista do que ficou de fora. O guia Claude e o espelho de agents ficam alinhados.

## Acceptance criteria

- [x] A cheatsheet registra ortogonalidade, pino expect e judge fail-soft — tested by: `tests/eval_gate/test_docs.py::test_cheatsheet_orthogonality_pin_and_judge`
- [x] O ADR 008 registra um kernel e os WON'T do loop — tested by: `tests/eval_gate/test_docs.py::test_adr_008_scope_and_wonts`
- [x] O guia do canônico e o espelho citam o kernel — tested by: `tests/eval_gate/test_docs.py::test_guides_mention_eval_gate`

## Notes

ADR 008 é o próximo depois do 007. `AGENTS.md` saiu de `sync_agents_from_claude.py --apply`. Commit continua exigindo acordo humano. Sem eval online, sem ensemble, sem bloqueio de ship pelo veredito.

- Gate: os três testes de docs passaram no mesmo `pytest -q tests/eval_gate` (36 passed). tentativas_ate_verde: 1.
- Revisor: aprovado. Bloqueantes 0. Ressalvas 0. ADR registra um kernel e os WON'T. Guia cita `eval-gate.yaml`, `config/eval_gate/` e `python -m config.eval_gate run|report`.
- Evidence check da task 125 verde, sem `--entregas`.
- Commit pendente de acordo humano. `metrics/entregas.jsonl` não appendado (sem SHA).
