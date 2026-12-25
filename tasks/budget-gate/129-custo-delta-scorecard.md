# Delta de custo e scorecard

**Status:** done  
**Blocked by:** tasks/budget-gate/127-slug-trecho-ativo.md

## What to build

O close da entrega grava o delta do slug desde a entrega anterior, em turns e minutos, sem moeda. A primeira entrega leva o acumulado. A segunda leva só a diferença, e a baseline anda. O scorecard mostra os dois inteiros quando existem e declara sem dado na linha antiga. O check de aceite continua verde sem esse campo.

## Acceptance criteria

- [x] A primeira entrega grava o acumulado do slug — tested by: `tests/budget_gate/test_custo.py::test_first_delivery_delta_is_cumulative`
- [x] A segunda entrega grava a diferença e avança a baseline — tested by: `tests/budget_gate/test_custo.py::test_second_delivery_is_increment`
- [x] Sem slug, o campo é omitido — tested by: `tests/budget_gate/test_custo.py::test_omits_field_without_slug`
- [x] O scorecard mostra o par e declara sem dado sem ele — tested by: `tests/budget_gate/test_custo.py::test_scorecard_shows_pair_or_sem_dado`
- [x] O check de evidência aceita linha sem o campo — tested by: `tests/budget_gate/test_custo.py::test_evidence_check_allows_line_without_custo`

## Notes

Decisão 10 e 17. Inteiros, sem dólar. O collect não roda o budget. Linha antiga de entregas permanece válida.

Gate verde na 1ª tentativa dos critérios; revisor bloqueou a ausência do call site no harness-build; o passo 8 dos dois runtimes passou a chamar `apply_custo_estimado` e `append_entrega_with_ref`. Revisor seguinte: aprovado com ressalvas (baseline anda dentro do helper, antes do append persistir — o snippet agora mostra o append logo em seguida). Evidence check verde (5 critérios). Commit pendente de acordo humano; entregas.jsonl não appendado (sem SHA).
