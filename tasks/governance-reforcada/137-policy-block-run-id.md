# Policy block e run_id

**Status:** done  
**Blocked by:** tasks/governance-reforcada/133-severidade-pr-push-tronco.md

## What to build

Quando `pr` ou `deny` dispara, o fluxo ganha um evento com família, pattern, ação, `run_id` e `task_id` quando houver task. O texto do comando não entra no evento. Se a gravação do evento falhar, a ação do hook permanece. A linha de auditoria da evidência e a linha de entrega podem trazer `run_id`. Se o campo falta, o check da evidência e o scorecard continuam válidos.

## Acceptance criteria

- [x] O evento leva família, pattern, ação e `run_id`, e não leva o texto do comando — tested by: `tests/agent_policies/test_policy_block.py::test_policy_block_omits_command_text`
- [x] Falha ao gravar o evento não muda a ação do hook — tested by: `tests/agent_policies/test_policy_block.py::test_emit_failure_keeps_hook_action`
- [x] Auditoria sem `run_id` continua passando no check — tested by: `tests/agent_policies/test_policy_block.py::test_audit_without_run_id_still_checks`
- [x] Entrega sem `run_id` continua válida para o scorecard — tested by: `tests/agent_policies/test_policy_block.py::test_entrega_without_run_id_scorecard_ok`

## Notes

Decisão 10 do grill. Não reabrir. Os três arquivos continuam separados. `task_id` só entra quando a chamada já tem task. Commit só com acordo humano.

Gate: ruff + mypy + pytest da task verdes na 1ª tentativa da implementação. Evidence check verde (4 critérios), sem `--entregas`. Revisor: aprovado. O evento sai só quando `HARNESS_FLUXO_SLUG` está definido, para o pytest não gravar na trilha do slug. Commit pendente de acordo humano; `metrics/entregas.jsonl` não appendado (sem SHA).
