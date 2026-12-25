# Reliability dev-session — Tasks Index

Slug: `reliability-dev-session`  
Branch: `feat/reliability-dev-session`  
Criado: 2026-10-13

| # | Arquivo | Status | Blocked by |
|---|---|---|---|
| 148 | `tasks/reliability-dev-session/148-contrato-check-pending.md` | done | none |
| 149 | `tasks/reliability-dev-session/149-skip-ask-rerun.md` | done | 148 |
| 150 | `tasks/reliability-dev-session/150-breaker-reset.md` | done | 148 |
| 151 | `tasks/reliability-dev-session/151-teto-io-fail-closed.md` | done | 148 |
| 152 | `tasks/reliability-dev-session/152-lock-duas-sessoes.md` | done | 148 |
| 153 | `tasks/reliability-dev-session/153-wiring-executor-dev-loop.md` | done | 149, 150 |
| 154 | `tasks/reliability-dev-session/154-install-docs-adr.md` | done | 149, 150, 151, 152 |

## Ordem

```text
148 → (149 ∥ 150 ∥ 151 ∥ 152) → 153
149 + 150 + 151 + 152 → 154
```

Fonte: `02-prd.md` e `03-harness.md`. Numeração global depois da 147 (tool-registry). O kernel ainda não existe.
