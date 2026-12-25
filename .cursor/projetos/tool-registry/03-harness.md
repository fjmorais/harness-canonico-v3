# Tool Registry — Decisões de Harness

Slug: `tool-registry`  
Branch: `feat/tool-registry`  
Data: 2026-10-13  
PRD: `02-prd.md`  
Judge: grill (b) + PRD (b) pulados — sem `01b-judge.md` / `02b-judge.md`  
Plano confirmado pelo humano em 2026-10-13.

> Este ship evolui o canônico (framework). Não cria `.claude/` de produto-filho.
> CONTEXT_REBIND não se aplica. Implementação fica para `/to-tasks` → `harness-build`.

## Invariantes (sempre valem)

- Um kernel local, uma autoridade. Valida nome, mount, argumentos e a flag de escrita. Devolve exit e JSON
- O `dispatch` não invoca tool e não fala com MCP. Não abre rede
- Não se funde com agent-policies. O freio de Bash permanece naquela camada
- Não altera o ADR 007. A lista `tools` do Context Builder continua orientando o agent e não barra o IDE
- SI **a**. Sem `[AVISO_LGPD]`. Sem connection string no contrato e no stdout. O erro cita tool, shape e campo, e não ecoa o valor do argumento nem o corpo recusado
- Sem agent “tool officer”
- Espelho `.claude/` ↔ `.cursor/` na mesma sessão em que o build editar agent, command, rule ou hook. Este plano não edita nenhum desses
- Commit e push só com acordo explícito
- §1.3: o JSON do stdout é local. Exit 0 prova a validação desta chamada. Não prova que a tool rodou, não bloqueia o IDE e não substitui branch protection

## Naming fechado no architect

| Item | Escolha | Motivo |
|---|---|---|
| CLI | `python -m config.tool_registry dispatch --tool --args JSON --manifest [--escalated]` | Grill: um verbo. Stdout JSON. Contrato default `tool-registry.yaml` |
| Contrato | `tool-registry.yaml` na raiz | Nove entradas: nome, `effect`, schema no subconjunto da stdlib |
| Pacote | `config/tool_registry/` | Carga, validação pura e CLI. Sem cliente MCP |
| Testes | `tests/tool_registry/` | Exit e stdout JSON. O install não copia `tests/` |
| Docs | `docs/tool-registry-cheatsheet.md` | Uma página: always-on do `.mcp.json`, entrada que não sobe processo, ortogonalidade |
| ADR | `docs/adr/011-kernel-tool-registry.md` | Só o nome neste plano. O arquivo nasce no build |
| Estado | nenhum | Sem seed e sem `.harness/tool-registry/` |

Catálogo v1 e `effect`, fechados no grill:

```text
read:  Read, AskUserQuestion, context7, postgres
write: Write, Edit, Bash, TodoWrite, Task
```

Mount é a lista `tools` já resolvida pelo Context Builder (fase, com override `## Context`). Fora da lista: `schema_violation`, exit 2. A flag `--escalated` é presença na CLI. Sem ela, tool de escrita devolve `permission`, exit 2. Em tool de leitura a flag é ignorada. Teto do texto de `--args`: 2097152 bytes. Acima: `schema_violation`, exit 2, corpo fora da mensagem.

Exits: 0 chamada válida (`{"ok": true}`); 1 `retryable` só em `OSError` ao ler contrato ou manifesto que existe; 2 fatal (arquivo ausente, conteúdo inválido, `schema_violation`, `permission`).

## Gate de redundância

| Candidato | Cobertura | Decisão |
|---|---|---|
| `agent-policies` | Deny, `pr` e `ask` no texto do Bash | Não valida nome, schema, mount nem MCP. Permanece. O dispatcher não o chama |
| Context Builder | Lista `tools` por fase, gravada no manifesto | Lista advisory (ADR 007). Não executa e não valida args. O `dispatch` só lê a lista já resolvida |
| `.mcp.json` | Context-7 e Postgres always-on, copiados pela foundation | Sobe processo no IDE. A entrada do registry é nome no catálogo. O arquivo permanece como está |

