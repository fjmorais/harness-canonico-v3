# Tool Registry — Grill & Requisitos

Slug: `tool-registry`  
Branch: `feat/tool-registry`  
Grill fechado em: 2026-10-13  
Define fechado em: 2026-10-13  
SI: **a** · Tipo: **e** (evolução de framework no canônico, sem produto)  
Fontes: `00-ideia.md`, `00b-codebase.md`, sessão `/grill-me` de 2026-10-13, lente 6 respondida no define, `sketch/harness-evolution/plan.md` (Loop 6), `INVENTARIO-E-EVOLUCAO-HARNESS.md` §6.4

Decisões 1–18 fechadas. Não reabrir. ADR 011 não foi criado. O kernel não foi implementado.

## Contexto (da sessão /grill-me)

### Problema

As tools do canônico não têm contrato formal. O Context Builder lista nomes por fase e não barra o IDE (ADR 007). O agent-policies freia só Bash. O `.mcp.json` sobe Context-7 e Postgres sempre. Não existe `config/tool_registry/`, schema de tool nem dispatcher.

O problema é a falta de um kernel local que valide nome, mount, argumentos e permissão de escrita e devolva um JSON com exit estável. Esse kernel não invoca a tool e não fala com MCP.

### Usuários

- **Mantenedor do canônico.** Precisa de contrato YAML, pacote em `config/`, testes no canônico e install foundation no mesmo formato dos kernels já shipados, sem seed e sem produto.
- **Chamador do `dispatch` (agent ou script).** Precisa saber, só pelo exit e pelo JSON, se a chamada é válida, se o arquivo que existe falhou na leitura, ou se o pedido foi recusado.
- **Leitor do erro.** Precisa ver o nome da tool, o shape e o campo. Não pode ver o valor do argumento, o corpo do JSON recusado nem connection string.

### Objetivos (MoSCoW)

**MUST:**

- Contrato `tool-registry.yaml` na raiz com as nove entradas do catálogo v1
- Cada entrada: nome, `effect` (`read` | `write`) e schema de argumentos no subconjunto da decisão 8
- Pacote `config/tool_registry/` e CLI `dispatch` com o contrato da decisão 10
- Mount lido do manifesto já resolvido pelo Context Builder
- Error shapes `retryable`, `permission`, `schema_violation` com os exits da tabela abaixo
- Teto de 2097152 bytes (2 MiB) no JSON de `--args`; acima disso, `schema_violation`, exit 2, sem ecoar o corpo
- Mensagem de erro sem valor de argumento, sem corpo recusado e sem connection string
- Testes do dispatcher em `tests/tool_registry/`, incluindo tool desconhecida e JSON acima do teto → `schema_violation` exit 2
- Install foundation: item `tool-registry.yaml` no `stack_map`; sem seed; sem copiar `tests/`
- ADR 011 com este escopo: registry + dispatcher local, sem MCP novo
- Ortogonal a agent-policies, evidence-gate e ao bloqueio de IDE do ADR 007

**SHOULD:**

- Nada além do MUST neste loop

**COULD:**

- Nada neste loop

### Out of Scope

- MCP novo
- Invocar tool ou conectar em Context-7 / Postgres
- Desligar o always-on do `.mcp.json` ou esconder tool no IDE
- Hook novo em Read, Write ou Edit
- Chamar agent-policies a partir do dispatcher
- Pacote `jsonschema`
- Ecoar argumento ou o corpo do JSON no erro
- Cap compartilhado com evidence-gate ou fluxo-events
- Seed `.harness/tool-registry`
- Agent “tool officer”
- Connection string ou segredo no contrato
- Rate limit ou quota por usuário
- Pipeline, Medallion e AI-DEV-KIT

### Restrições

- Tipo **e**, SI nível **a**. Sem `[AVISO_LGPD]` e sem `rules/pii.md` novo.
- Branch de trabalho `feat/tool-registry`, base `78b5aa7`. Sem commit neste define.
- Validação na stdlib. Sem pacote `jsonschema`, sem `$ref` / `oneOf`.
- O `dispatch` não abre rede e não chama MCP.
- O teto de 2 MiB é deste kernel. O número acompanha o patamar de arquivo do evidence-gate e do fluxo-events; o código não reutiliza o cap deles.
- ADR 007 permanece intacto. A lista `tools` do manifesto é entrada do mount, não bloqueio do IDE.
- Catálogo v1 fechado nas nove entradas da decisão 5.

### SLA

Best effort. Sem rede, sem alvo de latência e sem SLA de disponibilidade. O resultado é o exit e o JSON da própria chamada.

## Decisões

