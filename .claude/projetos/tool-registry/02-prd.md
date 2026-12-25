# PRD — Tool Registry

Slug: `tool-registry`  
Repo: Agent Harness Canônico (framework — não produto)  
Branch: `feat/tool-registry`  
Base: `78b5aa7`  
Data: 2026-10-13  
Tipo: **e** — evolução do harness canônico  
SI: **a** (dados abertos, sintéticos ou públicos)  
Fontes: `00-ideia.md`, `00b-codebase.md`, `01-grill.md` (decisões 1–18 fechadas)

> Decisões do grill/define estão fechadas. Este PRD as materializa. Não reabre catálogo, exits, shapes, mount, flag, schema, teto nem install.

---

## Problem Statement

As tools do canônico chegam ao agent como nomes soltos. O Context Builder grava a lista `tools` no manifesto da fase, e o ADR 007 registra que essa lista orienta o agent. O agent-policies aplica deny, `pr` e `ask` ao texto do Bash. O `.mcp.json` sobe Context-7 e Postgres em todo projeto que recebe a foundation.

Quem dispara uma chamada não recebe um exit estável para nome desconhecido, tool fora do mount, argumento fora do schema, JSON grande demais ou escrita sem escalação. O erro, quando existe em outra camada, também não tem o contrato de citar tool, shape e campo sem devolver o valor.

O sintoma é MCP always-on e tool sem schema. O problema real é a ausência de um kernel local, no formato dos kernels já shipados, que valide a chamada e devolva JSON. Esse kernel ainda não existe: não há `tool-registry.yaml`, nem `config/tool_registry/`, nem a CLI `dispatch`.

---

## Solution

Um kernel `tool-registry` no canônico, ortogonal ao Context Builder, ao agent-policies e ao evidence-gate:

1. Contrato `tool-registry.yaml` na raiz, com as nove entradas do catálogo v1. Cada entrada traz nome, `effect` (`read` ou `write`) e o schema de argumentos no subconjunto fechado no grill.
2. Pacote `config/tool_registry/` e a CLI `python -m config.tool_registry dispatch`.
3. A CLI lê o contrato e o manifesto já resolvido pelo Context Builder. Valida nome, presença na lista `tools`, argumentos, teto de bytes e a flag de escrita. Imprime um único JSON no stdout.
4. Exit 0 quando a chamada é válida, com `{"ok": true}`. Esse JSON é o veredito da validação. A CLI não invoca a tool e não fala com MCP.
5. Exit 1 somente quando a leitura de um contrato ou manifesto que existe levanta `OSError`, com shape `retryable`.
6. Exit 2 nas recusas fatais: arquivo ausente, conteúdo inválido, `schema_violation` e `permission`.
7. Install foundation copia `tool-registry.yaml`. O pacote viaja na cópia já existente de `config/`. Sem seed. O `.mcp.json` permanece o arquivo always-on que a foundation já copia.
8. ADR 011 registra registry e dispatcher locais, sem MCP novo. Este PRD não cria o arquivo do ADR.

### Costura de teste (seam)

A costura externa é a CLI `python -m config.tool_registry dispatch`. O teste olha exit code e o JSON do stdout. O interior do validador fica fora da asserção.

O manifesto de entrada é um arquivo com a chave `tools`, no formato que o Context Builder já grava. O teste aponta `--manifest` para esse arquivo. Não precisa abrir o IDE.

O install é teste de texto e de foundation, no estilo de `tests/context_builder/` e `tests/evidence_gate/`.

Essa costura já foi fechada no grill. Este PRD não a reabre.

---

## Goals (MoSCoW)

**MUST:** o contrato com as nove entradas; o pacote e a CLI `dispatch`; o mount lido do manifesto; os shapes `retryable`, `permission` e `schema_violation` com os exits 0, 1 e 2; o teto de 2097152 bytes; a mensagem sem valor de argumento, sem corpo recusado e sem connection string; o pytest em `tests/tool_registry/`; o install foundation de `tool-registry.yaml` sem seed e sem cópia nova de `tests/`; o ADR 011 com o escopo deste loop; a ortogonalidade com agent-policies, evidence-gate e com o ADR 007.

