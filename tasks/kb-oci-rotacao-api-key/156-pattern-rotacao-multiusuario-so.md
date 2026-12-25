# Pattern de rotação de API key multiusuário de SO

**Status:** done  
**Blocked by:** tasks/kb-oci-rotacao-api-key/155-concept-api-key-signing.md

## What to build

O pattern que um engenheiro segue para rotacionar a API key num nó de borda onde mais de um
usuário de SO executa jobs. Abre com a **lição central** em destaque: gerar o par novo, salvar o
PEM e editar o `config` de um usuário só não resolve — é preciso editar o `config` (user +
fingerprint + `key_file`) em **cada** usuário de SO; no incidente de referência, `hadoop` e
`airflow`. Depois: tabela de papéis (placeholders + exemplos), pré-requisitos (incl. policy IAM),
checklist sem downtime (key antiga ativa até o teste passar em todos), permissões 700/600/`chown`,
`key_file` absoluto sem comentário inline, teste rápido por usuário de SO, "não reiniciar por
padrão" (exceção systemd), revogação por último, limpeza do PEM antigo com confirmação e registro
sem valores, `spark-submit` opcional. Entra no capability map, no quick-reference e no índice.

## Acceptance criteria

- [x] Pattern espelhado e referenciado nos índices — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_arquivos_novos_espelhados + tests/data_engineering/test_kb_oci_api_key_rotation.py::test_indices_referenciam_arquivos_novos
- [x] Cita `airflow` e `hadoop` e a edição do `config` em cada usuário de SO, antes do checklist — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_rotacao_licao_central_no_topo
- [x] Teste rápido usa `--noprofile --norc` e não fatia o valor do secret — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_rotacao_smoke_sem_profile_e_sem_vazar
- [x] Contém a regra de não reiniciar por padrão e a exceção do systemd — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_rotacao_sem_restart_default
- [x] Key antiga revogada só depois do teste em todos os usuários de SO (sem downtime) — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_rotacao_sem_downtime
- [x] Permissões ancoradas nos comandos do checklist (`install -d -m 700`, `chmod 600` em `config` e PEM, `chown <os_user>:<os_user>`) — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_rotacao_permissoes_por_usuario (ajuste da revisão humana)
- [x] Guardrail SI e marcadores de fonte também cobrem este arquivo — tested by: tests/data_engineering/test_kb_oci_api_key_rotation.py::test_guardrail_si_sem_credencial_real + tests/data_engineering/test_kb_oci_api_key_rotation.py::test_marcadores_de_fonte

## Notes

- Comandos com `<os_user_orquestrador>` / `<os_user_manual>`; `airflow` / `hadoop` só como exemplos.
- Saída do teste rápido: `OK` + valor não vazio — nunca trecho do secret.
- Nenhum hostname, DAG, repo ou username OCI de pessoa.

## Fechamento (2026-11-04)

- Gate: pytest do slug 46/46 verde; regressões `cloud-secrets`/install verdes; ruff + mypy limpos no
  teste novo. Suíte global: 2 falhas + 6 erros de coleta **pré-existentes e fora do slug**
  (`yaml` ausente na `.venv`; `data-engineering.yaml` fora do HEAD; prosa do install-harness).
  `uv` indisponível na máquina — ferramentas rodadas via `.venv`.
- Evidence-gate: `collect`→`check` verde (`.claude/projetos/kb-oci-rotacao-api-key/evidencias/tasks/NN.yaml`).
- Revisor: auto-revisão na sessão de build (hook da fase 3 bloqueou o subagent) **e revisão
  independente** em sessão separada (2026-11-04): `aprovado com ressalvas`, 0 bloqueantes,
  3 ressalva(s) aplicável(is) a esta task (notes desatualizadas; entregas com auto-revisão; teste de permissão frouxo). Ajuste aplicado: `test_rotacao_permissoes_por_usuario` ancora 700/600/`chown` nos comandos (antes bastava "700"/"600" soltos no texto).
- Commit `0e1d8c3` (entrega) + `07cfc94` (entregas/status); ajustes da revisão em commit próprio.
- **Change-failure (DoD, sinal lagging):** mudança pedida em revisão humana (teste de permissão). Não gravado como linha no `entregas.jsonl` porque `tests/fluxo_events/test_backfill_commits.py::test_other_issues_untouched` exige `commit` em toda linha e o formato lagging do `metrics/README.md` não tem esse campo — divergência registrada na retro.
