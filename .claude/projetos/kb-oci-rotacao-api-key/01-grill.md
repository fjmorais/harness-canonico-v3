# KB OCI — rotação de API key com múltiplos usuários de SO — Grill & Requisitos

> Sessão `/grill-me` + `harness-define` em 2026-11-04. SI nível **b**: só placeholders.
> `airflow` e `hadoop` aparecem por decisão do usuário (nomes padrão de contas de serviço de
> SO, não de pessoas). Nenhum username OCI de pessoa, hostname, DAG, repo ou path do produto.

## Contexto (da sessão /grill-me)

### Problema

Após rotação de API key OCI (incidente de produção 2026-11-03), jobs e tasks de DAG que leem
secrets via `SecretsClient.get_secret_bundle` passaram a falhar com `401 NotAuthenticated`.
**Gerar o par de chaves novo, salvar o PEM no `.oci/` e editar o `config` de um usuário de SO
não resolveu.** Foi preciso editar o `config` (user OCID + fingerprint + `key_file`) no `.oci`
de **cada** usuário de SO que executa jobs. No incidente de referência, no **nó de borda
(edge node) do cluster**, os usuários alterados foram **`hadoop`** (execução manual/scripts)
e **`airflow`** (tasks da DAG).

O KB `oci-vault` do canônico hoje não cobre rotação, multiusuário de SO nem troubleshooting
de auth (`concepts/auth-dual.md` tem 21 linhas genéricas).

### Usuários

- **Agente** (Claude/Cursor) em projeto-filho com `cloud_secrets` instalado, respondendo a
  "rotacionei a key, o que mais?" ou "DAG dando 401 no get_secret_bundle".
- **Engenheiro de dados / plataforma** que executa a rotação no nó de borda e precisa de
  checklist e troubleshooting linkáveis (wiki).

### Objetivos (MoSCoW)

**MUST:**
1. Três arquivos novos no KB `oci-vault` (separados — alternativa de arquivo único rejeitada):
   - `concepts/api-key-signing.md` — autenticação (`~/.oci/config` + PEM = API signing) vs
     conteúdo do vault (OCIDs no config do projeto, que em regra **não** muda na rotação);
     trio coerente user OCID + fingerprint + PEM da **mesma** key; cada usuário de SO tem o
     próprio `$HOME/.oci/`.
   - `patterns/api-key-rotation-multi-os-user.md` — **lição central no topo** (acima);
     tabela de papéis com placeholders `<os_user_orquestrador>` / `<os_user_manual>` e
     exemplos `airflow` / `hadoop`; checklist com passo explícito por usuário de SO
     ("editar `config`", não só "copiar PEM"); smoke por usuário; sem restart default;
     revogar a key antiga por último.
   - `patterns/auth-troubleshooting.md` — matriz sintoma → causa → ação.
2. Ajustes: cross-link em `concepts/auth-dual.md`; capability map em `index.md`;
   `quick-reference.md`; registro em `.claude/kb/_index.yaml` (description do `oci-vault`
   ganha "rotação de API key e troubleshooting de auth").
3. **Rotação sem downtime:** adicionar a key nova sem remover a antiga (OCI aceita mais de
   uma API key ativa por usuário — limite documentado de 3), atualizar **todos** os usuários
   de SO, testar e só então revogar. `> Fonte: documentação OCI`.
4. **Permissões:** `~/.oci/` em 700; `config` e PEM em 600; `chown -R <os_user>:<os_user>`.
5. **`key_file`** só com path absoluto e **sem comentário inline** (`# ...` na linha →
   `InvalidKeyFilePath`). `> Fonte: observado em produção (2026-11-03)`.
6. **Smoke Python por usuário de SO**, sem profile e com venv absoluta:
   `sudo -u <os_user> env -i HOME=/home/<os_user> PATH=<projeto>/.venv/bin:/usr/bin:/bin bash --noprofile --norc -c '<projeto>/.venv/bin/python -c "..."'`.
   A saída imprime **só `OK` + `len(v) > 0`** — nunca prefixo ou trecho do secret.