**SHOULD:** nada além do MUST neste loop.

**COULD:** nada neste loop.

**WON'T:** a lista da seção Out of Scope.

---

## User Stories

1. Como mantenedor do canônico, quero o contrato `tool-registry.yaml` só deste kernel, para nome, `effect` e schema de argumentos terem um dono próprio, ao lado do Context Builder e do agent-policies.
2. Como mantenedor, quero as nove entradas do catálogo v1 — Read, Write, Edit, Bash, AskUserQuestion, Task, TodoWrite, `context7` e `postgres` — para o YAML nascer fechado e uma décima entrada ficar fora deste loop.
3. Como mantenedor, quero `effect: read` em Read, AskUserQuestion, `context7` e `postgres`, para a chamada dessas quatro seguir sem flag de escalação.
4. Como mantenedor, quero `effect: write` em Write, Edit, Bash, TodoWrite e Task, para essas cinco exigirem a flag antes de voltar `{"ok": true}`.
5. Como mantenedor, quero cada schema de argumentos restrito a `required`, `type` (`string`, `number`, `boolean`, `object`, `array`) e `additionalProperties: false`, para a validação caber na stdlib.
6. Como mantenedor, quero o contrato recusado com exit 2 quando o YAML usar `$ref`, `oneOf` ou outro keyword fora desse subconjunto, para o pacote `jsonschema` continuar de fora.
7. Como chamador do `dispatch`, quero a CLI `python -m config.tool_registry dispatch --tool --args JSON --manifest [--escalated]`, com stdout JSON e contrato default `tool-registry.yaml`, para o exit e o JSON bastarem.
8. Como chamador, quero exit 0 e stdout `{"ok": true}` quando a tool está no catálogo, está na lista `tools` do manifesto e os argumentos cabem no schema — e, se o `effect` é `write`, a flag `--escalated` está presente — para saber que a validação passou.
9. Como chamador, quero que esse exit 0 signifique só o veredito, para a tool e o MCP permanecerem sem invocação e sem rede.
10. Como chamador, quero tool ausente no registry com `schema_violation` e exit 2, para nome desconhecido deixar de usar o shape `retryable`.
11. Como chamador, quero tool ausente da lista `tools` do manifesto com `schema_violation` e exit 2, para o mount on-demand ser a lista que o Context Builder já resolveu, fase mais override `## Context`.
12. Como chamador, quero o ADR 007 intacto, para a mesma lista continuar orientando o agent e o IDE continuar sem ganhar bloqueio de tool a partir deste kernel.
13. Como chamador, quero argumento que quebra `required`, `type` ou `additionalProperties: false` com `schema_violation` e exit 2, para o schema da entrada ser a regra da chamada.
14. Como leitor do erro, quero a mensagem com o nome da tool, o shape e o campo, para corrigir o pedido sem ver o valor enviado.
15. Como leitor do erro, quero o stdout de erro no formato `{"ok": false, "error": {"type": "...", "message": "..."}}`, para o `type` ser um de `retryable`, `permission` ou `schema_violation`.
16. Como leitor do erro, quero o valor do argumento, o corpo do JSON recusado e qualquer connection string ausentes do stdout, para o erro não virar canal de segredo.
17. Como chamador, quero `--args` com mais de 2097152 bytes respondido com `schema_violation` e exit 2, para o teto deste kernel cortar o corpo antes de ele entrar na mensagem.
18. Como chamador, quero `--args` com exatamente 2097152 bytes seguindo para as checagens seguintes, para o teto ser o limite superior exclusivo da recusa por tamanho.
19. Como chamador, quero JSON de `--args` que não parseia com `schema_violation` e exit 2, para conteúdo inválido de argumentos permanecer fatal e fora do exit 1.
20. Como chamador de Write, Edit, Bash, TodoWrite ou Task, quero `permission` e exit 2 quando `--escalated` está ausente e o resto da chamada é válido, para a escrita exigir a declaração do chamador.
21. Como chamador dessas cinco tools, quero exit 0 quando `--escalated` está presente e nome, mount e args são válidos, para a flag destravar só o veredito de escrita.
22. Como chamador de Read, AskUserQuestion, `context7` ou `postgres`, quero a flag `--escalated` ignorada, para a leitura válida sair 0 com ou sem a flag.
23. Como chamador, quero `retryable` e exit 1 somente quando a leitura do contrato ou do manifesto que existe levanta `OSError`, para falha de I/O de arquivo presente ser o único caso retomável.
24. Como chamador, quero exit 2 quando o contrato ou o manifesto não existe, para arquivo ausente ficar fora do shape `retryable`.
25. Como chamador, quero exit 2 quando o YAML do contrato ou do manifesto é inválido, ou quando o manifesto não traz a lista `tools`, para conteúdo inválido ser fatal.
26. Como chamador, quero uma única recusa por chamada, na ordem contrato, manifesto, teto de bytes, parse de `--args`, nome no catálogo, nome no mount, schema dos args e por fim `permission`, para o primeiro defeito definir o `type`.
27. Como mantenedor das entradas MCP, quero `context7` e `postgres` no mesmo formato das tools de IDE, com `effect: read` e sem connection string, para o registry nomear o servidor que já existe.
28. Como mantenedor, quero o `.mcp.json` copiado como está, com Context-7 e Postgres always-on, para a entrada do registry continuar sendo nome de catálogo e processo nenhum subir por causa dela.
29. Como mantenedor, quero o dispatcher sem chamada ao agent-policies e sem hook novo em Read, Write ou Edit, para o freio de Bash permanecer na camada que já o possui.
30. Como instalador, quero `tool-registry.yaml` na foundation do `stack_map`, always-on, para o projeto filho receber o contrato no mesmo install dos outros YAML de kernel.
31. Como instalador, quero `config/tool_registry/` propagado pela cópia já existente de `config/`, para o pacote não precisar de um item paralelo só para o diretório.
32. Como instalador, quero este kernel sem seed e sem diretório `.harness/tool-registry`, para o filho não herdar estado mutável que este dispatcher não grava.
33. Como autor de testes, quero `tests/tool_registry/` no canônico, para o pytest ver exit e stdout dos casos acima, e quero o install sem entrada nova de `tests/`, para a suíte permanecer no canônico.
34. Como autor do ADR 011, quero o escopo limitado a registry e dispatcher locais, sem MCP novo, para o loop seguinte achar a decisão no ADR. O arquivo do ADR fica para o turno que o escreve.
35. Como responsável de SI no nível a, quero o contrato e o stdout sem PII novo, sem connection string e sem valor de argumento, para este loop seguir só com `rules/seguranca.md` e sem `[AVISO_LGPD]`.
36. Como chamador, quero repetir a mesma chamada com o mesmo exit e o mesmo JSON, para o `dispatch` ser validação pura, só de leitura, sem mutex e sem trilha no evidence-gate.
37. Como leitor da fase de encerramento, quero a documentação deste loop registrar que o `.mcp.json` continua always-on e que a entrada do registry não sobe processo, para o install e o catálogo não serem lidos como loader de MCP.
38. Como mantenedor, quero este loop sem agent “tool officer”, para o veredito continuar sendo o exit e o JSON da CLI.

