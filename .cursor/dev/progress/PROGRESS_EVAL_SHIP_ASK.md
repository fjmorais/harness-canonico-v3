# PROGRESS: EVAL_SHIP_ASK

> Memory bridge das iterações do Dev Loop. Atualizado após cada task concluída.

---

## Summary

| Metric | Value |
|---|---|
| **PROMPT File** | `.claude/dev/tasks/PROMPT_EVAL_SHIP_ASK.md` |
| **Started** | 2026-10-14 13:36 -0300 |
| **Last Updated** | 2026-10-14 13:47 -0300 |
| **Status** | COMPLETE |
| **Tasks Completed** | 9 / 9 |
| **Current Iteration** | 8 |
| **Mode** | afk (Config do PROMPT permanece `hitl`) |
| **Branch** | `feat/eval-ship-ask` |
| **SHA** | `22b72889bd560e40359a5fcd00d9269c98216b2c` |
| **Commit nesta corrida** | não |

---

## Iteration Log

### Iteration 1 — 2026-10-14 13:40

**Task:** Criar ADR 014 e a linha no índice. Ponteiro no topo da ADR 008.
**Status:** PASS
**Verification:** leitura dos três arquivos

**Key Decisions:**
- A pergunta humana mora na ADR 014. O restante da 008 continua aceito.

**Files Changed:**
- `docs/adr/014-eval-ship-ask.md`
- `docs/adr/008-kernel-eval-gate.md`
- `docs/adr/README.md`

### Iteration 2 — 2026-10-14 13:41

**Task:** Módulo puro `decision_for_run`.
**Status:** PASS
**Verification:** `python -m pytest tests/eval_gate/test_ship_gate.py -q`

**Key Decisions:**
- `None` e `0` seguem. `1` pergunta. Outro inteiro, inclusive bool, é erro.
- O módulo não lê rede nem judge.

**Files Changed:**
- `config/eval_gate/ship_gate.py`

### Iteration 3 — 2026-10-14 13:42

**Task:** `run` grava `.harness/eval-gate/last-run.json`. Path no `.gitignore`. Sem seed.
**Status:** PASS

**Files Changed:**
- `config/eval_gate/cli.py`
- `.gitignore`

### Iteration 4 — 2026-10-14 13:43

**Task:** CLI `ship-gate` com os três resultados.
**Status:** PASS
**Verification:** subprocess em arquivo temporário e stdin

**Key Decisions:**
- Ausente: `proceed` + `not_run`, exit 0.
- Exit 0: `proceed`, exit 0.
- Exit 1: `ask`, exit 2.

### Iteration 5 — 2026-10-14 13:43

**Task:** Waiver só com `continue` depois de um ask.
**Status:** PASS

**Key Decisions:**
- `stop` não chama o append. `continue` sem ask é erro e não grava.

**Files Changed:**
- `config/eval_gate/close.py`

### Iteration 6 — 2026-10-14 13:44

**Task:** Instrução no `harness-ship.md` e no espelho `.cursor/`.
**Status:** PASS

**Key Decisions:**
- As duas opções são Seguir e Encerrar. O passo não contém `git merge`.
- O judge fica fora deste passo.

**Files Changed:**
- `.claude/agents/workflow/harness-ship.md`
- `.cursor/agents/workflow/harness-ship.md`

### Iteration 7 — 2026-10-14 13:44

**Task:** Cheatsheet e a frase do Loop 3.
**Status:** PASS

**Files Changed:**
- `docs/eval-gate-cheatsheet.md`
- `sketch/harness-evolution/plan.md`
- `sketch/harness-evolution/passo-a-passo.md`
- `sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md`

### Iteration 8 — 2026-10-14 13:46

**Task:** Testes de arquivo ausente, exit 0 e exit 1. Judge e `evidence-gate check` intocados.
**Status:** PASS
**Verification:** `python -m pytest tests/eval_gate -q` → 0 (46 passed). `python -m ruff check config/eval_gate tests/eval_gate` → 0.

---

## Blockers

| Blocker | Iteration | Resolution |
|---|---|---|
| - | - | - |

---

## Architecture Decisions

1. **Pergunta só no exit 1 do `run`:** run ausente e exit 0 seguem. O judge não dispara a pergunta.
2. **Waiver:** `eval_ship.decision=continue` só depois do ask. Encerrar não grava sucesso.

---

## Exit Criteria Status

| Criterion | Status | Last Checked |
|---|---|---|
| `python -m pytest tests/eval_gate -q` sai 0 | ✅ | 2026-10-14 13:46 (46 passed) |
| `python -m ruff check config/eval_gate tests/eval_gate` sai 0 | ✅ | 2026-10-14 13:46 |
| last-run ausente: `ship-gate` sai 0 e imprime `not_run` | ✅ | 2026-10-14 13:47 |
| last-run exit 1: `ship-gate` sai 2 e imprime `ask` | ✅ | 2026-10-14 13:47 |
| last-run exit 0: `ship-gate` sai 0 e imprime `proceed` | ✅ | 2026-10-14 13:47 |
| ADR 014 existe e a ADR 008 aponta para ela | ✅ | 2026-10-14 13:46 |
| `harness-ship.md` tem as duas opções e o passo não contém `git merge` | ✅ | 2026-10-14 13:47 |

---

*Dev Loop — memory bridge para recovery de sessão*
