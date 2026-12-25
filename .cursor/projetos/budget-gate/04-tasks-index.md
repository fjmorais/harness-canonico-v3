# Budget Gate — Tasks Index

Slug: `budget-gate`  
Branch: `feat/budget-gate`  
Criado: 2026-10-11

| # | Arquivo | Status | Blocked by |
|---|---|---|---|
| 126 | `tasks/budget-gate/126-contrato-cli-sessao.md` | done | none |
| 127 | `tasks/budget-gate/127-slug-trecho-ativo.md` | done | 126 |
| 128 | `tasks/budget-gate/128-hook-eventos-failopen.md` | done | 127 |
| 129 | `tasks/budget-gate/129-custo-delta-scorecard.md` | done | 127 |
| 130 | `tasks/budget-gate/130-wiring-sdd-ship.md` | done | 127 |
| 131 | `tasks/budget-gate/131-install-hooks-gitignore.md` | done | 126, 128 |
| 132 | `tasks/budget-gate/132-docs-adr-sync.md` | done | 129, 130, 131 |

## Ordem

```text
126 → 127 → (128 ∥ 129 ∥ 130)
126 + 128 → 131
129 + 130 + 131 → 132
```

Fonte: `02-prd.md` e `03-harness.md`. Numeração global depois da 125 (eval-gate).