7. **403 / IAM:** 401 = assinatura (trio incoerente, key inativa); 403 = autenticado sem
   permissão. Exemplo de policy só com placeholders:
   `allow group <grupo> to read secret-bundles in compartment <compartimento>`.
   Diagnosticar 401 antes de 403. Também listado como pré-requisito no pattern de rotação.
8. **Sem restart default:** não reiniciar Airflow/YARN/Spark ao trocar `~/.oci` (cada
   task/job é processo novo); reiniciar só se mudar `Environment=` / `OCI_CONFIG_FILE` no
   systemd. `> Fonte: observado em produção (2026-11-03)`.
9. **Limpeza pós-revogação:** remover o PEM antigo do `~/.oci` de cada usuário de SO (passo
   destrutivo → confirmar antes) e registrar data da rotação + usuários de SO afetados, sem
   valores de key/fingerprint.
10. **Dois anti-patterns separados** no troubleshooting:
    - só um usuário de SO atualizado → execução manual OK, DAG com 401;
    - PEM copiado sem editar user/fingerprint no `config` → 401 mesmo no usuário "atualizado".
11. **Proveniência:** cada afirmação técnica marcada `> Fonte: documentação OCI` ou
    `> Fonte: observado em produção (2026-11-03)`. `mcp_validated` / `confidence` = `null`.
12. **Descoberta pelo agente:**
    - description da skill `cloud-secrets` ganha os gatilhos "401 NotAuthenticated",
      "rotação de API key OCI", "InvalidKeyFilePath", "~/.oci/config", "get_secret_bundle";
    - ponte JIT da skill (linha do `oci-vault`) ganha "rotação de API key multiusuário de SO,
      troubleshooting 401/403";
    - cross-link de 1 linha em `.claude/kb/airflow/quick-reference.md`, após AF-07: task Bash
      com 401/403 ao ler secret OCI → `~/.oci/config` do usuário de SO do Airflow
      desatualizado → ver `oci-vault/patterns/auth-troubleshooting.md`.
13. **Espelho `.cursor/`** de tudo acima (KB, skill, airflow quick-reference), conteúdo idêntico.
14. **Pytest hard** `tests/data_engineering/test_kb_oci_api_key_rotation.py` (precedente:
    `tests/data_engineering/test_cloud_secrets_catalog.py`) — ver critérios abaixo.

**SHOULD:**
- Troubleshooting inclui avisos de pyenv/profile (`pyenv: cannot rehash`) como ruído →
  usar `--noprofile --norc` + python absoluto da venv.
- Checklist rápido final em formato de lista de verificação, linkável a wiki.

**COULD:**
- Smoke opcional ponta a ponta:
  `spark-submit --properties-file <conf> --py-files <deps.zip> <script_smoke>` após o smoke
  Python — prova o caminho real via YARN; o KB indica "use o script de smoke do seu projeto".

### Out of Scope

- Azure Key Vault / paridade no `azure-keyvault` (slug futuro só se houver caso real).
- Detalhes do produto (repo, nó/hostname, DAG, paths do cluster, nomes de contas OCI de
  pessoas, router do produto) → repo do produto, em sessão própria.
- Caso golden no eval-gate (rubricas DE/infra/refactor não se aplicam bem a KB).
- Validação Context-7 / preenchimento de `mcp_validated` (slug futuro).
- Restart de serviços como passo default.
- Mudança no `stack_map` do install: o `oci-vault` já é propagado por diretório inteiro na
  categoria `cloud_secrets` (`install-harness/SKILL.md:138`).
- Resource Principal / Instance Principal (já em `auth-dual.md`; não é API key).

### Restrições

- Canônico = só artefatos de framework; KB genérico, sem acoplamento ao produto.
- Toda edição em `.claude/{kb,skills}` espelhada em `.cursor/` na mesma sessão.
- SI nível b: OCIDs `ocid1.<tipo>.oc1..<PLACEHOLDER>`, fingerprint `xx:xx:...`,
  paths `/home/<os_user>/.oci/<key>.pem`; nenhum bloco PEM.
