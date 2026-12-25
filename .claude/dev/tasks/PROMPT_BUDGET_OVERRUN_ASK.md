# PROMPT: BUDGET_OVERRUN_ASK

> No estouro de turns ou minutos, o hook pergunta ao humano. Seguir deixa este prompt passar uma vez, sem mudar o teto. Parar recusa este prompt. Sem contador de token.

---

## Goal

Com a sessão ou o slug já no teto de turns ou de minutos, o próximo prompt não é recusado em silêncio. O hook pede uma decisão humana: seguir uma vez ou parar. O teto do `budget-gate.yaml` não muda.

---

## Quality Tier

**Tier:** production

---

## Context

Decisões fechadas com o humano em 2026-10-14:

- Métricas: só turns e minutos. Token fica de fora. Não criar teto de token nem campo de moeda.
- Seguir: este prompt passa uma vez. O teto não muda. O próximo estouro pergunta de novo.
- Parar: recusar este prompt, exit 2, como hoje. O humano ajusta e tenta de novo. Não zerar o ledger.
- Fail open do engine permanece: falha de leitura ou comando desconhecido deixa o prompt passar e não soma.

Estado já na working tree, não reverter:

- `budget-gate.yaml`: sessão 320/480, slug 560/960, soft 0.8.
- ADR 009, decisão 2, já descreve esses tetos.
- Testes de teto em `tests/budget_gate/` já usam 320 e 560.

Hoje `config/budget_gate/hook_entry.py` no comando `prompt` sai 2 quando `decision.allow` é falso. O script `.cursor/hooks/budget_gate_before_submit.sh` transforma esse 2 em recusa. Não há pergunta.

Contrato novo:

- Abaixo do teto: allow, soma, exit 0. Igual a hoje.
- No teto ou acima, sem concessão: não soma. Ação `ask`. O hook escreve no stdout um JSON `{"permission":"ask","user_message":"...","agent_message":"..."}` e sai 0, para o Cursor mostrar a pergunta. A mensagem cita as duas opções: seguir uma vez, ou parar.
- Parar, se o Cursor negar o ask ou se o teste simular a recusa: exit 2, sem soma.
- Seguir uma vez: um carimbo em `.harness/budget/allow-once`, gitignored junto com o resto de `.harness/budget/`. A CLI `python -m config.budget_gate allow-once` grava o carimbo. A próxima decisão no teto consome o carimbo, permite o prompt, soma uma vez e não altera `max_turns` nem `max_minutes`. Sem carimbo, o estouro seguinte volta a perguntar.
- O hook não grava o texto do prompt. SI nível b. Sem PII no carimbo: só `granted_at`.

ADR 015 registra a pergunta. Uma linha no topo da ADR 009 aponta para ela. A consequência “recusa o prompt seguinte” passa a valer só na opção parar. O restante da 009 continua aceito, inclusive sem token e fail open.

Espelhar o script de hook em `.claude/hooks/` se o gêmeo existir. Não fazer commit. Não incluir `.claude/projetos/alpha/fluxo/events.jsonl` (sujeira alheia nesta branch).

---

## Tasks (Prioritized)

### 🔴 RISKY

- [x] Criar `docs/adr/015-budget-overrun-ask.md` e a linha no `docs/adr/README.md`. Ponteiro de uma linha no topo da ADR 009.
- [x] Função pura da decisão de estouro: sem carimbo → `ask` e não soma; com carimbo → um allow, consome o carimbo, soma uma vez. Teto do YAML intocado. Sem rede.

### 🟡 CORE