---

## Implementation Decisions

- Um pacote novo, ao lado dos kernels existentes. `/validar`, o `collect` do evidence-gate, o guard do agent-policies e o `render` do Context Builder não ganham passo de registry.
- A superfície pública deste loop é a CLI. O validador pode ser uma função pura de catálogo, lista `tools`, texto de `--args` e flag. A CLI é o adaptador: lê os arquivos, chama a função, imprime o JSON e devolve o exit. O pytest deste loop dirige a CLI. Essa separação mantém o módulo de validação com uma responsabilidade só e deixa a leitura de arquivo na borda.
- Contrato default: `tool-registry.yaml` na raiz do repositório, resolvido a partir do pacote no mesmo critério de `context-builder.yaml` e `evidence-gate.yaml`. Não há flag de contrato na CLI fechada no grill.
- `--manifest` é caminho obrigatório do manifesto já resolvido. A CLI lê a chave `tools`. Não recalcula fase nem aplica `## Context` de novo. Quem resolve a lista continua sendo o Context Builder.
- `--tool` é o nome pedido. `--args` é o texto JSON. `--escalated` é flag de presença. Ausência da flag significa chamada sem escalação.
- Catálogo v1, `effect` fechado:

```text
read:  Read, AskUserQuestion, context7, postgres
write: Write, Edit, Bash, TodoWrite, Task
```

