# Ledger do slug e trecho

**Status:** done  
**Blocked by:** tasks/budget-gate/126-contrato-cli-sessao.md

## What to build

O segundo ledger só anda quando o ponteiro do slug ativo existe. Prompt sem ponteiro não soma no slug. Os minutos do slug são o trecho em que ele esteve ativo. Fechar o trecho congela a conta, e o intervalo depois do fechamento não entra. A flag de leitura escolhe um slug sem criar arquivo e sem torná-lo ativo. Check falha quando esse slug já está em 80 turns ou 480 minutos.

## Acceptance criteria

- [x] Prompt com ponteiro soma no slug; sem ponteiro o slug fica em zero — tested by: `tests/budget_gate/test_slug_ledger.py::test_slug_counts_only_when_pointer_present`
- [x] Fechar o trecho soma o decorrido e o intervalo seguinte não entra — tested by: `tests/budget_gate/test_slug_ledger.py::test_close_slice_freezes_minutes`
- [x] A flag de slug lê o ledger sem criar arquivo e sem gravar o ponteiro — tested by: `tests/budget_gate/test_slug_ledger.py::test_slug_flag_is_read_only`
- [x] Check sai 1 com 80 turns ou 480 minutos nesse slug — tested by: `tests/budget_gate/test_slug_ledger.py::test_check_exits_1_when_slug_hard`

## Notes

Decisões 2, 5, 9 e 14 do grill. A noite não conta porque o fim da sessão fecha o trecho. A função que fecha o trecho é pública no pacote e não é verbo novo de CLI. Não zerar o acumulado do slug.

Gate verde na 1ª tentativa. Evidence check verde (4 critérios). Revisor: aprovado com ressalvas; cobertas no mesmo arquivo por `test_slug_hard_denies_prompt_without_increment` e `test_second_slice_adds_to_closed_minutes`. Commit pendente de acordo humano; entregas.jsonl não appendado (sem SHA).
