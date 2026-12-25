# Concept API key signing + esqueleto do pytest

**Status:** done  
**Blocked by:** none

## What to build

Primeira fatia ponta a ponta do KB: o concept que separa **autenticação** (`~/.oci/config` + PEM =
API signing) do **conteúdo do vault** (OCIDs no config do projeto, que em regra não muda na
rotação), explica o trio user OCID + fingerprint + PEM da **mesma** key e que cada usuário de SO
tem o próprio `$HOME/.oci/`. Registrado no capability map do KB e no índice global de KBs,
espelhado em `.cursor/`, e coberto pelo esqueleto do teste novo (espelho, referência no índice,
guardrail de SI) que as próximas tasks estendem.

## Acceptance criteria

- [x] Concept existe em `.claude/` e `.cursor/` com conteúdo idêntico — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_arquivos_novos_espelhados
- [x] `index.md` do `oci-vault` e `kb/_index.yaml` referenciam o concept (dois runtimes); description do `oci-vault` no índice cita rotação de API key — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_indices_referenciam_arquivos_novos
- [x] Nenhum OCID não-placeholder, bloco `BEGIN ... PRIVATE KEY` ou fingerprint não-placeholder nos arquivos do slug — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_guardrail_si_sem_credencial_real
- [x] Concept distingue config do projeto (OCIDs) de `~/.oci/config` e cita o trio — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_concept_distingue_auth_de_conteudo
- [x] Cada afirmação técnica tem marcador `> Fonte:` — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_marcadores_de_fonte
- [x] Testes existentes de `cloud-secrets` continuam verdes — tested by: tests/data_engineering/test_cloud_secrets_catalog.py

## Notes

- SI nível b: só placeholders (`ocid1.<tipo>.oc1..<PLACEHOLDER>`, `xx:xx:...`).
- `mcp_validated` / `confidence` continuam `null`.
- O teste usa listas parametrizáveis dos arquivos do slug para as tasks 156–158 só acrescentarem.
- Fonte: `.claude/projetos/kb-oci-rotacao-api-key/02-prd.md` e `03-harness.md`.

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