- O canônico não lê arquivos fora deste repo (KB `key-oci` do produto não consultado).

## Pipeline — 10 perguntas

N/A — tipo **e** (evolução de KB do canônico), sem dataset. Gates 4a/4a-bis/Medallion N/A.

## Vault / secrets cloud

- Usa cofre cloud?: sim (o tema do KB)
- Provedor: **oci** (default sugerido: OCI por sinal `~/.oci/config` / OCIDs;
  confirmação humana: **sim**, 2026-11-04)

## Especificações implícitas detectadas

- **1 — Falha de dependência externa:** N/A — KB estático; o comportamento do SDK em
  falha de rede não é escopo.
- **2 — Concorrência:** jobs em execução durante a rotação → resolvido com rotação sem
  downtime (key antiga ativa até smoke OK em todos os usuários de SO). MUST 3.
- **3 — Idempotência:** checklist reexecutável por usuário de SO; smoke é só leitura.
- **4 — Autenticação/Autorização:** quem rotaciona precisa de acesso ao console OCI (API
  Keys do usuário) e sudo no nó de borda; 403 → policy IAM. MUST 7.
- **5 — Dados sensíveis:** smoke do runbook original imprimia prefixo do secret → trocado
  por `OK` + tamanho (MUST 6); guardrail pytest contra OCID/PEM/fingerprint reais.
- **6 — Abuso e limites:** limite de API keys por usuário (3) citado no passo de sobreposição.
- **7 — Auditoria:** registrar data da rotação e usuários de SO afetados, sem valores. MUST 9.
- **8 — Estados de erro visíveis:** coberto pela matriz de troubleshooting.
- **9 — Ciclo de vida:** revogar key antiga + remover PEM antigo de cada `~/.oci`. MUST 9.
- **10 — Terceiros mudando:** comportamento observado marcado com fonte e data, para
  reavaliação futura. MUST 11.

## Critérios de sucesso mensuráveis

**Camada hard (pytest — entra no `/validar`):**
- [ ] Os 3 arquivos novos existem em `.claude/kb/oci-vault/` e `.cursor/kb/oci-vault/` com
      conteúdo idêntico.
- [ ] `index.md`, `quick-reference.md` e `_index.yaml` referenciam os 3 arquivos.
- [ ] Guardrail SI nos arquivos novos/alterados: nenhum OCID não-placeholder, nenhum bloco
      `BEGIN ... PRIVATE KEY`, nenhum fingerprint não-placeholder.
- [ ] Âncoras: pattern de rotação cita `airflow` **e** `hadoop` e a edição do `config` em
      cada usuário de SO; contém "não reiniciar" por padrão; smoke com `--noprofile --norc`;
      smoke não usa fatiamento do secret (`[:`).
- [ ] Troubleshooting contém `401`, `403`, `InvalidKeyFilePath` e o caso "manual OK, DAG falha".
- [ ] Description da skill `cloud-secrets` contém `401` e `rotação` (`.claude` e `.cursor`).
- [ ] `airflow/quick-reference.md` aponta para `oci-vault/patterns/auth-troubleshooting.md`
      (`.claude` e `.cursor`).
- [ ] Testes existentes de `cloud-secrets` / install continuam verdes.

**Camada soft (checklist do `revisor-codigo`):**
- [ ] Perguntado "rotacionei a key, o que mais?", o KB leva a editar o `config` em **cada**
      usuário de SO, não só trocar o PEM.
- [ ] O KB não recomenda restart do orquestrador como passo default.
- [ ] O KB identifica PEM novo + fingerprint antigo como causa de 401.
- [ ] O KB distingue config do projeto (OCIDs) de `~/.oci/config` (API signing).
- [ ] Cada afirmação técnica tem marcador de fonte.
- [ ] Markdown autocontido, linkável a wiki.

## Adversarial judge

Não executado — tema de credenciais; usuário escolheu não enviar conteúdo a serviço externo
(2026-11-04).

## Próximo passo

Rode `harness-design` para gerar o PRD e montar o harness.
