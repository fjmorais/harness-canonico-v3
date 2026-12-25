# Reliability dev-session — Grill & Requisitos

Slug: `reliability-dev-session`  
Branch: `feat/reliability-dev-session`  
Grill fechado em: 2026-10-13  
Define fechado em: 2026-10-13  
SI: **a** · Tipo: **e** (evolução do framework canônico, sem pipeline)  
Fontes: `00-ideia.md`, sessão `/grill-me` e define de 2026-10-13, `sketch/harness-evolution/plan.md` (Loop 7), `INVENTARIO-E-EVOLUCAO-HARNESS.md` §6.5, `DEV-LOOP.md`, `agent-policies.yaml`

Decisões 1–14 fechadas. Não reabrir. ADR 012 não foi criado. O kernel não foi implementado.

## Contexto (da sessão /grill-me)

### Problema

O Dev Loop recupera a task pelo `PROGRESS.md` e pelo `--resume`, que pula o que já está `[x]`. Um crash no meio da task, depois de um shell destrutivo, não tem memória do efeito. O retry pode repetir o side effect. A regra de parar após 3 falhas de `/validar` na mesma task é manual.

O problema é recovery de sessão de dev. Recovery de pipeline fica de fora.

### Usuários

- **Operador do Dev Loop.** Precisa retomar o PROMPT depois de um crash sem repetir shell `deny`, `pr` ou `ask` que já terminou em exit 0, e precisa decidir `skip` ou `rerun` quando o efeito ficou incerto.
- **dev-loop-executor.** Precisa, só pelo exit e pelo JSON, saber se roda, se pula ou se para.
- **Mantenedor do canônico.** Precisa de contrato YAML, pacote em `config/`, testes no canônico e install foundation no formato dos kernels já shipados, sem seed do ledger.

### Objetivos (MoSCoW)

**MUST:**

- Contrato `reliability-gate.yaml` na raiz com `version: 1`, `cap_bytes: 2097152` e `validar_failures: 3`
- Pacote `config/reliability_gate/` e CLI `check`, `record`, `status`, `skip`, `rerun`, `reset`
- Ledger append-only em `.claude/dev/progress/LEDGER_{NOME}.jsonl`. A última linha de cada chave vale
- Chave: arquivo do PROMPT + hash da linha da task + `pattern_id` + sha256 do comando com espaço colapsado
- Só entra shell que o `agent-policies` classifica como `deny`, `pr` ou `ask`. O ledger não libera comando
- `pending` antes do shell, `committed` só no exit 0. Exit diferente de 0 permanece `pending`
- Sem `pending` se o agent-policies bloquear antes de executar
- `hitl` e `afk` param em `ask`. `--resume` não escolhe `skip`, `rerun` nem zera o breaker
- Breaker: 3 falhas consecutivas de `/validar` na mesma task param o loop. Passar na task zera o contador
- Lock exclusivo só em volta de `check` + `record pending`. O shell fica fora do lock. A segunda sessão espera, vê `pending` e recebe `ask`
- Fail closed: ledger ilegível, pending que não grava, ou arquivo que passaria de 2097152 bytes → o shell não roda
- Payload sem linha de comando, sem secret e sem PII
- Gitignore de `.claude/dev/progress/LEDGER_*.jsonl` e `.cursor/dev/progress/LEDGER_*.jsonl`
- Testes de recovery em `tests/reliability_gate/` no canônico. O install não copia `tests/`
- Install foundation: `reliability-gate.yaml` no `stack_map`, pacote via `config/`, sem seed do ledger
- Update de `DEV-LOOP.md` na fase de encerrar, com o contrato de resume
- Ortogonal ao `agent-policies`. Sem hook novo. Sem fundir os kernels

**SHOULD:**

- Nada além do MUST neste loop

**COULD:**

- Nada neste loop

### Out of Scope