| # | Decisão | Escolha |
|---|---|---|
| 1 | O que o dispatcher executa | Kernel local. Valida e devolve ok ou error shape, exit 0/1/2. Não invoca tool nem MCP |
| 2 | Tool ausente no registry | `schema_violation`, exit 2. `retryable` não serve para nome desconhecido |
| 3 | Mount on-demand | Lista `tools` já resolvida pelo Context Builder (fase, com override `## Context`). Fora da lista: `schema_violation`. ADR 007 intacto |
| 4 | Escalação de escrita | Flag `escalated: true` na chamada. Sem ela, tool de escrita devolve `permission`, exit 2. Sem hook em Write/Edit e sem chamar agent-policies |
| 5 | Catálogo v1 | Read, Write, Edit, Bash, AskUserQuestion, Task, TodoWrite, `context7`, `postgres` |
| 6 | Entrada MCP | Uma entrada por servidor já existente (`context7`, `postgres`). Mesmo formato das tools de IDE. Sem conexão, sem connection string, `.mcp.json` continua always-on |
| 7 | Quem exige flag | Escrita: Write, Edit, Bash, TodoWrite, Task. Leitura: Read, AskUserQuestion, `context7`, `postgres` |
| 8 | Schema dos argumentos | Subconjunto na stdlib: `required`, `type` (`string`, `number`, `boolean`, `object`, `array`), `additionalProperties: false`. Sem pacote `jsonschema`, sem `$ref` / `oneOf`. Argumento inválido: `schema_violation`, exit 2 |
| 9 | Exit 1 | Só `OSError` ao ler contrato ou manifesto que existe. Arquivo ausente, conteúdo inválido, nome, mount, args e escrita sem flag: exit 2 |
| 10 | CLI | `python -m config.tool_registry dispatch --tool --args JSON --manifest [--escalated]`. Stdout JSON. Contrato default `tool-registry.yaml` |
| 11 | Payload de erro | Cita nome da tool, shape e campo. Não devolve o valor do argumento |
| 12 | Install | Foundation always-on. `tool-registry.yaml` no `stack_map`. Pacote via cópia de `config/`. Sem seed. `.mcp.json` permanece como está |
| 18 | Teto do JSON em `--args` | 2 MiB (2097152 bytes). Acima: `schema_violation`, exit 2, sem ecoar o corpo. Patamar alinhado ao arquivo do evidence-gate e do fluxo-events. Teto deste kernel, não cap compartilhado |

## Derivados aceitos no fechamento

| # | Derivado |
|---|---|
| 13 | `--escalated` em tool de leitura é ignorado |
| 14 | Sem agent “tool officer” |
| 15 | O dispatcher não chama agent-policies e não altera o ADR 007 |
| 16 | A fase 4 documenta que o `.mcp.json` continua always-on e que a entrada do registry não sobe processo |
| 17 | Testes em `tests/tool_registry/` no canônico. O install não ganha entrada nova de `tests/` |

## Exit codes

| Exit | Quando |
|---|---|
| 0 | Chamada válida |
| 1 | `retryable`: `OSError` ao ler arquivo que existe |
| 2 | Fatal: arquivo ausente, conteúdo inválido, `schema_violation` (nome, mount, args, JSON acima de 2097152 bytes), `permission` |

Stdout de sucesso: `{"ok": true}`.  
Stdout de erro: `{"ok": false, "error": {"type": "...", "message": "..."}}`.

## Pipeline — 10 perguntas respondidas

N/A — tipo **e**, sem escopo de pipeline. A ideia não descreve fonte, schema de dados, volume, consumidor Gold, owner de pipeline nem ambiente Spark ou Databricks.

## Medallion Gates — validação

N/A — tipo **e** sem pipeline e sem medallion. Sem AI-DEV-KIT. T1–T8 e os gates Bronze, Silver e Gold não se aplicam.

## Vault / secrets cloud

- Usa cofre cloud?: não
- Provedor: nenhum
- N/A — o plano não usa cofre de secrets. Sem OCI Vault, sem Azure Key Vault e sem multi.

## Especificações implícitas detectadas

1. **Falha de dependência externa:** o `dispatch` não chama rede nem MCP. `OSError` ao ler contrato ou manifesto que existe → `retryable`, exit 1. Arquivo ausente → exit 2.
2. **Concorrência:** N/A — o contrato é só leitura e não há estado mutável. Duas chamadas simultâneas só leem YAML. Sem mutex. A última leitura vale porque não há escrita.
3. **Idempotência:** `dispatch` é validação pura. Repetir a mesma chamada é seguro.
4. **Autenticação / autorização:** sem autenticação e sem multi-tenant. A flag `escalated` é declaração do chamador. Sem ela, tool de escrita devolve `permission`, exit 2.
5. **Dados sensíveis:** SI nível **a**. Sem campo PII novo. O erro não ecoa o argumento. O contrato não tem connection string.
6. **Abuso e limites:** teto de 2097152 bytes no JSON de `--args`. Acima: `schema_violation`, exit 2, sem ecoar o corpo. Teto deste kernel. Sem rate limit e sem quota por usuário, porque não há identidade de chamador.
7. **Auditoria:** N/A — o dispatcher não grava quem chamou nem quando. O resultado visível é o JSON no stdout. Não escreve trilha no evidence-gate.
8. **Estados de erro:** shapes `retryable`, `permission` e `schema_violation`, exits 0/1/2, stdout JSON. Sem retry automático dentro do kernel.
9. **Ciclo de vida dos dados:** N/A — o dispatcher não tem estado persistente. O catálogo é YAML versionado.
10. **Contrato externo mudando:** o registry não descobre tools internas do MCP. Mudança de servidor não atualiza o YAML sozinha.

## Critérios de sucesso mensuráveis

- Chamada válida (tool do catálogo, presente no mount, args no schema; escrita só com `escalated: true`): exit 0 e stdout `{"ok": true}`.
- Tool desconhecida, fora do mount, args fora do schema, ou `--args` com mais de 2097152 bytes: `schema_violation`, exit 2, sem valor de argumento e sem o corpo.
- Tool de escrita sem `escalated: true`: `permission`, exit 2. Flag em tool de leitura é ignorada.
- `OSError` ao ler arquivo que existe: `retryable`, exit 1. Arquivo ausente ou YAML inválido: exit 2.
- `pytest` em `tests/tool_registry/` no canônico cobre esses casos. O install não copia `tests/`.
- Install foundation inclui `tool-registry.yaml` no `stack_map` e o pacote `config/tool_registry/`. Sem seed.

## Próximo passo

Rode `harness-design` para gerar o PRD e montar o harness. O judge adversarial é opcional e não rodou neste turno.
