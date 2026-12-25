# ADR 016 — Context Builder: sessão, ferramentas da tarefa e handoff obrigatório

- **Status:** Aceita
- **Data:** 2026-10-14
- **Decisores:** mantenedores do Agent Harness Canônico

## Contexto

O anel Context estava parcial. A fase só valia enquanto um arquivo único estava ligado, a lista da tarefa não mudava o que o Cursor podia executar, e o handoff era gravado sem garantia de leitura na fase seguinte. Duas sessões no mesmo repositório compartilhavam esse arquivo.

## Decisão

1. A lista da fase é o teto. Se a tarefa declara `tools` em `## Context`, a lista efetiva é o recorte dessa declaração. Ferramenta fora da fase recusa o render.
2. Entrar numa fase grava a fase da sessão. A fase 0 não exige handoff. Da fase 1 em diante, o render exige o handoff da fase anterior, confirma a leitura e recusa handoff ausente ou de outra fase.
3. Cada `--session` (ou `conversation_id` do hook) tem o próprio arquivo. Um chat não lê a fase já reivindicada por outro.
4. O `HANDOFF.md` continua sendo o texto atual. Cada gravação também entra em `HANDOFF-HISTORICO.md`.
5. O encerramento chama `clear-phase` e remove a fase da sessão local e a cópia que ela reivindicou.
6. A tool continua visível no catálogo. O hook nega a execução.

## Alternativas

- Manter a lista só da fase e o arquivo único: rejeitada, porque a tarefa e a segunda sessão não tinham efeito.
- Esconder ferramentas no catálogo do Cursor: rejeitada, porque o hook não remove a tool da lista do IDE.
- Tratar o handoff como texto opcional: rejeitada, porque a fase seguinte seguia sem o resumo anterior.

## Consequências

- Pular da fase 0 para a fase 2 sai 1.
- Duas gravações repetem o bloco no histórico e substituem o arquivo atual.
- Sem `conversation_id`, o hook usa a sessão local.

## Impacto em SI/LGPD

SI **a**. Sem scanner. O agent continua responsável por não colocar dado pessoal nas seções. Exit 0 não prova ausência de PII.
