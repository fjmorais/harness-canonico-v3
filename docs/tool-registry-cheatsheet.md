# tool-registry — cheatsheet (1 página)

Kernel de **dispatcher local**. Valida a chamada e devolve JSON. Não invoca
a tool, não abre rede e não sobe processo.

## CLI

```bash
python -m config.tool_registry dispatch \
  --tool NAME --args JSON --manifest PATH [--escalated]
```

Contrato default: `config/contracts/tool-registry.yaml`. Não há flag de caminho do
contrato. `--manifest` é obrigatório e já traz a chave `tools`. A CLI não
recalcula a fase.

Stdout de sucesso: `{"ok": true}`. Stdout de erro:
`{"ok": false, "error": {"type": "...", "message": "..."}}`.

| Exit | Shape | Quando |
|---|---|---|
| 0 | — | Chamada válida |
| 1 | `retryable` | `OSError` ao ler contrato ou manifesto que existe |
| 2 | `schema_violation` | Arquivo ausente, conteúdo inválido, nome, mount, args ou teto |
| 2 | `permission` | `effect: write` sem `--escalated` |

`--escalated` em tool de leitura é ignorado. A mensagem cita tool, shape e
campo. Não ecoa valor, corpo nem connection string.

Teto de `--args`: 2097152 bytes UTF-8, neste kernel. Igual ao teto segue.
2097153 é `schema_violation`.

Ordem, um type por chamada: contrato, manifesto, teto, parse, nome no
catálogo, nome no mount, schema, permissão.

## Catálogo v1

| Efeito | Tools |
|---|---|
| read | Read, AskUserQuestion, context7, postgres |
| write | Write, Edit, Bash, TodoWrite, Task |

`context7` e `postgres` são nome, efeito e schema. Sem DSN, URI, senha ou host.

## `.mcp.json`

O arquivo que o Cursor lê nasce **desligado**: `mcpServers` vazio. As
definições de `context7` e `postgres` ficam em
`config/tool_registry/mcp_catalog.json`, que o Cursor não lê.

```bash
python -m config.tool_registry extras-apply --tools context7 --dest .mcp.json
python -m config.tool_registry extras-clear --dest .mcp.json
```

`extras-apply` grava só a integração nomeada. Pedir uma não liga a outra.
`extras-clear` volta o destino a vazio. O `render` e o `write` do
context-builder aplicam as ferramentas da fase. O `clear-phase` desliga.
A entrada deste registry **não sobe processo**. O Cursor é quem lê o
arquivo e sobe o processo, na próxima carga. A saída não imprime
connection string.

## Install

Foundation (`condition: always`) copia `tool-registry.yaml`. Sem `seed: true`.
Sem item novo de `tests/`. Sem `.harness/tool-registry/`.

## Ortogonalidade

Não entra em `/validar`, no `collect` do evidence-gate nem no guard do
agent-policies. Não importa esses pacotes. A lista de tools do ADR 007
orienta o agent e não bloqueia tool no IDE. Sem hook novo. Sem agent
“tool officer”.

## SI

Nível a. Sem PII no contrato e sem secret no stdout. §1.3: o JSON da CLI é
local. Recusar a chamada não impede merge.
