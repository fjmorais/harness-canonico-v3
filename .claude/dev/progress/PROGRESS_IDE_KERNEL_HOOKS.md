# PROGRESS: IDE_KERNEL_HOOKS

- **Modo:** afk
- **Branch:** `feat/ide-kernel-hooks`
- **SHA do tip (sem commit):** `a2d6d116b04b8ddc0043c65c0218471a328ccbfa`
- **Saída:** EXIT_COMPLETE (0)

## Summary

| Métrica | Valor |
|---|---|
| Tasks | 11/11 |
| Exit criteria | 6/6 |
| Iterações | 1 |
| Retries | 0 |
| Circuit breaker | fechado |

## Tasks

| Prioridade | Task | Status |
|---|---|---|
| RISKY | ADR 013 + índice | completa |
| RISKY | Ponteiros nas ADRs 006 e 007 | completa |
| CORE | CLI `active-phase` / `clear-phase` | completa |
| CORE | `tool_gate.py` | completa |
| CORE | `preToolUse` Cursor | completa |
| CORE | `session_hook.py` | completa |
| CORE | `stop` e `sessionEnd` | completa |
| CORE | gitignore | completa |
| CORE | cheatsheets, spec, CLAUDE.md, AGENTS.md | completa |
| CORE | sketch loops 1 e 2 | completa |
| POLISH | testes de stdin e pytest dos dois pacotes | completa |

## Exit criteria

- [x] pytest dos dois pacotes sai 0
- [x] ruff sai 0
- [x] fase ausente: Grep recebe allow
- [x] fase 1: Grep deny, Read allow
- [x] sessionEnd não chama extract
- [x] ADR 013 existe; 006 e 007 apontam para ela

## Decisões

- Sem fase ativa o gate permite a chamada.
- A lista usada é a do `context-builder.yaml`, não o override `## Context` da task.
- `session_id` do `sessionEnd` entra no campo `conversation_id` quando esse campo não vem no payload.
- Sem `conversation_id`, o `stop` não pede de novo (não há como carimbar). O `sessionEnd` ainda audita.
- Hooks de budget e de agent-policies foram preservados.
- Não houve commit.
