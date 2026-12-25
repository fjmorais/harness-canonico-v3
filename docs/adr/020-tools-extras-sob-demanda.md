# ADR 020 — Tools: integrações extras só quando a fase pede

- **Status:** Aceita
- **Data:** 2026-10-15
- **Decisores:** mantenedores do Agent Harness Canônico

## Contexto

O registro já conferia nome, permissão, schema e tamanho. Não executava a ferramenta. O arquivo que o Cursor lê, `.mcp.json`, subia `context7` e `postgres` em toda sessão.

O Cursor lê um arquivo fixo. Conferir o pedido no registro não desliga um processo que o editor já tenha iniciado. Para a sessão nascer sem essas integrações, o arquivo lido precisa nascer sem elas.

## Decisão

1. `.mcp.json` nasce com `mcpServers` vazio. `context7` e `postgres` começam desligados.
2. As definições ficam em `config/tool_registry/mcp_catalog.json`. Esse arquivo não é o que o Cursor lê.
3. `extras-apply --tools` grava no destino só a integração nomeada. Pedir uma não liga a outra. Nome que não é extra fica de fora.
4. `render` e `write` do context-builder chamam esse comando com as ferramentas da fase. `clear-phase` chama `extras-clear` e o destino volta a vazio.
5. O `dispatch` continua só conferindo. Não invoca a tool e não sobe processo. Quem sobe o processo é o Cursor, na próxima leitura do arquivo.
6. A saída desses comandos não imprime connection string, senha, host nem o corpo do catálogo.

## Alternativas

- Fazer o registro iniciar e matar o processo. Rejeitada: o registro deixaria de ser um conferente e passaria a ser gerenciador de processo.
- Esconder as tools no catálogo do IDE. Rejeitada: a ADR 016 já aceitou a lista visível.
- Criar um servidor MCP novo. Rejeitada: continuam os dois já existentes.

## Consequências

- Uma sessão que abre o arquivo vazio não sobe as duas integrações.
- Uma fase cuja lista não cita `context7` nem `postgres` mantém as duas desligadas. Hoje nenhuma fase 0–4 as cita.
- Trocar o arquivo não encerra um processo que o Cursor já tenha subido. O efeito vale na próxima leitura.
- O caminho de Node do `context7` no catálogo é o desta máquina. Não é um caminho portátil.

## Impacto em SI/LGPD

SI **a**. O destino ligado a `postgres` pode conter o placeholder já existente. A CLI não o imprime. Sem dado pessoal.

## WON'T

- Invocar Read, Write, Edit, Bash, Task ou TodoWrite
- Hook novo em Read, Write ou Edit
- MCP novo
- Chamar agent-policies a partir do dispatcher
- Seed de `.harness/tool-registry/`
