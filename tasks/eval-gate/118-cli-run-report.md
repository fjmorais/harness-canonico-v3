# CLI run e report

**Status:** done  
**Blocked by:** tasks/eval-gate/117-contrato-yaml-loader.md

## What to build

A CLI executa a suíte congelada e publica a contagem. Sem casos, a execução sai com falha. O relatório imprime os dois inteiros e sai com sucesso mesmo quando a contagem não fecha. A repetição não altera o pino nem a árvore do caso. Não há chamada de modelo nem de rede.

## Acceptance criteria

- [x] Suíte vazia faz o run sair 1 — tested by: `tests/eval_gate/test_cli.py::test_run_empty_suite_exits_1`
- [x] O report da suíte vazia imprime matched=0 total=0 e sai 0 — tested by: `tests/eval_gate/test_cli.py::test_report_empty_suite_exits_0`
- [x] Repetir o run não muda o diretório do caso — tested by: `tests/eval_gate/test_cli.py::test_run_leaves_fixture_unchanged`
- [x] Run e report concluem com a rede bloqueada — tested by: `tests/eval_gate/test_cli.py::test_run_and_report_work_offline`

## Notes

Decisões 1, 2, 8 e 9. A linha estável do report é `matched=<int> total=<int>`. Cada asserção deve ser uma estratégia registrada por id, para o laço do run não crescer a cada asserção nova. Os casos das rubricas entram nas tasks 119–121.

- Gate: `ruff` + `mypy` + `pytest -q` (588 passed). tentativas_ate_verde: 1. O teste da CLI falhou antes (módulo `cli` ausente).
- Revisor: aprovado com ressalvas. Bloqueantes 0. Ressalvas 1: os ramos infra e refactor do mapa de estratégias ainda não têm fixture congelado; a prova fica nas tasks 120 e 121. O caso DE do teste de imutabilidade exercita as três asserções DE (exit 0).
- Evidence check da task 118 verde, sem `--entregas`.
- Commit pendente de acordo humano. `metrics/entregas.jsonl` não appendado (sem SHA).
