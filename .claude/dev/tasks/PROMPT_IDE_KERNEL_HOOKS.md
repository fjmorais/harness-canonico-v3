# PROMPT: IDE_KERNEL_HOOKS

## Goal

O Cursor consulta o context-builder antes de executar uma tool quando há fase SDD ativa, e pede o extract do memory-gate no fim do loop do agent, com fallback de auditoria no fim da sessão, sem inventar lição.

## Quality Tier

**Tier:** production

## Context

- IDE alvo: Cursor. Hooks de projeto em `.cursor/hooks.json` e `.cursor/hooks/`.
- Documentação confirmada: `preToolUse` recebe `tool_name` e `tool_input` e só aplica `allow` ou `deny`. Não remove a tool do catálogo. `failClosed: true` bloqueia se o script cair. `sessionEnd` é fire-and-forget e não bloqueia o encerramento. `stop` pode devolver `followup_message` e reabrir o loop; use `loop_limit: 1`.
- ADR 006 WON'T inclui hook de IDE para o extract. ADR 007 decisão 5 diz que a lista não bloqueia o IDE e que não há hook novo. Esta entrega SUPERA essa parte com ADR nova 013. Não reescreva o corpo histórico das ADRs 006 e 007. Acrescente no topo de cada uma uma linha `Supersedida em parte por ADR 013` apontando o que mudou (hook de extract; gate de tools). ADRs permanecem aceitas no restante.
- `tests/context_builder/test_docs.py` exige a prosa `não bloqueia`. Atualize a prosa e o teste para o comportamento novo: a lista orienta e, quando há fase ativa, o hook nega a execução; a tool continua no catálogo.
- CLI extract exige `--slug --funcionou --falhou --nao-repetir`. O hook não tem LLM. Não invente esses três textos.
- Sem fase ativa, o gate de tools PERMITE a chamada. Sem esse fail-open o canônico fica inutilizável no dia a dia.
- Preserve os hooks já existentes (budget-gate e agent-policies). Não os reescreva.
- Dual-runtime: se `.claude/settings.json` ou o hook Claude `PreToolUse` existir, espelhe o gate de tools lá sem quebrar `agent_policies_pretooluse.sh`. O evento Cursor `preToolUse` não existe com o mesmo nome no Claude; não finja. Memory `stop`/`sessionEnd` são do Cursor.
- SI nível a. Não logar `tool_input`, prompt, secret nem PII. No máximo `tool_name` e fase.
- Não implemente Loop 8. Não faça commit.

## Tasks (Prioritized)

### RISKY

- [x] Criar `docs/adr/013-hooks-ide-memory-context.md` e a linha no índice `docs/adr/README.md`. Decisão: (1) fase ativa em arquivo gitignored `.harness/context/active-phase` com `phase` e `slug`, gravado por `context_builder render|write` e limpo por comando explícito `clear-phase` na CLI; ausente = sem gate. (2) `preToolUse` nega tool cujo nome, depois do mapa Cursor→contrato, não está na lista da fase. Mapa mínimo: Shell→Bash, Read→Read, Write→Write, Delete fica de fora da lista e é negado quando há fase. Grep, WebSearch e `MCP:*` não estão no YAML e são negados só com fase ativa. Edit, AskUserQuestion, Task e TodoWrite casam pelo mesmo nome quando a fase os lista. (3) `stop` com loop_limit 1 devolve `followup_message` pedindo o extract com os três argumentos, uma vez por `conversation_id`, carimbo em `.harness/memory/hook-state/`. (4) `sessionEnd` não chama extract. Se o carimbo de extract estiver ausente, grava uma linha de auditoria sem lição em `.harness/memory/hook-state/pending.jsonl` (slug, conversation_id, reason). Fail-open nesse evento.
- [x] Ponteiros de uma linha no topo das ADRs 006 e 007.

### CORE

- [x] CLI do context-builder grava e limpa `active-phase`. Testes em `tests/context_builder/`.
- [x] Módulo puro `config/context_builder/tool_gate.py` (decisão allow/deny sem Cursor). Testes de fase ausente, tool permitida, tool negada, MCP negado, mapa Shell→Bash.
- [x] Script `.cursor/hooks/context_tools_pretooluse.py` lê stdin JSON, chama o módulo, imprime só `permission` e mensagens curtas. `failClosed: true` no `hooks.json`. Sem matcher, para cobrir MCP e Grep.
- [x] Módulo puro `config/memory_gate/session_hook.py` para o texto do followup e para a linha de auditoria, sem chamar extract. Testes: segunda vez no mesmo conversation_id não pede de novo; sessionEnd sem carimbo grava pending; sessionEnd com carimbo não duplica.
- [x] Scripts `.cursor/hooks/memory_gate_stop.py` e `memory_gate_session_end.py`. `stop` com `loop_limit: 1` e `failClosed: false`. `sessionEnd` com `failClosed: false`.
- [x] Gitignore dos estado `.harness/context/` e `.harness/memory/hook-state/`, no mesmo estilo de `.harness/budget/`.
- [x] Atualizar cheatsheets, `docs/context-builder.md`, `CLAUDE.md` e `AGENTS.md` só nas frases que hoje dizem que não há hook. Rodar o sync de AGENTS se o projeto tiver o script `sync_agents_from_claude.py` e o CLAUDE.md tiver mudado.
- [x] Atualizar `sketch/harness-evolution/plan.md`, `passo-a-passo.md` e `INVENTARIO-E-EVOLUCAO-HARNESS.md`: Loop 1 e Loop 2 deixam de dizer que a ausência de hook é ressalva. A ressalva nova, se ficar, é só: o catálogo do Cursor continua mostrando a tool; o hook nega a execução quando há fase ativa. Loops 3–6 permanecem com as ressalvas antigas.

### POLISH

- [x] Testes dos scripts com stdin falso, sem rede e sem Cursor aberto.
- [x] `python -m config.evidence_gate` não é obrigatório. Rode os testes dos dois pacotes.

## Exit Criteria

- [x] `python -m pytest tests/context_builder tests/memory_gate -q` sai 0
- [x] `python -m ruff check config/context_builder config/memory_gate .cursor/hooks tests/context_builder tests/memory_gate` sai 0
- [x] Fase ausente: um JSON `preToolUse` de Grep recebe `allow`
- [x] Fase 1 ativa: Grep recebe `deny` e Read recebe `allow`
- [x] `sessionEnd` não chama `memory_gate extract`
- [x] ADR 013 existe e 006/007 apontam para ela

## Config

```yaml
mode: afk
quality_tier: production
max_iterations: 20
max_retries: 2
circuit_breaker: 3
small_steps: true
feedback_loops:
  - python -m pytest tests/context_builder tests/memory_gate -q
```
