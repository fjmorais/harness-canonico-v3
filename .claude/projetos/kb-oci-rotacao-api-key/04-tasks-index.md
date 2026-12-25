# KB OCI — rotação de API key multiusuário de SO — Índice de tasks

Fonte: `02-prd.md` · `03-harness.md` · criado em 2026-11-04 (fatiamento aprovado pelo usuário).
Teste do slug: `tests/data_engineering/test_kb_oci_api_key_rotation.py`.

| # | Task | Status | Blocked by |
|---|---|---|---|
| 155 | [concept-api-key-signing](../../../tasks/kb-oci-rotacao-api-key/155-concept-api-key-signing.md) | done | none |
| 156 | [pattern-rotacao-multiusuario-so](../../../tasks/kb-oci-rotacao-api-key/156-pattern-rotacao-multiusuario-so.md) | done | 155 |
| 157 | [pattern-troubleshooting-auth](../../../tasks/kb-oci-rotacao-api-key/157-pattern-troubleshooting-auth.md) | done | 155 |
| 158 | [descoberta-skill-airflow](../../../tasks/kb-oci-rotacao-api-key/158-descoberta-skill-airflow.md) | done | 156, 157 |

Ordem: `155 → (156 ∥ 157) → 158`

## Próximo passo

`harness-ship` — commit `0e1d8c3`; entregas 155–158 gravadas.
