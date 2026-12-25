# PROMPT: EVAL_SHIP_ASK

> Quando `python -m config.eval_gate run` sai 1, o harness-ship para e pergunta ao humano se segue o ship com waiver ou se encerra. Campo ausente e exit 0 não perguntam. Sem git merge.

---

## Goal

O fechamento do ship consulta o exit do `run` já executado neste fluxo. Exit 1 produz uma pergunta humana de duas opções. Exit 0 e run ausente seguem sem pergunta. O veredito do `eval-judge` continua fail-soft.

---

## Quality Tier

**Tier:** production

---

## Context

Decisões fechadas com o humano em 2026-10-14:

- Gatilho: somente `python -m config.eval_gate run` com exit 1 (divergência ou suíte vazia).
- “Seguir mesmo assim” significa continuar o `harness-ship` e gravar waiver na linha de entrega. Não executar `git merge`.
- Se o eval não rodou, não perguntar. Campo `eval.matched` / `eval.total` ausente não é gatilho.
- Veredito do `eval-judge` não dispara a pergunta e não trava o ship (WON'T da ADR 008 permanece para o judge).
- `Makefile` continua fora. Não criar alvo `make test`.

Estado atual:

- ADR 008, decisão 5: o close grava o par; o `evidence-gate check` não exige o campo; o `collect` não executa o eval.
- `config/eval_gate/close.py` só anexa `eval.matched` e `eval.total`.
- `harness-build.md` roda `python -m config.eval_gate run` e depois o judge fail-soft.
- `harness-ship.md` ainda não consulta esse exit.
- WON'T da ADR 008 inclui “Bloqueio de ship pelo veredito” e “Seed e diretório `.harness/eval-gate`”. Esta entrega não bloqueia pelo veredito. Pode gravar um last-run gitignored, sem seed, autorizado pela ADR nova.

Contrato do gate:

- `run` passa a gravar `.harness/eval-gate/last-run.json` com `{"exit": 0}` ou `{"exit": 1}`. Arquivo gitignored. Ausente significa “não rodou”.
- CLI nova: `python -m config.eval_gate ship-gate`.
  - Sem arquivo: stdout `{"action":"proceed","reason":"not_run"}`, exit 0.
  - `exit` 0: stdout `{"action":"proceed"}`, exit 0.
  - `exit` 1: stdout `{"action":"ask"}`, exit 2.
- No `ask`, o agent do `harness-ship` para e pergunta, nos dois modos hitl e afk. Não escolhe sozinho.
  - Seguir: grava na linha de entrega `eval_ship: {"decision": "continue"}` e o ship continua.
  - Encerrar: não grava waiver de sucesso e o ship para. Exit do fluxo de ship fica não-zero.
- `evidence-gate check` continua sem exigir `eval` nem `eval_ship`.
- SI: não logar diff, veredito, secret nem PII. No máximo exit e action.

ADR 014 registra isso. No topo da ADR 008, uma linha: a parte “run exit 1 no ship pede humano” fica na ADR 014. O restante da 008 continua aceito, inclusive judge fail-soft e sem Makefile.

Espelhar `.claude/` e `.cursor/` nos agents e no PROMPT. Não fazer commit.

---

## Tasks (Prioritized)

### 🔴 RISKY

- [x] Criar `docs/adr/014-eval-ship-ask.md` e a linha no `docs/adr/README.md`. Ponteiro de uma linha no topo da ADR 008.
- [x] Módulo puro `config/eval_gate/ship_gate.py`: `decision_for_run(exit_code: int | None) -> proceed | ask`. `None` e `0` seguem. `1` pergunta. Outro inteiro é erro. Sem rede e sem ler o judge.

### 🟡 CORE

- [x] `run` grava `.harness/eval-gate/last-run.json`. Acrescentar o path no `.gitignore`, no estilo de `.harness/budget/`. Sem seed no install.
- [x] CLI `ship-gate` com os três resultados acima. Testes de stdin/arquivo temporário, sem suíte golden real.
- [x] Waiver: função que só aceita `eval_ship.decision == "continue"` depois de um ask. `"stop"` não chama o append de entrega de sucesso. Teste cobre os dois.
- [x] Instrução no `harness-ship.md` (e espelho `.cursor/`): depois da revalidação do evidence-gate, rodar `python -m config.eval_gate ship-gate`. Se `ask`, apresentar as duas opções e parar até a resposta humana. Sem git merge. Judge fora deste passo.
- [x] Atualizar `docs/eval-gate-cheatsheet.md` e a frase do Loop 3 em `sketch/harness-evolution/plan.md`, `passo-a-passo.md` e `INVENTARIO-E-EVOLUCAO-HARNESS.md`. A ressalva do judge e do `make test` permanece. O texto novo diz que exit 1 do `run` pergunta no ship.

### 🟢 POLISH

- [x] Teste do script/CLI: arquivo ausente, exit 0 e exit 1.
- [x] Não alterar o comportamento do `eval-judge` nem do `evidence-gate check`.

---

## Exit Criteria

- [x] `python -m pytest tests/eval_gate -q` sai 0
- [x] `python -m ruff check config/eval_gate tests/eval_gate` sai 0
- [x] Arquivo last-run ausente: `python -m config.eval_gate ship-gate` sai 0 e imprime `not_run`
- [x] last-run com exit 1: `ship-gate` sai 2 e imprime `ask`
- [x] last-run com exit 0: `ship-gate` sai 0 e imprime `proceed`
- [x] ADR 014 existe e a ADR 008 aponta para ela
- [x] `harness-ship.md` contém as duas opções humanas e não contém `git merge` nesse passo

---

## Progress

**Status:** COMPLETE

**Branch:** `feat/eval-ship-ask`

**Execução:** afk. O bloco Config abaixo continua `mode: hitl`; o humano escolheu afk nesta corrida. Sem commit.

| Iteration | Timestamp | Task Completed | Key Decision | Files Changed |
|---|---|---|---|---|
| 1 | 2026-10-14 13:40 | ADR 014 + ponteiro na 008 | Exit 1 pergunta; o resto da 008 permanece | `docs/adr/014-eval-ship-ask.md`, `008`, `README.md` |
| 2 | 2026-10-14 13:41 | `decision_for_run` | None e 0 seguem; 1 pergunta; outro inteiro é erro | `config/eval_gate/ship_gate.py` |
| 3 | 2026-10-14 13:42 | last-run gitignored | Sem seed no install | `.gitignore`, `cli.py` |
| 4 | 2026-10-14 13:43 | CLI `ship-gate` | not_run / proceed / ask | `cli.py`, `tests/eval_gate/test_ship_gate.py` |
| 5 | 2026-10-14 13:43 | Waiver continue | stop não anexa a linha | `config/eval_gate/close.py` |
| 6 | 2026-10-14 13:44 | Instrução do harness-ship | Duas opções; o passo não cita git merge | `harness-ship.md` nos dois runtimes |
| 7 | 2026-10-14 13:44 | Cheatsheet e Loop 3 | Exit 1 pergunta; judge e make test permanecem | `docs/eval-gate-cheatsheet.md`, `sketch/harness-evolution/` |
| 8 | 2026-10-14 13:46 | Testes dos três exits | Arquivo temporário e stdin; judge intocado | `tests/eval_gate/` |

---

## Config

```yaml
mode: hitl
quality_tier: production
max_iterations: 20
max_retries: 2
circuit_breaker: 3
small_steps: true
feedback_loops:
  - python -m pytest tests/eval_gate -q
```

---

## Notes

- Suíte vazia já faz o `run` sair 1. Isso só pergunta se esse `run` tiver sido executado e o last-run existir. O ship não dispara `run` sozinho.
- Segundo extract de memória não entra nesta task.
- Loop 8 fora.

---

## References

- `docs/adr/008-kernel-eval-gate.md`
- `config/eval_gate/cli.py`
- `config/eval_gate/close.py`
- `.claude/agents/workflow/harness-build.md`
- `.claude/agents/workflow/harness-ship.md`