- Cada entrada declara o schema de argumentos com o vocabulário `required`, `type` e `additionalProperties`. `type` aceita `string`, `number`, `boolean`, `object` e `array`. O mesmo vocabulário vale para o objeto aninhado que a entrada descrever. Keyword fora disso torna o contrato conteúdo inválido.
- Os nomes dos campos de cada tool moram no YAML. O grill não os congelou. O teste de schema lê o contrato publicado e monta um exemplo válido a partir do que o YAML declara. Um campo obrigatório omitido, um tipo trocado ou uma chave extra produz `schema_violation`.
- `additionalProperties: false` rejeita chave que a entrada não declara.
- Ordem da recusa, um `type` por chamada:

```text
1. Ler tool-registry.yaml
   ausente ou conteúdo inválido → schema_violation, exit 2
   OSError no arquivo que existe → retryable, exit 1
2. Ler o manifesto de --manifest
   ausente, YAML inválido ou lista tools ausente → schema_violation, exit 2
   OSError no arquivo que existe → retryable, exit 1
3. Medir --args em bytes UTF-8
   tamanho > 2097152 → schema_violation, exit 2, corpo fora da mensagem
4. Parsear o JSON
   texto que não é JSON → schema_violation, exit 2, corpo fora da mensagem
5. Nome fora do catálogo → schema_violation, exit 2
6. Nome fora da lista tools → schema_violation, exit 2
7. Args fora do schema da entrada → schema_violation, exit 2
   a mensagem cita o campo e omite o valor
8. effect write sem --escalated → permission, exit 2
9. Caso contrário → exit 0, {"ok": true}
   --escalated em effect read não altera o veredito
```

- Tamanho igual a 2097152 bytes passa da checagem de teto. O número é deste kernel. O patamar acompanha o de arquivo do evidence-gate e do fluxo-events. O código não importa o cap desses pacotes.
- Arquivo ausente e conteúdo inválido usam `schema_violation` e exit 2. O conjunto de shapes permanece os três do grill. `retryable` fica exclusivo do exit 1. `permission` fica exclusivo da escrita sem flag, depois que nome, mount e args já passaram.
- Stdout de sucesso: `{"ok": true}`. Stdout de erro: `{"ok": false, "error": {"type": "<shape>", "message": "<texto>"}}`. O `type` é `retryable`, `permission` ou `schema_violation`. A `message` cita o nome da tool e o campo. O stdout não contém o valor do argumento, o corpo recusado nem connection string.
- A entrada `postgres` não carrega DSN, URI nem senha. A entrada `context7` também não. As duas são nome, `effect: read` e schema de argumentos.
- O dispatcher não abre socket, não executa Read, Write, Edit, Bash, Task nem TodoWrite, e não inicia o processo descrito em `.mcp.json`.
- O dispatcher não importa nem chama agent-policies. O ADR 007 permanece com a frase de que a lista de tools orienta o agent e não bloqueia tool no IDE.
- Sem estado gravado. Sem mutex. Duas chamadas simultâneas só leem YAML. Repetir a chamada é seguro. Sem auditoria e sem append no evidence-gate.
- Install: item de cópia de `tool-registry.yaml` na categoria foundation (`condition: always`) do `stack_map`. `config/tool_registry/` entra porque `config/` já é copy. Sem `seed: true`. Sem entrada nova para `tests/`. `.mcp.json` permanece o item que já é copiado, com os dois servidores.
- A fase de encerramento documenta, no cheatsheet deste kernel, que `.mcp.json` continua always-on e que a entrada do registry não sobe processo. Este PRD não escreve esse cheatsheet.
- ADR 011 registra registry, dispatcher local, ortogonalidade e a lista WON'T. Este PRD não cria o arquivo.
- Este loop evolui o canônico. CONTEXT_REBIND não se aplica. O architect não rebinda `CLAUDE.md` para um produto-filho. Não há agent tool officer.

