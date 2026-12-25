# Install, hooks e gitignore

**Status:** done  
**Blocked by:** tasks/budget-gate/126-contrato-cli-sessao.md, tasks/budget-gate/128-hook-eventos-failopen.md

## What to build

A foundation copia o contrato e os hooks dos dois runtimes. O pacote entra porque o diretório de config já é copiado. Não há seed do diretório de estado. O gitignore passa a cobrir esse diretório. O hook novo não remove o hook de shell já existente, e a falha do hook de budget não fecha o prompt.

## Acceptance criteria

- [x] A foundation lista o contrato e os hooks dos dois runtimes — tested by: `tests/budget_gate/test_install.py::test_foundation_copies_contract_and_hooks`
- [x] Não há seed true para o diretório de estado — tested by: `tests/budget_gate/test_install.py::test_budget_state_has_no_seed`
- [x] O gitignore cobre o diretório de estado — tested by: `tests/budget_gate/test_install.py::test_gitignore_covers_budget_state`
- [x] O hook de shell existente permanece e o hook de budget fica fail open — tested by: `tests/budget_gate/test_install.py::test_policies_hook_remains_and_budget_fail_open`

## Notes

Decisões 8, 15 e 16. Memória versionada fora desse diretório continua de fora da linha nova do gitignore. Sem agent budget officer.

Gate: 1ª tentativa falhou porque o comentário do gitignore citava o path da memória; 2ª verde nos critérios. Revisor bloqueou duas vezes (hook_entry sem teste; last_activity só na recusa da sessão). Correções cobertas por `tests/budget_gate/test_hook_entry.py`. Veredito final: aprovado. Evidence check verde (4 critérios). Commit pendente de acordo humano; entregas.jsonl não appendado (sem SHA).
