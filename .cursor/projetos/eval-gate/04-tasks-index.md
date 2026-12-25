# Eval Gate — Tasks Index

Slug: `eval-gate`  
Branch: `feat/eval-gate`  
Criado: 2026-10-11

| # | Arquivo | Status | Blocked by |
|---|---|---|---|
| 117 | `tasks/eval-gate/117-contrato-yaml-loader.md` | done | none |
| 118 | `tasks/eval-gate/118-cli-run-report.md` | done | 117 |
| 119 | `tasks/eval-gate/119-golden-rubrica-de.md` | done | 118 |
| 120 | `tasks/eval-gate/120-golden-rubrica-infra.md` | done | 118 |
| 121 | `tasks/eval-gate/121-golden-rubrica-refactor.md` | done | 118 |
| 122 | `tasks/eval-gate/122-judge-wiring-build.md` | done | 118 |
| 123 | `tasks/eval-gate/123-close-scorecard.md` | done | 118 |
| 124 | `tasks/eval-gate/124-install-foundation.md` | done | 117, 122 |
| 125 | `tasks/eval-gate/125-docs-adr-sync.md` | done | 119, 120, 121, 123, 124 |

## Ordem

```text
117 → 118 → (119 ∥ 120 ∥ 121 ∥ 122 ∥ 123)
117 + 122 → 124
119 + 120 + 121 + 123 + 124 → 125
```

## Evidence-gate

Manifestos em `evidencias/tasks/117.yaml`–`125.yaml`. Check com `--entregas` verde nas issues 117–125. As linhas estão em `metrics/entregas.jsonl` com o SHA `5c20642`.
