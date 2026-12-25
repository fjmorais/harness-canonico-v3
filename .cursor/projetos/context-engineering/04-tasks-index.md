# Context Engineering — Tasks Index

Slug: `context-engineering`  
Branch: `feat/context-engineering`  
Criado: 2026-10-11

| # | Arquivo | Status | Blocked by |
|---|---|---|---|
| 107 | `tasks/context-engineering/107-contrato-yaml-loader.md` | done | none |
| 108 | `tasks/context-engineering/108-cli-render-default.md` | done | 107 |
| 109 | `tasks/context-engineering/109-cli-render-override.md` | done | 108 |
| 110 | `tasks/context-engineering/110-cli-render-recusa.md` | done | 108 |
| 111 | `tasks/context-engineering/111-cli-write-handoff.md` | done | 107 |
| 112 | `tasks/context-engineering/112-cli-espelho-cursor.md` | done | 108, 111 |
| 113 | `tasks/context-engineering/113-skill-context-handoff.md` | done | 108 |
| 114 | `tasks/context-engineering/114-wiring-agents-exit.md` | done | 111, 113 |
| 115 | `tasks/context-engineering/115-install-foundation.md` | done | 107, 113 |
| 116 | `tasks/context-engineering/116-docs-adr-sync.md` | done | 114, 115 |

## Ordem

```text
107 → (108 ∥ 111)
108 → (109 ∥ 110 ∥ 113)
108 + 111 → 112
111 + 113 → 114
107 + 113 → 115
114 + 115 → 116
```

## Evidence-gate

Manifestos coletados em `evidencias/tasks/107.yaml`–`116.yaml`. Check sem `--entregas` verde. `metrics/entregas.jsonl` não foi appendado: não houve commit.