Nenhum vira o dispatcher. O mapa de escalação em `.claude/agents/README.md` não tem agente de registry. O PRD veta agent “tool officer”. O plano não cria agent.

## Mapa decisão → artefato → pilar

| Decisão | Artefato | Pilar | Quem lê |
|---|---|---|---|
| Catálogo v1, `effect`, schema stdlib | `tool-registry.yaml` | validação | loader + pytest |
| CLI `dispatch`, exits 0/1/2, três shapes | `config/tool_registry/` | validação | chamador e pytest |
| Teto 2097152 e mensagem sem valor | o mesmo pacote | validação | pytest e leitor do erro |
| Mount = lista já resolvida | chave `tools` do manifesto | ferramentas | CLI lê; Context Builder escreve |
| Flag `--escalated` | argumento da CLI | validação | chamador |
| Sem hook novo | nenhum arquivo de hook | execução | IDE segue com os hooks atuais |
| ADR 007 intacto | `docs/adr/007-kernel-context-builder.md` sem mudança de limite | estado | humano + próximo agente |
| Foundation sem seed | item `tool-registry.yaml` no `stack_map`; `config/` já entra | ferramentas | `/install-harness` |
| `.mcp.json` intacto | o arquivo que a foundation já copia | ferramentas | IDE |
| Ortogonalidade e always-on | `docs/tool-registry-cheatsheet.md` | estado | humano + próximo agente |
| ADR 011 | `docs/adr/011-kernel-tool-registry.md` | estado | humano + agent |
| Menção no guia do canônico | `CLAUDE.md` / `AGENTS.md` no ship | estado | próximo agente |

## O que o architect NÃO gera agora

YAML, pacote, testes, cheatsheet, ADR, entrada no `stack_map` e texto em `CLAUDE.md` ficam para `/to-tasks` → `harness-build`. Este arquivo é o contrato do plano. Nenhum kernel nasce neste turno.

### Agentes criados neste turno

Nenhum arquivo de agent.

### Agents e commands a estender no build

Nenhum. O dispatcher é a CLI, chamada pelo chamador. O Context Builder já produz a lista `tools`. Este plano não inventa hook novo, não põe `dispatch` no enter de agent e não cria command.

### Rules

Nenhuma rule nova. A cheatsheet carrega a ortogonalidade.

### KBs

Nenhum KB novo.

### Skills

Nenhuma skill nova.

### Settings / hooks

Nenhum hook novo. `PreToolUse` (Claude) e `beforeShellExecution` (Cursor) do agent-policies continuam no Bash. Read, Write e Edit não ganham hook. `.claude/settings.json` não ganha allow nem deny deste kernel. `.mcp.json` não muda.

### Install

Foundation always-on. O build acrescenta o item `tool-registry.yaml` no `stack_map`. O pacote viaja na cópia já existente de `config/`. Sem `seed: true`. Sem diretório `.harness/tool-registry/`. Sem entrada nova de `tests/`. `.mcp.json` permanece o item que a foundation já copia, com `context7` e `postgres`.

## O que não entra neste loop

- MCP novo e invocação de tool
- Desligar o always-on do `.mcp.json` ou esconder tool no IDE
- Hook em Read, Write ou Edit
- Chamada ao agent-policies a partir do dispatcher
- Pacote `jsonschema`, `$ref` e `oneOf`
- Eco de argumento ou do corpo no erro
- Cap compartilhado com evidence-gate ou fluxo-events
- Seed `.harness/tool-registry`
- Agent “tool officer”
- Connection string ou segredo no contrato
- Rate limit ou quota por usuário
- Pipeline, Medallion e AI-DEV-KIT
- Rebind de `CLAUDE.md` para produto-filho
- `Makefile`

## Próximo passo

Rode `/to-tasks` para fatiar o PRD em tasks locais (`tasks/tool-registry/`). Depois diga `harness-build` para implementar. `/to-issues` não se aplica: o `CLAUDE.md` não declara issue tracker.
