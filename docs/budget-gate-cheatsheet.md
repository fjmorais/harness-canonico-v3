# budget-gate — cheatsheet (1 página)

Kernel de **contador local**. Conta prompts e minutos. Não é billing, não é
dólar por token e não escolhe modelo.

## Dois ledgers

| Ledger | Teto | Soft (80%) | Relógio |
|---|---|---|---|
| Sessão | 320 turns, 480 min | 256 / 384 | agora − `started_at` |
| Slug | 560 turns, 960 min | 448 / 768 | só trechos ativos |

A sessão zera no `sessionStart`. O slug acumula a vida toda. Estado em
`.harness/budget/` (gitignored): `session.json`, `active-slug`, `slugs/{slug}.json`.

## CLI

```bash
python -m config.budget_gate check
python -m config.budget_gate status
python -m config.budget_gate allow-once
```

`check` e `status` só leem. `--slug` escolhe qual ledger ler. Não cria arquivo e
não ativa o slug. Não há verbo `reset` nem `activate`. `check` sai 1 se já
estourou. `status` sai 0. `allow-once` grava `.harness/budget/allow-once` com
`granted_at` e não altera `max_turns` nem `max_minutes`. Um segundo `allow-once`
substitui o carimbo.

## Hook

Quem soma é o hook, e só quando o prompt vai passar. Abaixo do teto, soma e
sai 0. No teto, sem carimbo, não soma: a ação é `ask` e o stdout pede para
seguir uma vez ou parar. Parar recusa este prompt (exit 2) e não zera o
ledger. Seguir grava o carimbo; a próxima decisão no teto consome, soma uma
vez e o estouro seguinte pergunta de novo. Fail open se o engine falhar.
`failClosed` falso. Sem mutex.

Eventos `budget_warning` e `budget_exhausted`, uma vez por ledger e por
métrica. Payload: `ledger`, `metric`, `value`, `limit`. Sem texto de prompt.

## Ortogonalidade

Não entra em `/validar`, no `collect` do evidence-gate, no `run` do eval-gate
nem no guard do agent-policies. O `check` do evidence-gate não exige
`custo_estimado`. O `/scorecard` mostra o par de inteiros ou declara sem dado.

## SI

Nível b. Sem PII, sem secret, sem texto de prompt no ledger, no evento, no
carimbo ou no log. O carimbo só tem `granted_at`. §1.3: o JSON local é
forjável. Recusar o prompt não impede merge. Sem moeda e sem dólar por token.