- [x] `hook_entry` comando `prompt`: allow sai 0; ask imprime o JSON e sai 0; parar simulado sai 2. Engine quebrado continua exit 0 sem soma.
- [x] CLI `allow-once` grava o carimbo sob `.harness/budget/`. Segundo `allow-once` substitui o carimbo, não acumula passagem.
- [x] Testes: abaixo do teto soma; no teto sem carimbo não soma e a ação é ask; com carimbo passa uma vez e o próximo estouro volta a ask; minutos no teto seguem a mesma regra.
- [x] Atualizar `.cursor/hooks/budget_gate_before_submit.sh` para deixar passar o JSON de ask (exit 0) e só sair 2 na recusa. Espelhar o hook Claude se existir.
- [x] Cheatsheet `docs/budget-gate-cheatsheet.md` e a frase do Loop 4 em `sketch/harness-evolution/plan.md`, `passo-a-passo.md` e `INVENTARIO-E-EVOLUCAO-HARNESS.md`. A ressalva de token, moeda e “recusar não impede merge” permanece. O texto novo diz que o estouro pergunta.

### 🟢 POLISH

- [x] A mensagem humana não contém o texto do prompt nem contagem de token.
- [x] Não criar `Makefile` nem teto de token.

---

## Exit Criteria

- [x] `python -m pytest tests/budget_gate -q` sai 0
- [x] `python -m ruff check config/budget_gate tests/budget_gate .cursor/hooks/budget_gate_before_submit.sh` sai 0, ou o ruff só nos `.py` se o shell ficar de fora
- [x] No teto, sem carimbo, a decisão é ask e o ledger não incrementa
- [x] `python -m config.budget_gate allow-once` seguido de um prompt no teto permite uma vez e o carimbo some
- [x] ADR 015 existe e a ADR 009 aponta para ela
- [x] Nenhum arquivo novo menciona teto de token

---

## Progress

**Status:** COMPLETE

**Branch:** `feat/budget-overrun-ask`

**Run:** `--mode afk` (o Config do arquivo permanece `hitl`; o humano escolheu afk)

| Iteration | Timestamp | Task Completed | Key Decision | Files Changed |
|---|---|---|---|---|
| 1 | 2026-10-14T14:10-03 | ADR 015 + ponteiro na 009 | Recusa silenciosa só na opção parar | `docs/adr/015-budget-overrun-ask.md`, `docs/adr/009-kernel-budget-gate.md`, `docs/adr/README.md` |
| 2 | 2026-10-14T14:10-03 | Decisão pura do estouro | Sem carimbo pergunta; com carimbo permite uma vez | `config/budget_gate/overrun.py`, `config/budget_gate/decision.py` |
| 3 | 2026-10-14T14:12-03 | hook prompt ask/allow/stop | Ask sai 0 com JSON; parar sai 2 | `config/budget_gate/hook_entry.py` |
| 4 | 2026-10-14T14:12-03 | CLI allow-once | Segunda escrita substitui o carimbo | `config/budget_gate/allow_once.py`, `config/budget_gate/cli.py` |
| 5 | 2026-10-14T14:14-03 | Testes de teto, carimbo e minutos | Pytest 51 passed | `tests/budget_gate/` |
| 6 | 2026-10-14T14:12-03 | Hooks Cursor e Claude | JSON de ask passa; exit 2 só na recusa | `.cursor/hooks/budget_gate_before_submit.sh`, `.claude/hooks/budget_gate_user_prompt.sh` |
| 7 | 2026-10-14T14:13-03 | Cheatsheet e frase do Loop 4 | Estouro pergunta; ressalva de moeda permanece | `docs/budget-gate-cheatsheet.md`, `sketch/harness-evolution/` |
| 8 | 2026-10-14T14:14-03 | Mensagem sem texto de prompt | Sem Makefile | `config/budget_gate/hook_entry.py` |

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
  - python -m pytest tests/budget_gate -q
```

---

## Notes

- Os tetos 320/480 e 560/960 já estão no YAML e na ADR 009 desta working tree. Não voltar a 15/90 nem a 120/160.
- `.claude/projetos/alpha/fluxo/events.jsonl` não entra no commit deste loop.
- Loop 8 fora.

---

## References

- `docs/adr/009-kernel-budget-gate.md`
- `budget-gate.yaml`
- `config/budget_gate/hook_entry.py`
- `config/budget_gate/decision.py`
- `.cursor/hooks/budget_gate_before_submit.sh`
