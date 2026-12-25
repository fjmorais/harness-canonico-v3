# Judge e call site no build

**Status:** done  
**Blocked by:** tasks/eval-gate/118-cli-run-report.md

## What to build

O agent de judge avalia a entrega numa sessão limpa: recebe o diff e a rubrica, grava o veredito e não corrige código. O build o chama depois do run, em passo opcional. Falha do agent ou diff ausente não derruba o build. O veredito não entra na suíte nem trava o ship. Os dois runtimes recebem o mesmo agent.

## Acceptance criteria

- [x] O agent declara sessão limpa, model inherit, pacote diff+rubrica e veredito em arquivo — tested by: `tests/eval_gate/test_wiring.py::test_eval_judge_packet_and_verdict`
- [x] O build cita o judge depois do run, fail-soft — tested by: `tests/eval_gate/test_wiring.py::test_harness_build_calls_judge_fail_soft`
- [x] O espelho do outro runtime repete a mesma instrução — tested by: `tests/eval_gate/test_wiring.py::test_eval_judge_mirrored`
- [x] O texto do agent não exige OpenRouter nem bloqueio de ship — tested by: `tests/eval_gate/test_wiring.py::test_eval_judge_does_not_block_ship`

## Notes

Decisões 11 e 12. Não é o adversarial-judge nem o revisor. Não criar o template eval-runner: a suíte é a CLI. Vereditos: aprovado, ressalvas, bloqueado. Segunda escrita substitui o arquivo.

- Gate: `pytest -q` (605 passed). tentativas_ate_verde: 1. O teste falhou antes (agent ausente e build sem o `run`).
- Revisor: aprovado. Bloqueantes 0. Ressalvas 0. O agent não tem tool de edição de código. Sem OpenRouter. Não bloqueia o ship.
- Evidence check da task 122 verde, sem `--entregas`.
- Commit pendente de acordo humano. `metrics/entregas.jsonl` não appendado (sem SHA).
