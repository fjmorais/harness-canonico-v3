# PROGRESS: BUDGET_OVERRUN_ASK

> Memory bridge das iterações do Dev Loop. Atualizado após cada task concluída.

---

## Summary

| Metric | Value |
|---|---|
| **PROMPT File** | `.cursor/dev/tasks/PROMPT_BUDGET_OVERRUN_ASK.md` |
| **Started** | 2026-10-14T14:04-03 |
| **Last Updated** | 2026-10-14T14:16-03 |
| **Status** | COMPLETE |
| **Tasks Completed** | 9 / 9 |
| **Current Iteration** | 8 |
| **Mode** | afk (Config do PROMPT permanece hitl) |
| **Exit** | EXIT_COMPLETE (0) |

---

## Iteration Log

### Iteration 1 — 2026-10-14T14:10-03

**Task:** ADR 015 e ponteiro na ADR 009
**Status:** PASS
**Verification:** arquivos existem; a 009 aponta para a 015

**Key Decisions:**
- A recusa do prompt seguinte vale só na opção parar.
- Tetos 320/480 e 560/960 não foram revertidos.

**Files Changed:**
- `docs/adr/015-budget-overrun-ask.md`
- `docs/adr/009-kernel-budget-gate.md`
- `docs/adr/README.md`

### Iteration 2 — 2026-10-14T14:10-03

**Task:** Função pura da decisão de estouro
**Status:** PASS
**Verification:** `decide_overrun` sem rede e sem arquivo

**Key Decisions:**
- Sem carimbo no teto: `ask`, sem soma.
- Com carimbo: `allow`, consome, soma uma vez. O YAML não muda.

**Files Changed:**
- `config/budget_gate/overrun.py`
- `config/budget_gate/decision.py`
- `config/budget_gate/allow_once.py`
- `config/budget_gate/paths.py`

### Iteration 3 — 2026-10-14T14:12-03

**Task:** `hook_entry` comando `prompt`
**Status:** PASS
**Verification:** pytest do hook

**Key Decisions:**
- Allow sai 0. Ask imprime o JSON e sai 0. `--stop` sai 2 sem soma.
- Engine quebrado continua exit 0 sem soma.

**Files Changed:**
- `config/budget_gate/hook_entry.py`

### Iteration 4 — 2026-10-14T14:12-03

**Task:** CLI `allow-once`
**Status:** PASS
**Verification:** segundo carimbo substitui `granted_at`

**Key Decisions:**
- O arquivo é `.harness/budget/allow-once`, só com `granted_at`.
- Falha de escrita da CLI sai 1. O fail open do prompt permanece no hook.

**Files Changed:**
- `config/budget_gate/cli.py`

### Iteration 5 — 2026-10-14T14:14-03

**Task:** Testes de teto, carimbo e minutos
**Status:** PASS
**Verification:** `python -m pytest tests/budget_gate -q` → 51 passed, exit 0

**Files Changed:**
- `tests/budget_gate/test_overrun_ask.py`
- testes de hook, sessão, slug e eventos

### Iteration 6 — 2026-10-14T14:12-03

**Task:** Hooks Cursor e Claude
**Status:** PASS
**Verification:** os dois scripts deixam o stdout passar e só saem 2 se o Python sair 2

**Files Changed:**
- `.cursor/hooks/budget_gate_before_submit.sh`
- `.claude/hooks/budget_gate_user_prompt.sh`

### Iteration 7 — 2026-10-14T14:13-03

**Task:** Cheatsheet e frase do Loop 4
**Status:** PASS

**Key Decisions:**
- O texto novo diz que o estouro pergunta.
- A ressalva de moeda e “recusar não impede merge” permanece.

**Files Changed:**
- `docs/budget-gate-cheatsheet.md`
- `sketch/harness-evolution/plan.md`
- `sketch/harness-evolution/passo-a-passo.md`
- `sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md`

### Iteration 8 — 2026-10-14T14:14-03

**Task:** Mensagem humana e ausência de Makefile
**Status:** PASS
**Verification:** a mensagem cita seguir e parar, não cita o texto do prompt e os arquivos novos não trazem “teto de token”

---

## Blockers

| Blocker | Iteration | Resolution |
|---|---|---|
| Fetch no sandbox devolveu 403 do proxy | 0 | Retry com rede passou. HEAD igual a `origin/master`. Branch de trabalho mantida. |
| Primeiro pytest escreveu 4 linhas em `alpha/fluxo/events.jsonl` | 5 | Linhas das 17:13 UTC removidas. As 3 linhas anteriores (16:58 UTC) ficaram. |

---

## Architecture Decisions

1. **Ask no teto:** sem carimbo a ação é `ask` e o ledger não soma.
2. **Uma passagem:** `allow-once` grava um carimbo; a decisão seguinte no teto consome e soma uma vez.
3. **Parar:** exit 2, sem soma, carimbo intacto se existir.

---

## Exit Criteria Status

| Criterion | Status | Last Checked |
|---|---|---|
| pytest `tests/budget_gate -q` | ✅ 51 passed | 2026-10-14T14:15-03 |
| ruff nos `.py` (shell fora) | ✅ | 2026-10-14T14:15-03 |
| No teto, sem carimbo, ação ask e ledger parado | ✅ | 2026-10-14T14:15-03 |
| allow-once + prompt no teto passa uma vez e o carimbo some | ✅ | 2026-10-14T14:15-03 |
| ADR 015 e ponteiro na 009 | ✅ | 2026-10-14T14:16-03 |
| Arquivo novo sem “teto de token” | ✅ | 2026-10-14T14:15-03 |
| Sem commit | ✅ | 2026-10-14T14:16-03 |

---

*Dev Loop — memory bridge para recovery de sessão*
