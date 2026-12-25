# reliability-gate — cheatsheet (1 página)

Kernel de **side effect do Dev Loop**. Lembra o que já foi disparado no meio de
uma task. Não executa shell, não abre rede e não cria hook.

## CLI

```bash
python -m config.reliability_gate check \
  --prompt PROMPT --task-line LINHA --pattern-id ID --command "..."
```

Verbos: `check`, `record`, `status`, `skip`, `rerun`, `reset`.

Contrato default: `reliability-gate.yaml` (`version: 1`, `cap_bytes: 2097152`,
`validar_failures: 3`). Opcionais: `--ledger` e `--contract`.

`record --status pending|committed` grava o side effect.
`record --breaker fail|pass` grava o contador de `/validar` e não pede
`--command`. `reset` e `status` usam `--prompt` e `--task-line`.
`status` lista hashes, `pattern_id` e status. Não imprime o comando.

| Exit | Stdout | Quando |
|---|---|---|
| 0 | `{"ok": true, "action": "run"}` | Chave ausente ou `cleared`, breaker fechado, pending coube |
| 0 | `{"ok": true, "action": "skip"}` | Última linha `committed`, ou `skip` humano |
| 2 | `{"ok": false, "action": "ask", "reason": "pending"}` | Resume com efeito no meio |
| 2 | `reason: breaker` | Três falhas consecutivas de `/validar` |
| 2 | `reason: cap` | O próximo append passaria do teto |
| 2 | `reason: io` | Ledger existente ilegível ou pending que não grava |

Só `action: run` autoriza o shell. `skip` também sai 0 e não executa.

## Ledger

`.claude/dev/progress/LEDGER_{NOME}.jsonl`, mesmo `{NOME}` de
`PROGRESS_{NOME}.md`. Append-only. A última linha vale. `cleared` equivale a
ausente. `rerun` acrescenta `cleared` sem truncar. `skip` acrescenta
`committed` sem rodar.

Payload: hashes, `pattern_id`, status, timestamps. Sem comando cru, sem secret
e sem PII.

## Lock e fail closed

Lock exclusivo do sistema operacional só em `check` + gravação de `pending`.
O shell fica fora. O lock cai com o processo. Arquivo ausente é a primeira
execução (`run`). Ledger ilegível, falha ao gravar `pending`, ou append acima
de 2097152 bytes → exit 2, **fail closed**, sem rotação.

## Ortogonalidade

O agent-policies continua o freio do shell (`deny`, `pr`, `ask`). Este kernel
não importa esse pacote e não entra no hook. O `circuit_breaker` de ausência
de progresso do executor é outro contador. Sem hook novo. Sem agent
“reliability officer”. Sem seed e sem `.harness/reliability-gate/`.

Honesty §1.3: o JSONL é local e forjável. Exit 0 não prova ausência de PII e
não substitui o freio.

## Pipeline e fluxo

O mesmo gesto vale fora do Dev Loop. O texto do comando não entra. A trava
de três `/validar` continua só no Dev Loop. `record --breaker` nesses
cadernos não grava.

```bash
python -m config.reliability_gate check \
  --scope pipeline --project PROJETO --stage ETAPA --pattern-id ID
python -m config.reliability_gate check \
  --scope fluxo --project SLUG --stage fase-N --pattern-id ID
```

Cadernos: `LEDGER_PIPELINE_{PROJETO}.jsonl` e `LEDGER_FLUXO_{SLUG}.jsonl`,
ao lado do ledger do Dev Loop. Exit 2 com `pending` pergunta. `skip` e
`rerun` só acontecem quando a pessoa chama esses verbos. Sem hook.
