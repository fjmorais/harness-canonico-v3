# Descoberta: skill cloud-secrets, auth-dual e airflow

**Status:** done  
**Blocked by:** tasks/kb-oci-rotacao-api-key/156-pattern-rotacao-multiusuario-so.md, tasks/kb-oci-rotacao-api-key/157-pattern-troubleshooting-auth.md

## What to build

Ligar o conteúdo novo aos pontos de entrada do agente: a description da skill `cloud-secrets`
passa a disparar para "401 NotAuthenticated", "rotação de API key OCI", "InvalidKeyFilePath",
"~/.oci/config" e "get_secret_bundle"; a ponte JIT da skill para o `oci-vault` cita rotação
multiusuário de SO e troubleshooting 401/403; `auth-dual` ganha só um ponteiro para os novos
arquivos; o quick-reference do KB `airflow` ganha uma linha após AF-07 apontando para o
troubleshooting do `oci-vault`. Tudo espelhado em `.cursor/`.

## Acceptance criteria

- [x] Description da `cloud-secrets` contém `401` e `rotação` (dois runtimes) — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_skill_cloud_secrets_gatilhos
- [x] `airflow/quick-reference.md` aponta para `oci-vault/patterns/auth-troubleshooting.md` (dois runtimes) — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_airflow_cross_link
- [x] `auth-dual.md` aponta para os arquivos novos — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_auth_dual_ponteiro
- [x] Espelho da skill e dos KBs editados idêntico — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_arquivos_editados_espelhados
- [x] Testes existentes de `cloud-secrets` e de install continuam verdes — tested by: tests/data_engineering/test_cloud_secrets_catalog.py + tests/data_engineering/test_install_cloud_secrets.py

## Notes

- `auth-dual.md` sem reescrita — só o ponteiro.
- Checklist soft para o `revisor-codigo` no fechamento: ver `01-grill.md` § camada soft.

## Fechamento (2026-11-04)

- Gate: pytest do slug 46/46 verde; regressões `cloud-secrets`/install verdes; ruff + mypy limpos no
  teste novo. Suíte global: 2 falhas + 6 erros de coleta **pré-existentes e fora do slug**
  (`yaml` ausente na `.venv`; `data-engineering.yaml` fora do HEAD; prosa do install-harness).
  `uv` indisponível na máquina — ferramentas rodadas via `.venv`.
- Evidence-gate: `collect`→`check` verde (`.claude/projetos/kb-oci-rotacao-api-key/evidencias/tasks/NN.yaml`).
- Revisor: auto-revisão na sessão de build (hook da fase 3 bloqueou o subagent) **e revisão
  independente** em sessão separada (2026-11-04): `aprovado com ressalvas`, 0 bloqueantes,
  2 ressalva(s) aplicável(is) a esta task (notes desatualizadas; entregas com auto-revisão).
- Commit `0e1d8c3` (entrega) + `07cfc94` (entregas/status); ajustes da revisão em commit próprio.
