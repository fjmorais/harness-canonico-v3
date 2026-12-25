# Hook, eventos e fail open

**Status:** done  
**Blocked by:** tasks/budget-gate/127-slug-trecho-ativo.md

## What to build

A decisão do hook cobre sessão e slug no mesmo prompt. Ao cruzar o soft, emite o aviso uma vez por ledger e por métrica. Ao armar o hard, emite o esgotado uma vez; a recusa seguinte não repete o evento. O payload leva ledger, métrica, valor e limite, sem texto de prompt. Store ilegível deixa o prompt passar e não soma. Sem ponteiro de slug, a sessão ainda recusa e o emit fica de fora. O contrato de telemetria passa a listar os dois tipos de evento.

## Acceptance criteria

- [x] Soft emite o aviso uma vez; o prompt seguinte na mesma faixa não emite de novo — tested by: `tests/budget_gate/test_hook_events.py::test_soft_warning_emitted_once`
- [x] Hard emite o esgotado uma vez por métrica que estourou — tested by: `tests/budget_gate/test_hook_events.py::test_exhausted_emitted_once_per_metric`
- [x] O payload não contém texto de prompt — tested by: `tests/budget_gate/test_hook_events.py::test_event_payload_has_no_prompt`
- [x] Store ilegível permite o prompt e não incrementa — tested by: `tests/budget_gate/test_hook_events.py::test_illegible_store_fail_open`
- [x] Sem ponteiro, a recusa da sessão acontece e nenhum evento é gravado — tested by: `tests/budget_gate/test_hook_events.py::test_session_deny_without_slug_skips_emit`
- [x] O contrato de fluxo lista os dois event types — tested by: `tests/budget_gate/test_hook_events.py::test_fluxo_contract_lists_budget_events`

## Notes

Decisões 3, 8 e 13. Piso de 80%: 12/72 na sessão e 64/384 no slug. Sem mutex: o teste não exige as duas somas de uma corrida; o arquivo final precisa continuar sendo JSON válido se a task cobrir escrita. Não logar PII.

Gate: 1ª tentativa mypy no teste; 2ª verde; revisor bloqueou `phase=0` no live; correção em `derive_active_state` + `tests/fluxo_events/test_budget_phase.py`; revisor seguinte aprovado com ressalvas. Ressalva registrada: YAML inválido do contrato cai na mesma mensagem de store ilegível e não tem teste próprio. Evidence check verde (6 critérios). Commit pendente de acordo humano; entregas.jsonl não appendado (sem SHA).