- Recovery de pipeline de dados
- Recovery do fluxo SDD (`harness-build`)
- Snapshot do workspace
- Edit/Write e `git commit` / `git push` da branch de trabalho no ledger
- Hook novo, ou consulta do ledger dentro do hook do `agent-policies`
- Persistir a linha de comando, secret ou PII
- Reinventar `evidence-gate` ou `context-builder`
- Rotação do ledger
- Seed `.harness/reliability-gate/`
- Agent “reliability officer”

### Restrições

- Tipo **e**, SI nível **a**. Sem `[AVISO_LGPD]` e sem `rules/pii.md` novo
- Branch `feat/reliability-dev-session`, tronco `master`. Sem commit neste define
- A fonte da verdade do Dev Loop continua `.claude/dev/progress/`, inclusive para o agent em `.cursor/`
- O `PROGRESS.md` permanece memory bridge da task. O CLI não parseia esse markdown para decidir skip
- `rerun` não trunca o arquivo. Acrescenta uma linha `cleared`. A última linha `cleared` equivale a chave ausente. `committed` na última linha continua vencendo
- O lock é do sistema e cai se o processo morrer. Não há timeout de aplicação em volta do shell
- O CLI não ecoa o comando em stdout nem em stderr

## Decisões

| # | Decisão | Escolha |
|---|---|---|
| 1 | Unidade durável | Ledger de side-effects + `PROGRESS.md` como está. Leitura, dry-run e `/validar` são recompute |
| 2 | Quem entra | Só shell `deny`, `pr` ou `ask`. Edit/Write e git da branch de trabalho ficam de fora |
| 3 | Janela de crash | `pending` antes do shell, `committed` no sucesso. Resume com `pending` pergunta. `committed` pula. Ausente = não começou |
| 4 | Chave | PROMPT + hash da linha da task + `pattern_id` + sha256 do comando normalizado |
| 5 | Arquivo | `LEDGER_{NOME}.jsonl` append-only em `.claude/dev/progress/`. Última linha vale |
| 6 | Circuit breaker | 3 `/validar` consecutivos na mesma task. Zera quando a task passa. `--resume` não zera |
| 7 | Kernel | `reliability-gate` via CLI. Executor chama. Sem hook. JSONL de side-effect e de breaker fica aqui |
| 8 | Pending e breaker no loop | `hitl` e `afk` param. Humano: `skip` ou `rerun`. Breaker só fecha com `reset` |
| 9 | Payload | Hashes, `pattern_id`, status, timestamps. Sem comando cru |
| 10 | Falha do shell | Sem pending se o policies bloquear antes. Exit 0 → `committed`. Outro exit → `pending` |
| 11 | Git | Gitignore dos `LEDGER_*.jsonl` nos dois runtimes. `PROGRESS.md` não muda de política |
| 12 | Ledger ilegível ou pending que não grava | Fail closed. O shell não roda e o loop para |
| 13 | Duas sessões | Lock exclusivo em `check` + `record pending`. A segunda espera e recebe `ask` |
| 14 | Teto | 2097152 bytes, sem rotação. Estourar impede pending novo e o shell não roda |

## Forma do `check`

`estado(chave, breaker, io) → skip | ask | run`

- `skip` — última linha da chave é `committed`
- `ask` — `pending`, breaker aberto, teto estourado, ou I/O que impede ler ou gravar
- `run` — chave ausente (ou última linha `cleared`), breaker fechado, e o `record pending` coube no teto

Comando fora de `deny` / `pr` / `ask` não chama o ledger.

## Exit codes

O chamador só executa o shell quando exit 0 e `action` é `run`. `skip` também sai 0 e não executa.

| Exit | Quando |
|---|---|
| 0 | `check` com `run` ou `skip`; `record`, `skip`, `rerun`, `reset` e `status` concluídos |
| 2 | `ask`: `pending`, breaker aberto, teto, ledger ilegível, ou falha ao gravar `pending` |

