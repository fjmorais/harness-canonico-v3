# context-builder — cheatsheet (1 página)

Kernel de **contexto** do fluxo SDD: manifesto da fase + handoff do slug.
Contexto não é memória (memory-gate), não é aceite (evidence-gate), não é
telemetria (fluxo-events), não é deny de shell (agent-policies) e não é
scorecard (`metrics/entregas.jsonl`). Não unifica com esses kernels.

## CLI

```bash
python -m config.context_builder render --slug {slug} --phase {0-4} [--task PATH]
python -m config.context_builder write --slug {slug} --phase {0-4} \
  --decisoes "..." --pendencias "..." --arquivos "..." --proximo "..."
python -m config.context_builder clear-phase
```

Sem LLM. Sem `|| true` nestes comandos. O prefetch do memory-gate no build
continua fail-soft e separado.

## Arquivos

| Arquivo | Papel |
|---|---|
| `.claude/projetos/{slug}/context-manifest.yaml` | paths da fase (select) |
| `.claude/projetos/{slug}/HANDOFF.md` | quatro seções da fase atual |
| `.claude/projetos/{slug}/HANDOFF-HISTORICO.md` | cada gravação, sem apagar as anteriores |
| `.harness/context/active-phase` | fase da sessão local (gitignored) |
| `.harness/context/sessions/{id}.yaml` | fase de outra sessão |

Se `.cursor/projetos/` existir, a mesma chamada grava a cópia. Se não existir,
sai 0 só no lado Claude.

## Select

Chave presente em `## Context` substitui a lista, exceto `tools`: a tarefa só pode
estreitar as ferramentas da fase. Ferramenta fora da fase sai 1. Chave ausente
mantém o default. Seção ausente mantém a fase inteira. Path ausente ou fase
desconhecida sai 1 e não grava. Da fase 1 em diante, o render exige o handoff
da fase anterior e confirma a leitura. Handoff ausente ou de outra fase sai 1.

## Limite da lista de tools

A lista de tools orienta o agent. A tool continua no catálogo do Cursor.
Sem fase ativa, o hook permite a chamada. Com fase ativa, `preToolUse` nega
a execução quando o nome, depois do mapa, não está na lista efetiva da sessão.
`clear-phase` remove o gate da sessão local e da cópia que ela reivindicou.
`--session` separa dois chats. Sem id, vale a sessão local.

## Install

Foundation copia `context-builder.yaml`, o pacote `config/context_builder/` e
a skill `context-handoff`. Sem seed em `.harness/`.

## SI

Nível **a**. Exit 0 do write não prova ausência de PII (§1.3). Sem scanner.
