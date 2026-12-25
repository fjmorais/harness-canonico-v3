# ADR 007 — Kernel context-builder (contexto por fase SDD)

Supersedida em parte por ADR 013 — com fase ativa o hook nega a execução; a tool continua no catálogo.
Supersedida em parte por ADR 016 — a tarefa estreita as ferramentas, a sessão fica isolada e a fase seguinte exige o handoff anterior.

- **Status:** Aceita
- **Data:** 2026-10-11
- **Decisores:** mantenedores do Agent Harness Canônico
- **Contexto:** ship `context-engineering` (PRD `02-prd.md`, harness `03-harness.md`)

## Contexto

A sessão do agent carrega contexto demais. Memória episódica já tem o
memory-gate. Aceite, telemetria e deny de shell também têm dono. O recorte de
KB, skill e tools por fase SDD não tinha.

## Decisão

1. Um kernel só: `context-builder` (`context-builder.yaml` + `config/context_builder/`
   + CLI `render|write`). Não fundir com memory-gate, evidence-gate, fluxo-events,
   agent-policies nem `metrics/entregas.jsonl`.
2. O prefetch do memory-gate na fase 3 é texto no manifesto. Este pacote não
   importa `config.memory_gate`.
3. `render` grava paths. `write` grava quatro seções no `HANDOFF.md` do slug e
   substitui o arquivo. Sem LLM e sem teto de bytes.
4. `## Context` na task: chave presente substitui; chave ausente mantém o default.
5. A lista de tools orienta o agent e não bloqueia tool no IDE. Não há hook novo
   e não há registry.
6. Install foundation sem seed. A skill `context-handoff` só roteia o write.
   A skill `handoff` antiga permanece.

## Consequências

- O manifesto nasce de novo no enter. O handoff da fase que sai é o compress
  que a sessão nova lê.
- Path ausente faz o render sair 1. Isso não esconde tool no IDE.
- Filhos recebem o contrato e a skill. Não recebem um store global de handoff.

## Impacto em SI/LGPD

SI **a**. Sem scanner. Sem cofre. A CLI não lê secret e não chama rede. O agent
não coloca PII nas seções. Honesty §1.3: exit 0 do write não prova ausência de PII.
