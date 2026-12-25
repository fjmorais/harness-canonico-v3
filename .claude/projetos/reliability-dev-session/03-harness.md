# Reliability dev-session — Decisões de Harness

Slug: `reliability-dev-session`  
Branch: `feat/reliability-dev-session`  
Data: 2026-10-13  
PRD: `02-prd.md`  
Judge: grill (b) + PRD (b) pulados — sem `01b-judge.md` / `02b-judge.md`  
Plano confirmado pelo humano em 2026-10-13.

> Este ship evolui o canônico (framework). Não cria `.claude/` de produto-filho.
> CONTEXT_REBIND não se aplica. Implementação fica para `/to-tasks` → `harness-build`.

## Invariantes (sempre valem)

- Um kernel local, uma autoridade para o ledger. O agent-policies continua o freio do shell
- O chamador só executa o shell quando o exit é 0 e `action` é `run`
- `hitl` e `afk` param em `ask`. `--resume` não escolhe `skip`, `rerun` nem `reset`
- SI **a**. O ledger, o stdout e o stderr não carregam a linha de comando, secret nem PII
- Sem agent “reliability officer”. Sem hook novo
- O `circuit_breaker` já existente no executor (ausência de progresso) permanece. O breaker deste kernel conta falhas consecutivas de `/validar` na mesma task
- Espelho `.claude/` ↔ `.cursor/` na mesma sessão em que o build editar agent. Este plano não edita agent agora
- Commit e push só com acordo explícito
- §1.3: o JSONL é local e forjável. Exit 0 não prova ausência de PII e não substitui o freio do agent-policies

## Naming fechado no architect

| Item | Escolha | Motivo |
|---|---|---|
| CLI | `python -m config.reliability_gate` com `check`, `record`, `status`, `skip`, `rerun`, `reset` | Grill: seis verbos. Stdout JSON. Contrato default `reliability-gate.yaml` |
| Contrato | `reliability-gate.yaml` na raiz | `version: 1`, `cap_bytes: 2097152`, `validar_failures: 3` |
| Pacote | `config/reliability_gate/` | Load, ledger, lock e CLI. Sem rede |
| Ledger | `.claude/dev/progress/LEDGER_{NOME}.jsonl` | Mesmo `{NOME}` de `PROGRESS_{NOME}.md`. Append-only. Última linha vale |
| Testes | `tests/reliability_gate/` | Exit, JSON e ausência do comando cru. O install não copia `tests/` |
| Docs | `docs/reliability-gate-cheatsheet.md` | Uma página: ortogonalidade, fail closed, sem hook |
| ADR | `docs/adr/012-kernel-reliability-dev-session.md` | Só o nome neste plano. O arquivo nasce no build |
| Estado | nenhum seed | Gitignore de `LEDGER_*.jsonl` em `.claude/dev/progress/` e `.cursor/dev/progress/` |

Argumentos da chave, nos verbos que identificam um side effect (`check`, `record --status`, `skip`, `rerun`): `--prompt`, `--task-line`, `--pattern-id`, `--command`. Opcionais: `--ledger`, `--contract`.

`record --status pending|committed` grava o side effect. `record --breaker fail|pass` grava o contador de `/validar` e não pede `--command`. `reset` e `status` identificam a task com `--prompt` e `--task-line`. `status` lista hashes, `pattern_id` e status. Não imprime o comando.

Exits: 0 com `{"ok": true, "action": "run"|"skip"}`; 2 com `{"ok": false, "action": "ask", "reason": "pending"|"breaker"|"cap"|"io"}`.

Lock exclusivo só em `check` + gravação de `pending`. O shell fica fora do lock.

## Gate de redundância

| Candidato | Cobertura | Decisão |
|---|---|---|
| `dev-loop-executor` | Executa o PROMPT, grava `PROGRESS.md`, resume por `[x]` | Não lembra side effect no meio da task. Permanece o chamador da CLI |
| `circuit_breaker` do executor | Para se não houver progresso em N loops | Outro contador. Este kernel não o substitui |
| `agent-policies` | `deny`, `pr` e `ask` no texto do Bash | Continua na frente do shell. O ledger não autoriza e não entra no hook |
| `evidence-gate` | Prova de aceite da task | Não é checkpoint de side effect. Permanece ortogonal |

O mapa de escalação em `.claude/agents/README.md` não tem agente de reliability. O PRD veta agent “reliability officer”. O plano não cria agent.

## Mapa decisão → artefato → pilar

| Decisão | Artefato | Pilar | Quem lê |
|---|---|---|---|
| Teto, limite de falhas | `reliability-gate.yaml` | validação | loader + pytest |
| CLI, exits, lock, ledger | `config/reliability_gate/` | validação | executor e pytest |
| Chamada antes do shell e registro de `/validar` | `.claude/agents/dev/dev-loop-executor.md` e o espelho `.cursor/` | execução | executor, no build |
| Resume com ledger e breaker | `DEV-LOOP.md` | estado | humano + próximo agente |
| Gitignore do JSONL | `.gitignore` | estado | git |
| Foundation sem seed | item `reliability-gate.yaml` no `stack_map` | ferramentas | `/install-harness` |
| Ortogonalidade | `docs/reliability-gate-cheatsheet.md` | estado | humano + próximo agente |
| ADR 012 | `docs/adr/012-kernel-reliability-dev-session.md` | estado | humano + agent |
| Menção no guia do canônico | `CLAUDE.md` / `AGENTS.md` no ship | estado | próximo agente |

## O que o architect NÃO gera agora

YAML, pacote, testes, cheatsheet, ADR, gitignore, entrada no `stack_map`, texto no executor e texto em `CLAUDE.md` ficam para `/to-tasks` → `harness-build`. Este arquivo é o contrato do plano. Nenhum kernel nasce neste turno.

### Agentes criados neste turno

Nenhum arquivo de agent.

### Agents e commands a estender no build

`dev-loop-executor` nos dois runtimes: chamar a CLI em volta do shell `deny` / `pr` / `ask`, registrar o resultado de `/validar`, e parar em `ask` nos modos `hitl` e `afk`. Sem command novo.

### Rules

Nenhuma rule nova. A cheatsheet carrega a ortogonalidade.

### KBs

Nenhum KB novo.

### Skills

Nenhuma skill nova.

### Settings / hooks

Nenhum hook novo. `PreToolUse` (Claude) e `beforeShellExecution` (Cursor) do agent-policies continuam no Bash. `.claude/settings.json` não muda.

### Install

Foundation always-on. O build acrescenta o item `reliability-gate.yaml` no `stack_map`. O pacote viaja na cópia já existente de `config/`. Sem `seed: true`. Sem diretório `.harness/reliability-gate/`. Sem entrada nova de `tests/`.

## O que não entra neste loop

- Recovery de pipeline e do fluxo SDD
- Snapshot do workspace
- Edit, Write e git da branch de trabalho no ledger
- Hook novo ou ledger dentro do hook do agent-policies
- Comando cru, secret ou PII no ledger e no stdout
- Rotação e seed do ledger
- Substituir o `circuit_breaker` de ausência de progresso do executor
- Agent “reliability officer”
- Rate limit ou quota por usuário
- Pipeline, Medallion, AI-DEV-KIT e cofre de secrets
- Rebind de `CLAUDE.md` para produto-filho

## Próximo passo

Rode `/to-tasks` para fatiar o PRD em tasks locais (`tasks/reliability-dev-session/`). Depois diga `harness-build` para implementar. `/to-issues` não se aplica: o remote é Azure DevOps e o fluxo deste canônico usa tasks locais.
