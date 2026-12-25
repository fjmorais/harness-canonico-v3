# KB OCI — rotação de API key com múltiplos usuários de SO

## Ideia

Ingerir no canônico o conhecimento **operacional e genérico** sobre autenticação por API key
OCI (SDK Python: `oci.config.from_file` → `SecretsClient.get_secret_bundle`) quando jobs rodam
sob **mais de um usuário de SO no mesmo host** (ex.: usuário de dev/execução manual + usuário
do orquestrador Airflow com LocalExecutor). Origem: incidente de produção (2026-11-03) com
`401 NotAuthenticated` em `get_secret_bundle` após rotação de API key.

> O prompt original do usuário **não** é transcrito aqui: contém nomes de contas de pessoas,
> hostnames e identificadores do produto (SI). Abaixo, só a versão generalizada.

### Conteúdo genérico a modelar (extensão do KB `oci-vault`)

- **Concept — autenticação vs. conteúdo do vault:** `~/.oci/config` + PEM = API signing;
  OCIDs dos secrets ficam no config do projeto. Rotação de API key normalmente **não** muda o
  config do projeto.
- **Concept — identidade dupla/múltipla:** cada usuário de SO que executa jobs tem seu
  `$HOME/.oci/`; **todos** precisam ser atualizados na rotação.
- **Pattern — checklist de rotação:** gerar par (openssl) → cadastrar public key no console →
  atualizar config + PEM em cada usuário de SO (`key_file` absoluto, `chmod 600`, `chown`) →
  smoke test por usuário → só então revogar key antiga → re-trigger das tasks falhas.
- **Pattern — smoke test por usuário de SO:**
  `sudo -u <os_user> env -i HOME=/home/<os_user> PATH=<projeto>/.venv/bin:/usr/bin:/bin bash --noprofile --norc -c '<projeto>/.venv/bin/python -c "..."'`
  (python absoluto da venv; não confiar em profile/pyenv).
- **Anti-pattern:** copiar PEM novo sem atualizar user OCID/fingerprint → trio incoerente → 401.
- **Anti-pattern:** comentário inline na linha `key_file=` → path inválido no SDK.
- **Troubleshooting matrix:** 401 → trio incoerente / key revogada (diagnosticar auth antes de
  suspeitar do OCID do secret); `InvalidKeyFilePath` → `key_file` malformado; DAG falha +
  manual OK → `~/.oci` do usuário do orquestrador desatualizado; avisos pyenv/profile → ruído,
  usar `--noprofile --norc`.
- **Sem restart default:** Airflow/YARN/Spark relêem `~/.oci` por task; restart só se mudar
  `Environment`/`OCI_CONFIG_FILE` no systemd.
- **Regras:** trio coerente (user OCID + fingerprint + PEM da mesma key); nunca commitar
  PEM/config com segredo; private keys no cofre corporativo.

### Critérios de aceite desejados (do prompt, generalizados)

- [ ] Agente responde que **todos** os usuários de SO que executam jobs precisam do mesmo trio
- [ ] Agente **não** recomenda restart do orquestrador como passo default pós-rotação `~/.oci`
- [ ] Agente identifica PEM novo + fingerprint antigo como causa de 401
- [ ] Agente fornece smoke test com `--noprofile --norc` e venv absoluta
- [ ] Agente distingue config do projeto (OCIDs) de `~/.oci/config` (API signing)
- [ ] Conteúdo linkável a wiki (markdown autocontido)

### Fora de escopo (follow-up no repo do produto)

Escopo **híbrido** decidido pelo usuário em 2026-11-04:

- Detalhes específicos (repo do produto, host/nó, DAG, paths do cluster, nomes de contas,
  `intake_hints`/`signals_pt` do router do produto, cross-link para agents do produto) vão
  para o **repo do produto**, em sessão própria com acesso àquele diretório.
- O canônico não lê arquivos fora deste repo (diretriz corporativa) — o KB `key-oci` do
  produto não foi consultado.

## SI Assessment

Nível: **b** — domínio de credenciais (API keys, PEM, OCIDs), sem dataset nem PII.
Implicações:
- Artefatos versionados **só com placeholders** (`ocid1.user.oc1..<PLACEHOLDER>`,
  `fingerprint=xx:xx:...`, `/home/<os_user>/.oci/<key>.pem`)
- Nenhum nome de pessoa/conta, hostname, nome de DAG ou repo do produto
- Segue `rules/seguranca.md` § Cloud secrets / Key Vault

## Tipo de Projeto

e — Outro: **evolução do canônico (KB)**. Não é pipeline (gates 4a/4a-bis/Medallion N/A).
Stack prevista: markdown em `.claude/kb/oci-vault/` (+ espelho `.cursor/kb/oci-vault/`),
possivelmente `kb/_index.yaml` e cross-link mínimo com `kb/airflow`.

## Git

- Branch `feat/kb-oci-rotacao-api-key` criada a partir de `master` local @ `9999034`.
- `git fetch` falhou (credencial Azure DevOps não interativa) — **sync não verificado**;
  última ref conhecida `origin/master` = `9999034` (0/0).
- Working tree carregado do master com 25 mudanças **não relacionadas** (opção a, acordo do
  usuário) — **não** incluí-las nos commits deste slug.

## Próximos passos

1. Rode `/grill-me` para aprofundar a ideia
2. Ao terminar, use `harness-define` para estruturar os requisitos
3. Depois: `harness-design` → PRD + harness-architect
