# Contrato e CLI da sessão

**Status:** done  
**Blocked by:** none

## What to build

O contrato do kernel carrega os tetos da sessão e a razão de soft. A CLI só lê. Sem ledger, o check passa. Com a sessão já no teto de turns ou de minutos, o check falha e o status continua saindo 0, sem alterar o arquivo. O prompt que atinge o máximo de turns da sessão passa; o seguinte é recusado sem somar de novo. Minuto já no teto recusa antes de somar turn.

## Acceptance criteria

- [x] O contrato carrega 15 turns, 90 minutos e soft 0.8 na sessão — tested by: `tests/budget_gate/test_contract.py::test_session_defaults`
- [x] O contrato também carrega 80 turns, 480 minutos e a mesma razão no slug — tested by: `tests/budget_gate/test_contract.py::test_slug_defaults_present`
- [x] Check sai 0 quando a sessão não existe — tested by: `tests/budget_gate/test_cli_session.py::test_check_missing_session_exits_0`
- [x] Check sai 1 com 15 turns ou com 90 minutos já decorridos — tested by: `tests/budget_gate/test_cli_session.py::test_check_exits_1_when_session_hard`
- [x] Status sai 0 e não muda o ledger — tested by: `tests/budget_gate/test_cli_session.py::test_status_exits_0_and_does_not_write`
- [x] O turn que atinge 15 passa e o seguinte é recusado sem incrementar — tested by: `tests/budget_gate/test_cli_session.py::test_fifteenth_turn_allowed_sixteenth_denied`
- [x] Minuto já no teto recusa sem somar turn — tested by: `tests/budget_gate/test_cli_session.py::test_minutes_at_cap_deny_before_increment`

## Notes

Decisões 4, 6 e 7 do grill. Não reabrir. Soft numérico e eventos ficam na task 128. SI nível b: o teste não grava prompt nem identificador. Commit só com acordo humano.

Gate verde na 2ª tentativa (mypy no teste na 1ª). Evidence check verde (7 critérios). Revisor: aprovado com ressalvas; as três foram aplicadas antes do evidence (help de `--slug` sem prometer leitura, sessão ausente com mensagem própria, `status` com leitura falha imprime `status unread`). Commit pendente de acordo humano; entregas.jsonl não appendado (sem SHA).
