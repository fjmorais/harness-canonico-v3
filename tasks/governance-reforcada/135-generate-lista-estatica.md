# Lista estática do generate

**Status:** done  
**Blocked by:** tasks/governance-reforcada/134-familias-airflow-uc-perfil.md

## What to build

A geração da lista estática passa a incluir o bloqueio de `deny` e o de `pr`. No runtime Claude, `pr` sai com o mesmo exit de bloqueio do `deny`. No Cursor, a permissão volta negada. A mensagem é a de pull request. O fio do hook não muda. Stdin inválido continua negado.

## Acceptance criteria

- [x] A lista estática contém o `tool_deny` de `deny` e de `pr` — tested by: `tests/agent_policies/test_generate_pr.py::test_generate_includes_deny_and_pr`
- [x] Claude sai 2 quando a ação é `pr` — tested by: `tests/agent_policies/test_generate_pr.py::test_claude_pr_exits_2`
- [x] Cursor devolve permissão negada quando a ação é `pr` — tested by: `tests/agent_policies/test_generate_pr.py::test_cursor_pr_permission_deny`
- [x] A mensagem de `pr` cita pull request — tested by: `tests/agent_policies/test_generate_pr.py::test_pr_message_mentions_pull_request`

## Notes

Decisão 8 do grill e a consequência do generate, que hoje só emite `deny`. Não reabrir o bypass: ele continua só no `deny`, coberto pela 133. Commit só com acordo humano.

Gate: ruff + mypy + pytest da task verdes na 1ª tentativa da implementação. Evidence check verde (4 critérios), sem `--entregas`. Revisor: aprovado. `ask` continua fora da lista estática. Commit pendente de acordo humano; `metrics/entregas.jsonl` não appendado (sem SHA).