Esboço que o grill já fixou:

```text
tool-registry.yaml
  nove entradas: name, effect read|write, schema de args no subconjunto da decisão 8

python -m config.tool_registry dispatch \
  --tool NAME --args JSON --manifest PATH [--escalated]
```

---

## Testing Decisions

Um bom teste olha o comportamento de fora: o exit code da CLI e um único JSON no stdout. Repetir a mesma chamada devolve o mesmo par. O teste não afirma ordem interna de helpers do validador, não exige que a tool tenha rodado e não abre o IDE.

Módulos cobertos pela suíte `tests/tool_registry/`: carga do contrato, `dispatch` nos exits 0, 1 e 2, os três shapes, o teto de 2097152 bytes, a flag nas nove entradas, o install foundation e a ausência de seed.

Prior art:

- `tests/context_builder/` — `test_contract.py` e `test_render.py` mostram o manifesto com a chave `tools`; `test_install.py` e `test_wiring_agents.py` mostram foundation e wiring por texto. O fixture de `--manifest` usa essa chave. O teste não pede ao Context Builder para recalcular a fase.
- `tests/evidence_gate/` — `test_contract.py` e `test_check.py` olham exit e stdout de CLI; `test_install_foundation.py` olha o item da foundation e o que o reinstall preserva. O teto de bytes deste kernel é asserido aqui, sem importar o cap daquele pacote.

Casos mínimos:

- As nove entradas existem, com o `effect` da decisão 7, e o contrato carrega na stdlib.
- Chamada válida de tool `read`, com e sem `--escalated`: exit 0 e `{"ok": true}`.
- Chamada válida de tool `write` com `--escalated`: exit 0 e `{"ok": true}`.
- Tool `write` sem `--escalated`, com nome, mount e args válidos: exit 2, `permission`. O stdout não contém um valor sentinela passado em `--args`.
- Nome fora do catálogo: exit 2, `schema_violation`. O shape não é `retryable`.
- Nome no catálogo e fora da lista `tools`: exit 2, `schema_violation`.
- Campo obrigatório omitido, tipo diferente do declarado e chave extra: exit 2, `schema_violation`. A mensagem cita o campo. O valor sentinela não aparece no stdout.
- `--args` com 2097153 bytes: exit 2, `schema_violation`. Um prefixo distinto desse corpo não aparece no stdout.
- `--args` com 2097152 bytes e o restante válido: a recusa por tamanho não ocorre.
- `--args` que não é JSON: exit 2, `schema_violation`, corpo fora do stdout.
- Manifesto ou contrato em caminho inexistente: exit 2 e `type` diferente de `retryable`.
- YAML inválido: exit 2, `schema_violation`.
- Arquivo que existe e cuja leitura levanta `OSError`: exit 1, `retryable`.
- A mesma chamada duas vezes devolve o mesmo exit e o mesmo JSON, e não cria arquivo de estado.
- `stack_map` inclui `tool-registry.yaml` na foundation always-on, sem `seed: true` de tool registry e sem item novo de `tests/`.
- `.mcp.json` segue com `context7` e `postgres`.
- O texto do ADR 007 segue dizendo que a lista de tools não bloqueia o IDE.
- O pacote `config/tool_registry/` não referencia chamada ao agent-policies nem cliente MCP.

