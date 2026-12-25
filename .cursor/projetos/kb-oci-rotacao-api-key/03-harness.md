# KB OCI — rotação de API key multiusuário de SO — Decisões de Harness

Slug: `kb-oci-rotacao-api-key`
Branch: `feat/kb-oci-rotacao-api-key`
Data: 2026-11-04
PRD: `02-prd.md`
Judge: grill e PRD pulados por escolha do usuário (tema de credenciais) — sem `01b-judge.md` / `02b-judge.md`
Plano confirmado pelo humano em 2026-11-04.

> Este ship evolui o canônico (framework). Não cria `.claude/` de produto-filho.
> Implementação fica para `/to-tasks` → `harness-build`.

## Invariantes (sempre valem)

- SI **b**: só placeholders (`ocid1.<tipo>.oc1..<PLACEHOLDER>`, `xx:xx:...`,
  `/home/<os_user>/.oci/<key>.pem`); nenhum bloco PEM; nenhum valor ou trecho de secret
- `airflow` e `hadoop` só como exemplos de usuários de SO; nenhum username OCI de pessoa,
  hostname, DAG, repo ou path do produto
- Lição central no topo do pattern de rotação: editar o `config` em **cada** usuário de SO
- Cada afirmação técnica com marcador de fonte (documentação OCI / observado em produção 2026-11-03)
- `mcp_validated` / `confidence` do `oci-vault` permanecem `null`
- Espelho `.claude/` ↔ `.cursor/` idêntico, na mesma sessão de cada edição
- `auth-dual.md` só ganha ponteiro — sem reescrita
- Commit e push só com acordo explícito; 25 mudanças não relacionadas fora dos commits do slug

## O que foi gerado pelo /harness-architect

### Agentes criados
- Nenhum (o conteúdo é JIT via skill `cloud-secrets` + KB; sem agent "vault officer")

### Rules criadas/adaptadas
- Nenhuma (`rules/seguranca.md` § Cloud secrets já cobre "nunca logar secret" e placeholders)

### KBs criados / editados

| Arquivo | Ação |
|---|---|
| `kb/oci-vault/concepts/api-key-signing.md` | novo — auth vs conteúdo do vault; trio; `$HOME/.oci` por usuário de SO |
| `kb/oci-vault/patterns/api-key-rotation-multi-os-user.md` | novo — lição central; papéis; checklist sem downtime; smoke; sem restart; revogação; limpeza; `spark-submit` opcional |
| `kb/oci-vault/patterns/auth-troubleshooting.md` | novo — matriz 401 / 403 / `InvalidKeyFilePath` / manual OK-DAG falha / pyenv; dois anti-patterns |
| `kb/oci-vault/concepts/auth-dual.md` | ponteiro para os novos |
| `kb/oci-vault/index.md` | capability map + learning path |
| `kb/oci-vault/quick-reference.md` | linhas de rotação e troubleshooting |
| `kb/_index.yaml` | description do `oci-vault` + entradas de concept/patterns |
| `kb/airflow/quick-reference.md` | 1 linha após AF-07 → troubleshooting do `oci-vault` |

Tudo acima também em `.cursor/kb/`.

### Skills editadas
- `skills/cloud-secrets/SKILL.md` (+ `.cursor/`): gatilhos "401 NotAuthenticated",
  "rotação de API key OCI", "InvalidKeyFilePath", "~/.oci/config", "get_secret_bundle" na
  description; ponte JIT do `oci-vault` ganha "rotação de API key multiusuário de SO,
  troubleshooting 401/403"

### Testes

| Item | Escolha |
|---|---|
| Arquivo | `tests/data_engineering/test_kb_oci_api_key_rotation.py` |
| Precedente | `tests/data_engineering/test_cloud_secrets_catalog.py` |
| Cobertura | espelho idêntico; referências no índice; guardrail SI; âncoras de conteúdo; description da skill; cross-link airflow |

### Settings.json — ajustes específicos do projeto
- Nenhum

### Install
- Sem mudança: `oci-vault` já é propagado por diretório inteiro na categoria `cloud_secrets`

## Decisões contestáveis

- Sem ADR: conteúdo de KB dentro de domínio existente, sem decisão arquitetural.
- Observações de produção (ex.: comentário inline em `key_file`, sem restart) entram marcadas
  como observadas, não como regra do SDK.

## Próximo passo
Rode `/to-tasks` para fatiar o PRD em tasks implementáveis em `tasks/kb-oci-rotacao-api-key/`.
