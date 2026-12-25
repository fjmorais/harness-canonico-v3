# ADR 013 — Hooks de IDE para memory-gate e context-builder

- **Status:** Aceita
- **Data:** 2026-10-14
- **Decisores:** mantenedores do Agent Harness Canônico
- **Contexto:** gate de tools no Cursor e pedido de extract no fim do loop

## Contexto

A ADR 006 deixou o extract sem hook de IDE. A ADR 007 disse que a lista de
tools não bloqueia o IDE e que não há hook novo. O Cursor já tem hooks de
projeto. Dá para consultar a fase antes da tool e pedir a lição no fim do
loop sem tirar a tool do catálogo e sem a CLI inventar texto.

O corpo das ADRs 006 e 007 permanece aceito no restante. Esta ADR substitui
só o ponto do hook de extract e o ponto do gate de tools.

## Decisão

1. A fase ativa fica em `.harness/context/active-phase`, gitignored, com
   `phase` e `slug`. `python -m config.context_builder render` e `write`
   gravam o arquivo. `clear-phase` apaga. Arquivo ausente significa sem gate:
   a chamada é permitida.
2. O `preToolUse` do Cursor nega a tool cujo nome, depois do mapa
   Cursor→contrato, não está na lista da fase em `context-builder.yaml`.
   Mapa mínimo: `Shell`→`Bash`, `Read`→`Read`, `Write`→`Write`. `Delete` não
   está na lista e é negado quando há fase. `Grep`, `WebSearch` e nomes
   `MCP:*` não estão no YAML e são negados só com fase ativa. `Edit`,
   `AskUserQuestion`, `Task` e `TodoWrite` casam pelo mesmo nome quando a
   fase os lista. A tool continua no catálogo. O hook não tem matcher, para
   cobrir MCP e Grep. `failClosed: true`.
3. O `stop` do Cursor, com `loop_limit: 1` e `failClosed: false`, devolve
   `followup_message` pedindo
   `python -m config.memory_gate extract --slug … --funcionou … --falhou … --nao-repetir …`.
   Uma vez por `conversation_id`. O carimbo fica em
   `.harness/memory/hook-state/`. O hook não inventa os três textos e não
   chama extract.
4. O `sessionEnd` não chama extract. Se o carimbo estiver ausente, grava uma
   linha sem lição em `.harness/memory/hook-state/pending.jsonl` com `slug`,
   `conversation_id` e `reason`. O evento é fail-open e não bloqueia o
   encerramento.
5. O Claude, se tiver `PreToolUse`, recebe o mesmo gate de tools num bloco
   sem matcher, ao lado de `agent_policies_pretooluse.sh`. O evento não se
   chama `preToolUse`. `stop` e `sessionEnd` de memória são do Cursor.
6. Sem fase ativa o gate permite a chamada. Hooks de budget e de
   agent-policies permanecem. A lista do gate é a do YAML da fase, não o
   override `## Context` da task.

### WON'T

- Chamar `extract` a partir do hook
- Inventar `--funcionou`, `--falhou` ou `--nao-repetir`
- Remover a tool do catálogo do Cursor
- Loop 8 (ontologia, skill de negócio)
- Hook de memória no Claude
- Agent novo para este gate

## Consequências

- Sem `render` ou `write`, o dia a dia do canônico não passa pelo gate.
- `clear-phase` é o desligamento explícito.
- Fase ativa e arquivo ilegível: o `preToolUse` com `failClosed` nega.
- O catálogo do Cursor continua mostrando a tool. A execução é que o hook nega.

## Impacto em SI/LGPD

SI **a**. O hook não loga `tool_input`, prompt, secret nem PII. A mensagem
cita no máximo o nome da tool (depois do mapa) e a fase. O carimbo guarda
`conversation_id` e slug, sem lição. Honesty §1.3: o carimbo local não prova
que o extract rodou.
