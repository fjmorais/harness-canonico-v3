# Severidade pr no push do tronco

**Status:** done  
**Blocked by:** none

## What to build

O contrato do kernel passa a aceitar a severidade `pr`, com precedência `deny`, depois `pr`, depois `ask`, depois `allow`. Um push cujo texto cita `main` ou `master` bloqueia na sessão e a mensagem manda abrir pull request. Esse bloqueio ignora a variável que hoje libera os bloqueios antigos. O push com force continua perguntando. Um bloqueio antigo, como remoção recursiva forçada, continua liberável com auditoria no stderr.

## Acceptance criteria

- [x] O contrato aceita `pr` além de `deny` e `ask` — tested by: `tests/agent_policies/test_severity_pr.py::test_contract_accepts_pr`
- [x] Na disputa, `deny` vence `pr` e `pr` vence `ask` — tested by: `tests/agent_policies/test_severity_pr.py::test_precedence_deny_pr_ask`
- [x] Push cujo texto cita `main` ou `master` bloqueia com mensagem de pull request — tested by: `tests/agent_policies/test_severity_pr.py::test_push_trunk_is_pr`
- [x] Push com force continua perguntando — tested by: `tests/agent_policies/test_severity_pr.py::test_push_force_stays_ask`
- [x] A variável de bypass não libera `pr` — tested by: `tests/agent_policies/test_severity_pr.py::test_bypass_does_not_unlock_pr`
- [x] A mesma variável ainda libera um `deny` antigo e deixa auditoria no stderr — tested by: `tests/agent_policies/test_severity_pr.py::test_bypass_still_unlocks_old_deny`

## Notes

Decisões 5, 6, 7 e 8 do grill. Não reabrir. Famílias Airflow e Unity Catalog ficam na 134. O generate e o exit do hook ficam na 135. SI nível a. Commit só com acordo humano.

Gate: ruff + mypy + pytest `tests/agent_policies` verde na 1ª tentativa após a implementação (`uv` ausente no PATH; o trio rodou direto). Evidence check verde, 6 critérios, sem `--entregas`.

Revisor: aprovado com ressalvas ([revisor](9c218cde-428d-415b-99a8-be318059c063)). Ressalvas aplicadas no mesmo diff: `tool_deny` também cobre `master`; descrição da família `git` cita pull request; severidade desconhecida levanta `ValueError`. Exit do hook permanece na 135.

Commit pendente de acordo humano. Sem SHA, sem linha em `metrics/entregas.jsonl`.
