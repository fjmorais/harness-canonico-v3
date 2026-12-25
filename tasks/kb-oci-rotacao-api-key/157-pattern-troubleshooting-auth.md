# Pattern de troubleshooting de auth OCI

**Status:** done  
**Blocked by:** tasks/kb-oci-rotacao-api-key/155-concept-api-key-signing.md

## What to build

A matriz sintoma → causa → ação que o on-call consulta: `401 NotAuthenticated` (trio incoerente,
key inativa — diagnosticar antes de suspeitar do OCID do secret), `403` (autenticou, falta policy
IAM `read secret-bundles`, exemplo em placeholders), `InvalidKeyFilePath` (path não absoluto ou
comentário inline), "manual OK, DAG falha" (`~/.oci` do usuário do orquestrador desatualizado),
ruído de pyenv/profile. Inclui os dois anti-patterns separados: só um usuário de SO atualizado;
PEM copiado sem editar user/fingerprint. Entra no capability map, no quick-reference e no índice.

## Acceptance criteria

- [x] Pattern espelhado e referenciado nos índices — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_arquivos_novos_espelhados + tests/data_engineering/test_kb_oci_api_key_rotation.py::test_indices_referenciam_arquivos_novos
- [x] Contém `401`, `403`, `InvalidKeyFilePath` e o caso "manual OK, DAG falha" — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_troubleshooting_cobre_sintomas
- [x] Os dois anti-patterns aparecem separados — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_troubleshooting_dois_anti_patterns
- [x] Guardrail SI e marcadores de fonte cobrem este arquivo — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_guardrail_si_sem_credencial_real + tests/data_engineering/test_kb_oci_api_key_rotation.py::test_marcadores_de_fonte

## Notes

- Independente da task 156; se a 156 já existir, linkar entre os dois patterns.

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
