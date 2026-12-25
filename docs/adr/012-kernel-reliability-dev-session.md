# ADR 012 — Kernel reliability-gate (Dev Loop durável)

Supersedida em parte por ADR 019 — pipeline e fluxo do projeto também lembram o passo e perguntam na volta. O Dev Loop e a trava das três falhas continuam nesta ADR.

- **Status:** Aceita
- **Data:** 2026-10-14
- **Decisores:** mantenedores do Agent Harness Canônico
- **Contexto:** ship `reliability-dev-session` (PRD `02-prd.md`, harness `03-harness.md`)

## Contexto

O Dev Loop retomava a task pelo `PROGRESS.md` e pelos itens `[x]`. Um shell
destrutivo no meio da task não deixava checkpoint. O `circuit_breaker` do
executor conta ausência de progresso. O agent-policies freia o Bash. Nenhum
dos dois lembra o side effect já disparado.

## Decisão

1. Um kernel só: `reliability-gate` (`reliability-gate.yaml` +
   `config/reliability_gate/` + CLI `check|record|status|skip|rerun|reset`).
   Dev Loop durável. Não fundir com agent-policies, evidence-gate nem com o
   `circuit_breaker` de ausência de progresso.
2. O checkpoint fica depois do side effect: `pending` antes do shell,
   `committed` no exit 0. Outro exit deixa `pending`. `cleared` volta a
   permitir execução. A última linha vale.
3. O ledger é `.claude/dev/progress/LEDGER_{NOME}.jsonl`, append-only, com
   hashes, `pattern_id`, status e timestamps. Sem a linha de comando.
4. Três falhas consecutivas de `/validar` na mesma task abrem o breaker. Uma
   passagem zera. `reset` fecha. `--resume` não escolhe `skip`, `rerun` nem
   `reset` e não zera o contador.
5. Lock do sistema operacional só em `check` + gravação de `pending`. O shell
   fica fora. Teto de 2097152 bytes, sem rotação. Ledger ilegível ou pending
   que não grava é fail closed (exit 2, shell não corre).
6. Install foundation copia `reliability-gate.yaml` (`kind: copy`, sem
   `seed`). O pacote viaja na cópia de `config/`. Sem diretório
   `.harness/reliability-gate/`. Sem hook novo.

### WON'T deste loop

- Hook novo
- Agent “reliability officer”
- Seed de `.harness/reliability-gate/`
- Rotação ou expiração do ledger
- Chamar agent-policies a partir deste pacote
- Unificar com o `circuit_breaker` de ausência de progresso
- Comando cru, secret ou PII no ledger, no stdout ou no stderr
- Recovery de pipeline de dados ou do fluxo SDD
- Snapshot do workspace

## Consequências

- O chamador só executa o shell quando o exit é 0 e `action` é `run`.
- `hitl` e `afk` param em `ask`. O humano decide `skip` ou `rerun`.
- O filho recebe o contrato. Não recebe um ledger semeado.
- Apagar uma linha `committed` reabriria o efeito. O teto bloqueia em vez de
  descartar histórico.

## Impacto em SI/LGPD

SI **a**. Sem `[AVISO_LGPD]`. Sem cofre. O checkpoint guarda hashes,
`pattern_id`, status e timestamps. Honesty §1.3: o JSONL é local e forjável.
Exit 0 não prova ausência de PII e não substitui o freio do agent-policies.
