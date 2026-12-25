# Governance Reforçada — Tasks Index

Slug: `governance-reforcada`  
Branch: `feat/governance-reforcada`  
Criado: 2026-10-12

| # | Arquivo | Status | Blocked by |
|---|---|---|---|
| 133 | `tasks/governance-reforcada/133-severidade-pr-push-tronco.md` | done | none |
| 134 | `tasks/governance-reforcada/134-familias-airflow-uc-perfil.md` | done | 133 |
| 135 | `tasks/governance-reforcada/135-generate-lista-estatica.md` | done | 134 |
| 136 | `tasks/governance-reforcada/136-skill-pii-scan.md` | done | 134 |
| 137 | `tasks/governance-reforcada/137-policy-block-run-id.md` | done | 133 |
| 138 | `tasks/governance-reforcada/138-install-seed-keep.md` | done | 135, 136 |
| 139 | `tasks/governance-reforcada/139-playbook-docs-adr.md` | done | 137, 138 |

## Ordem

```text
133 → (134 ∥ 137)
134 → (135 ∥ 136)
135 + 136 → 138
137 + 138 → 139
```

Fonte: `02-prd.md` e `03-harness.md`. Numeração global depois da 132 (budget-gate).