Stdout de decisão: `{"ok": true, "action": "run"}` ou `{"ok": true, "action": "skip"}`.  
Stdout de parada: `{"ok": false, "action": "ask", "reason": "pending|breaker|cap|io"}`.  
Sem a linha de comando nesses JSON.

## Pipeline — 10 perguntas respondidas

N/A — tipo **e**, sem escopo de pipeline. A ideia não descreve fonte, schema de dados, volume, consumidor Gold, owner de pipeline nem ambiente Spark ou Databricks.

## Medallion Gates — validação

N/A — tipo **e** sem pipeline e sem medallion. Sem AI-DEV-KIT. T1–T8 e os gates Bronze, Silver e Gold não se aplicam.

## Vault / secrets cloud

- Usa cofre cloud?: não
- Provedor: nenhum
- N/A — o plano não usa cofre de secrets. Sem OCI Vault, sem Azure Key Vault e sem multi.

## Especificações implícitas detectadas

1. **Falha de dependência externa:** o CLI não abre rede. Ledger ilegível ou escrita de `pending` que falha → `ask` / `io`, exit 2, shell não roda (decisão 12).
2. **Concorrência:** lock exclusivo só em `check` + `record pending` (decisão 13). O shell roda fora do lock. Lock de processo morto é liberado pelo sistema.
3. **Idempotência:** `committed` pula. `pending` não repete sozinho. `cleared` volta a `run`. Repetir `check` numa chave `committed` é seguro.
4. **Autenticação / autorização:** N/A — um operador local. Quem pode disparar o shell destrutivo continua sendo o `agent-policies`. Sem multi-tenant.
5. **Dados sensíveis:** SI nível **a**. O JSONL não guarda comando, secret nem PII (decisão 9). O stdout também não ecoa o comando.
6. **Abuso e limites:** teto de 2097152 bytes no arquivo do ledger (decisão 14). Sem rate limit e sem quota por usuário, porque não há identidade de chamador.
7. **Auditoria:** o JSONL é a trilha local (hashes, status, timestamps). É forjável. Não grava quem chamou. Não entra no evidence-gate.
8. **Estados de erro:** `run`, `skip` e `ask` com os exits acima. `hitl` e `afk` param em `ask`. Sem retry automático do shell.
9. **Ciclo de vida dos dados:** sem rotação e sem expiração neste loop. O arquivo é gitignored. Apagar linha `committed` reabriria o efeito, então o teto bloqueia em vez de descartar histórico.
10. **Contrato externo mudando:** `pattern_id` entra na chave. Renomear um pattern no `agent-policies` cria chave nova. Linha `committed` antiga não cobre o pattern novo.

## Critérios de sucesso mensuráveis

- Chave `committed`: `check` sai 0 com `action: skip`. O executor não roda o shell de novo.
- Chave `pending`: `check` sai 2 com `reason: pending`. `--resume` não escolhe `skip` nem `rerun`.
- Chave ausente ou última linha `cleared`, breaker fechado: `check` sai 0 com `action: run`, e o `record pending` acontece antes do shell.
- Exit 0 do shell → `record` `committed`. Outro exit → a última linha segue `pending`.
- Policies bloqueia antes da execução → não existe linha `pending` dessa tentativa.
- Terceira falha consecutiva de `/validar` na mesma task → `ask` com `reason: breaker`. Uma passagem zera o contador. `reset` é o único fechamento manual.
- Ledger ilegível, falha ao gravar `pending`, ou append que passaria de 2097152 bytes → exit 2, shell não roda.
- Duas chamadas simultâneas da mesma chave: uma fica `pending`; a outra recebe `ask`.
- Nenhuma linha do JSONL e nenhum stdout contém o texto do comando.
- `pytest` em `tests/reliability_gate/` cobre esses casos.

## Próximo passo

Rode `harness-design` para gerar o PRD. O ADR 012 continua sem texto. O judge adversarial foi recusado em 2026-10-13.
