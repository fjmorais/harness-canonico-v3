# Famílias Airflow e Unity Catalog

**Status:** done  
**Blocked by:** tasks/governance-reforcada/133-severidade-pr-push-tronco.md

## What to build

Duas famílias novas entram no núcleo e só disparam quando o comando traz a marca de produção. Publicar, religar ou disparar DAG com `prod` ou `production` bloqueia como `pr`. Escrita em catálogo terminado em `_prod` bloqueia como `pr`. O mesmo comando sem a marca passa. `DROP`, `TRUNCATE` e overwrite destrutivo com a marca continuam `deny`. O perfil do projeto-filho pode trocar a marca. Se a chave falta, valem os padrões. O re-install não é desta fatia.

## Acceptance criteria

- [x] Comando Airflow com `prod` ou `production` é `pr` — tested by: `tests/agent_policies/test_prod_families.py::test_airflow_prod_marker_is_pr`
- [x] O mesmo comando Airflow sem marca passa — tested by: `tests/agent_policies/test_prod_families.py::test_airflow_without_marker_allows`
- [x] Escrita em catálogo terminado em `_prod` é `pr` — tested by: `tests/agent_policies/test_prod_families.py::test_uc_prod_suffix_is_pr`
- [x] Catálogo `dev` ou `sandbox` passa — tested by: `tests/agent_policies/test_prod_families.py::test_uc_non_prod_allows`
- [x] `DROP`, `TRUNCATE` ou overwrite com a marca é `deny` — tested by: `tests/agent_policies/test_prod_families.py::test_destructive_prod_stays_deny`
- [x] Marca declarada no perfil substitui o padrão, e chave ausente usa o padrão — tested by: `tests/agent_policies/test_prod_families.py::test_profile_markers_override_defaults`

## Notes

Decisões 3, 4 e 11 do grill. Não reabrir. `pii_allow` é consumida na 136. O template de install e o KEEP ficam na 138. `git push origin HEAD`, sem a palavra `main` ou `master`, não casa o padrão. Commit só com acordo humano.

Gate: ruff + mypy + pytest `tests/agent_policies/test_prod_families.py` verdes na 1ª tentativa após remover import morto em `generate.py`. Evidence check verde (6 critérios), sem `--entregas`. Revisor: aprovado. Ressalva: a marca de Airflow é substring, como a decisão 4 fechou. Commit pendente de acordo humano; `metrics/entregas.jsonl` não appendado (sem SHA).