Fora do CI obrigatório: abrir Cursor ou Claude para ver o MCP subir, conectar em Postgres ou Context-7, e qualquer hook novo de Read, Write ou Edit.

---

## Out of Scope

MCP novo. Invocar tool. Conectar em Context-7 ou Postgres. Desligar o always-on do `.mcp.json`. Esconder tool no IDE. Hook novo em Read, Write ou Edit. Chamar agent-policies a partir do dispatcher. Pacote `jsonschema`. `$ref` e `oneOf`. Ecoar argumento ou o corpo do JSON no erro. Cap compartilhado com evidence-gate ou fluxo-events. Seed `.harness/tool-registry`. Agent “tool officer”. Connection string ou segredo no contrato. Rate limit ou quota por usuário. Pipeline, Medallion e AI-DEV-KIT. Reescrita do `.claude/` canônico como se este fosse um projeto-filho. `Makefile`.

---

## SI Considerations

Nível **a**. Dados abertos, sintéticos ou públicos. Sem `[AVISO_LGPD]`. Sem `rules/pii.md` novo. O harness mínimo de `rules/seguranca.md` continua valendo. Sem deny list extra de escrita em produção por causa deste nível.

O contrato guarda nome de tool, `effect` e schema. Não guarda connection string, senha, token nem campo de pessoa. O stdout de sucesso é `{"ok": true}`. O stdout de erro cita tool, shape e campo. O valor do argumento e o corpo recusado ficam de fora.

Vault: não usa cofre. Provedor nenhum. OCI Vault, Azure Key Vault e multi ficam de fora. Sem credencial no YAML e sem credencial na CLI.

Permissões: leitura do `tool-registry.yaml` e do manifesto passado em `--manifest`. Sem escrita de estado, sem DDL, sem produção e sem rede no `dispatch`.

§1.3: o JSON do stdout é local e refere-se a esta chamada. Exit 0 prova que a validação passou. Não prova execução da tool, não bloqueia o IDE e não substitui branch protection. Exit 0 também não prova ausência de PII em outro arquivo.

---

## Further Notes

- Pipeline e Medallion: N/A. Tipo **e**, sem fonte, schema de dados, volume, consumidor Gold, owner de pipeline, Spark ou Databricks. T1–T8 e os gates Bronze, Silver e Gold não se aplicam. Sem AI-DEV-KIT.
- Concorrência: o contrato é só leitura. Sem mutex. A última leitura vale porque não há escrita.
- Autenticação: sem login e sem multi-tenant. A flag `--escalated` é declaração do chamador.
- SLA: best effort. Sem rede, sem alvo de latência e sem meta de disponibilidade. O resultado é o exit e o JSON da própria chamada.
- Git: branch `feat/tool-registry` em `78b5aa7`, igual à base deste SDD. O fetch `git fetch origin` com exit 0 é o do humano em 2026-10-13. Este turno não rodou fetch. `origin/HEAD` continua ausente; o tronco comparado foi `master`. Working tree suja só com o slug `tool-registry` (`.claude/projetos/tool-registry/` e o espelho `.cursor/`). Este PRD não cria commit.
- Não há issue tracker declarado no `CLAUDE.md` deste framework. O PRD fica em `.claude/projetos/tool-registry/02-prd.md` (espelho `.cursor/projetos/tool-registry/02-prd.md`). Não foi aberto issue no GitHub e não foi criado `PRD.md` na raiz do canônico.
- Judge adversarial deste PRD: **pulado** — declaração humana em 2026-10-13. Sem `02b-judge.md`.
- O `/harness-architect` gravou o plano em `03-harness.md`. Não gerou YAML, pacote, testes, cheatsheet, ADR nem entrada no `stack_map`.
- ADR 011 continua por escrever. O kernel continua por implementar. CONTEXT_REBIND não se aplica.

---

## Próximo passo

Harness Plan em `03-harness.md`. Próximo: `/to-tasks` e depois `harness-build`. O architect não gerou o kernel.
