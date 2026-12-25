# ADR 017 — Memory Gate: aprovação, run-id e bloqueio de dado pessoal

- **Status:** Aceita
- **Data:** 2026-10-14
- **Decisores:** mantenedores do Agent Harness Canônico

## Contexto

O memory-gate gravava a lição assim que o agente pedia. Repetir o pedido duplicava o registro. O resumo em Markdown era escrito à parte do JSONL. Não havia bloqueio de CPF ou e-mail, e a leitura devolvia também o que ninguém tinha aprovado.

## Decisão

1. `extract` propõe a lição com `--run-id`. O status fica `pending`. O mesmo run-id não grava outra linha.
2. Uma pessoa `aprovar` torna a lição legível, ou `dispensar` com motivo. A dispensa fica registrada e não entra no prefetch.
3. `MEMORY.md` é reescrito a partir das lições aprovadas no JSONL. Não é mais um segundo escritor independente.
4. CPF formatado ou e-mail bloqueiam a gravação. `--excecao-pii` com motivo registra a exceção e a lição continua pendente até a aprovação.
5. `pendencias` lista o que ainda não teve decisão.
6. O fechamento do SDD e do Dev Loop cita extract, aprovar e dispensar. O prefetch continua fail-soft e só devolve lição aprovada, ou linha antiga sem status.
7. O scanner não prova ausência de todo dado pessoal. A CLI continua sem LLM.

## Alternativas

- Gerar a lição sozinho: rejeitada, porque o texto precisa de uma pessoa.
- Manter a duplicação: rejeitada, porque o fechamento repetido sujava a memória.
- Guardar só o Markdown: rejeitada, porque o JSONL continua sendo o registro principal.

## Consequências

- Lição pendente não aparece no prefetch.
- Aprovar duas vezes não duplica o bloco.
- Linha antiga sem `status` continua legível.

## Impacto em SI/LGPD

SI **a**. O bloqueio cobre CPF formatado e e-mail. Não cobre nome, telefone nem documento sem máscara. A exceção grava o motivo, não o valor do dado.
