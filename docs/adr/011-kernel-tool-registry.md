# ADR 011 — Kernel tool-registry (dispatcher local)

Supersedida em parte por ADR 020 — context7 e postgres nascem desligados e só entram no arquivo que o Cursor lê quando a fase pede. O registro continua sem invocar a tool.

- **Status:** Aceita
- **Data:** 2026-10-13
- **Decisores:** mantenedores do Agent Harness Canônico
- **Contexto:** ship `tool-registry` (PRD `02-prd.md`, harness `03-harness.md`)

## Contexto

O Context Builder lista tools por fase e não barra o IDE (ADR 007). O
agent-policies freia só Bash. O `.mcp.json` sobe os servidores já existentes
sempre. Faltava um kernel local que validasse a chamada e devolvesse um JSON
estável, sem invocar a tool.

## Decisão

1. Um kernel só: `tool-registry` (`tool-registry.yaml` + `config/tool_registry/`
   + CLI `dispatch`). Dispatcher local. Não fundir com Context Builder,
   evidence-gate nem agent-policies.
2. A CLI lê o contrato e a lista `tools` já resolvida. Não recalcula a fase.
   Não invoca Read, Write, Edit, Bash, Task nem TodoWrite. Não abre rede.
3. Sucesso sai 0 com `{"ok": true}`. `OSError` num arquivo que existe sai 1
   com `retryable`. O resto é exit 2: `schema_violation` ou `permission`.
4. O teto de 2097152 bytes é deste kernel. Igual ao teto segue. Um byte acima
   é `schema_violation`. A mensagem cita tool, shape e campo e omite o valor.
5. Install foundation copia `tool-registry.yaml` (`kind: copy`, sem `seed`).
   O pacote viaja na cópia de `config/`. Sem diretório `.harness/tool-registry`.
   O `.mcp.json` continua always-on. A entrada do registry não sobe processo.
6. O ADR 007 permanece: a lista de tools orienta o agent e não bloqueia tool
   no IDE.

### WON'T deste loop

- MCP novo
- Invocar a tool
- Seed de `.harness/tool-registry/`
- Agent “tool officer”
- Hook novo em Read, Write ou Edit
- Chamar agent-policies a partir do dispatcher
- Pacote jsonschema, `$ref` e `oneOf` como vocabulário aceito
- Connection string no contrato
- Cap compartilhado com evidence-gate ou fluxo-events

## Consequências

- O veredito da chamada é o exit e um único JSON. Não há trilha no
  evidence-gate e não há estado gravado.
- O filho recebe o contrato. Não recebe um store semeado.
- Tool de escrita sem `--escalated` devolve `permission`. A flag em leitura
  é ignorada. Não há autenticação.

## Impacto em SI/LGPD

SI **a**. Sem `[AVISO_LGPD]`. Sem cofre. O contrato não guarda DSN, URI,
senha nem host. O stdout de erro não ecoa argumento, corpo recusado nem
connection string. Honesty §1.3: o JSON da CLI é local e não impede merge.
