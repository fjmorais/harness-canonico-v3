# Install, cheatsheet e ADR

**Status:** done  
**Blocked by:** tasks/reliability-dev-session/149-skip-ask-rerun.md, tasks/reliability-dev-session/150-breaker-reset.md, tasks/reliability-dev-session/151-teto-io-fail-closed.md, tasks/reliability-dev-session/152-lock-duas-sessoes.md

## What to build

O install da foundation passa a copiar o contrato deste kernel, sempre, sem seed e sem levar a suíte de testes. O gitignore cobre o ledger nos dois diretórios de progresso. A cheatsheet de uma página registra a ortogonalidade com o freio de shell, o fail closed e a ausência de hook. O ADR 012 registra Dev Loop durável, checkpoint depois do side effect e o que ficou de fora. O guia do canônico e o espelho passam a citar o kernel.

## Acceptance criteria

- [x] A foundation copia o contrato, sem seed e sem item novo da suíte de testes — tested by: `tests/reliability_gate/test_install.py::test_foundation_copies_contract_without_seed`
- [x] O gitignore cobre o ledger nos dois diretórios de progresso — tested by: `tests/reliability_gate/test_install.py::test_gitignore_ledger_both_runtimes`
- [x] A cheatsheet registra ortogonalidade, fail closed e ausência de hook — tested by: `tests/reliability_gate/test_docs.py::test_cheatsheet_orthogonal_fail_closed`
- [x] O ADR 012 registra o escopo do loop e os WON'T — tested by: `tests/reliability_gate/test_docs.py::test_adr_012_scope_and_wonts`
- [x] O guia do canônico e o espelho citam o kernel — tested by: `tests/reliability_gate/test_docs.py::test_guides_mention_reliability_gate`

## Notes

Decisão 11 e o plano do architect. ADR 012 nasce nesta task. Sem agent reliability officer, sem hook novo, sem seed, sem rotação. Espelho do guia na mesma sessão em que o guia for editado. Commit só com acordo humano.

Gate: verde na 2ª tentativa do pacote. Suíte `tests/reliability_gate`: 29 passed. `AGENTS.md` derivado de `CLAUDE.md` pelo script de sync.

Revisor: aprovado com ressalvas, bloqueantes 0.

Evidence check: verde, sem `--entregas`. Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não appendado. Fetch do preflight falhou com HTTP 403 no proxy; a branch permaneceu `feat/reliability-dev-session`.
