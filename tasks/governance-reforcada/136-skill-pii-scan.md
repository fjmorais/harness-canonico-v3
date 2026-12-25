# Skill pii-scan

**Status:** done  
**Blocked by:** tasks/governance-reforcada/134-familias-airflow-uc-perfil.md

## What to build

Uma skill, nos dois runtimes, olha só o diff preparado para commit. CPF ou e-mail fazem a skill falhar, mostrando arquivo, tipo e valor mascarado. O valor cru não aparece. Diff vazio e legível passa. Se o git não devolve o diff, a skill sai 1 e não imprime conteúdo. Uma lista de globs no perfil isenta caminho. Lista vazia não isenta `tests/`. A skill não vira git hook. Segredo continua no pre-commit.

## Acceptance criteria

- [x] CPF no diff falha com arquivo, tipo e valor mascarado — tested by: `tests/agent_policies/test_pii_scan.py::test_cpf_fails_masked`
- [x] E-mail no diff falha do mesmo jeito — tested by: `tests/agent_policies/test_pii_scan.py::test_email_fails_masked`
- [x] Diff vazio e legível passa — tested by: `tests/agent_policies/test_pii_scan.py::test_empty_diff_passes`
- [x] Falha do git sai 1 sem conteúdo — tested by: `tests/agent_policies/test_pii_scan.py::test_git_failure_exits_1_without_content`
- [x] Glob declarado isenta aquele caminho, e lista vazia não isenta `tests/` — tested by: `tests/agent_policies/test_pii_scan.py::test_allowlist_glob_and_empty_default`
- [x] A skill existe nos dois runtimes e não é git hook — tested by: `tests/agent_policies/test_pii_scan.py::test_skill_dual_runtime_not_a_hook`

## Notes

Decisão 9 e a lente 1 do define. Não reabrir. Telefone, nome, endereço, IP e gitleaks ficam fora. O pre-commit de segredo não é alterado. Commit só com acordo humano.
