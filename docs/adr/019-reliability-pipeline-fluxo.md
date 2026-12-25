# ADR 019 — Reliability: pipeline e fluxo perguntam na volta

- **Status:** Aceita
- **Data:** 2026-10-15
- **Decisores:** mantenedores do Agent Harness Canônico

## Contexto

O reliability-gate lembrava o passo arriscado só no Dev Loop e parava depois de três falhas seguidas de `/validar`. Pipeline de dados e fluxo do projeto não tinham caderno. A ADR 012 deixou essa cobertura de fora de propósito.

## Decisão

1. Pipeline e fluxo do projeto passam a lembrar o passo já disparado. A pessoa é perguntada quando o passo ficou no meio. Não há cópia da pasta de trabalho.
2. O kernel não religa job, não repara dado e não altera tabela. Pular ou repetir só acontece quando a pessoa chama `skip` ou `rerun`.
3. Os cadernos são três arquivos: `LEDGER_{NOME}.jsonl` no Dev Loop, `LEDGER_PIPELINE_{PROJETO}.jsonl` e `LEDGER_FLUXO_{SLUG}.jsonl`. Os verbos continuam `check|record|status|skip|rerun|reset`.
4. A linha de pipeline e de fluxo guarda o código do passo, o projeto e a etapa, por hash. O texto do comando não entra.
5. A trava de três falhas de `/validar` continua só no Dev Loop. `record --breaker` e `reset` nesse outro caderno não gravam.
6. O pacote não chama agent-policies, não cria hook e não grava comando, segredo nem dado pessoal.

## Alternativas

- Guardar uma cópia da pasta de trabalho. Rejeitada: levaria arquivo pela metade, segredo e dado pessoal.
- Rodar o job de novo sozinho. Rejeitada: o kernel não conserta pipeline.
- Juntar os três cadernos no ledger do Dev Loop. Rejeitada: um passo de pipeline pareceria tarefa avulsa.

## Consequências

- Um passo de pipeline ou do fluxo, parado no meio, faz o `check` seguinte perguntar.
- A trava das três falhas do Dev Loop não muda por causa desses cadernos.
- A ADR 012 segue aceita no resto, inclusive sem hook e sem officer.

## Impacto em SI/LGPD

SI **a**. Sem `[AVISO_LGPD]`. A linha nova não leva comando, segredo nem dado pessoal. Honesty §1.3: o JSONL é local e forjável. Exit 0 não prova ausência de PII e não substitui o freio.
