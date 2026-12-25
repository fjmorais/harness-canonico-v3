# PRD — Rotação de API key OCI com múltiplos usuários de SO (KB `oci-vault`)

Slug: `kb-oci-rotacao-api-key`
Branch: `feat/kb-oci-rotacao-api-key`
Data: 2026-11-04
Fontes: `00-ideia.md`, `01-grill.md`
SI: nível **b** — só placeholders. `airflow` e `hadoop` permitidos como exemplos (nomes padrão
de contas de serviço de SO). Nenhum username OCI de pessoa, hostname, DAG, repo ou path do produto.

> Este ship evolui o canônico (framework). Não cria `.claude/` de produto-filho nem código de produto.

## Problem Statement

Quem opera jobs PySpark e DAGs Airflow que leem secrets do OCI Vault com API key (SDK Python,
`~/.oci/config` + PEM) não tem, no canônico, orientação sobre **rotação de API key quando mais
de um usuário de SO executa jobs no mesmo host**.

No incidente de referência (produção, 2026-11-03), depois da troca de API key, as tasks
falharam com `401 NotAuthenticated` em `get_secret_bundle`. Gerar o par novo, salvar o PEM no
`.oci/` e editar o `config` de um usuário de SO não resolveu: foi preciso editar o `config`
(user OCID + fingerprint + `key_file`) no `.oci` de **cada** usuário de SO que executa jobs —
no nó de borda do cluster, `hadoop` (execução manual/scripts) **e** `airflow` (tasks da DAG).

Hoje o KB `oci-vault` tem só uma nota genérica de auth (`auth-dual`), sem rotação,
multiusuário de SO nem troubleshooting. A skill `cloud-secrets` não dispara para sintomas como
"401 NotAuthenticated". Um agente perguntado "rotacionei a key, o que mais?" não tem onde
buscar a resposta certa e tende a sugerir só a troca do PEM ou restart do orquestrador.

## Solution

Estender o KB `oci-vault` com um concept e dois patterns, e ligar o conteúdo aos pontos de
entrada que o agente já usa:

- **Concept "API key signing"** — separa autenticação (`~/.oci/config` + PEM) do conteúdo do
  vault (OCIDs no config do projeto), explica o trio user OCID + fingerprint + PEM da mesma
  key e o fato de cada usuário de SO ter o próprio `$HOME/.oci/`.
- **Pattern "rotação multiusuário de SO"** — lição central no topo; tabela de papéis com
  exemplos `airflow` / `hadoop`; checklist com sobreposição de keys (sem downtime), passo por
  usuário de SO (editar `config`, permissões 700/600, `chown`), smoke por usuário,
  sem restart default, revogação por último e limpeza do PEM antigo.
- **Pattern "troubleshooting de auth"** — matriz sintoma → causa → ação (401, 403,
  `InvalidKeyFilePath`, manual OK / DAG falha, ruído de pyenv).
- **Descoberta** — gatilhos novos na description da skill `cloud-secrets`, ponte JIT, índice do
  KB e um cross-link de uma linha no quick-reference do KB `airflow`.
- **Prova** — pytest hard com guardrail de SI e âncoras de conteúdo; checklist soft no revisor.

Cada afirmação técnica leva marcador de fonte (documentação OCI vs observado em produção).

## Goals (MoSCoW)

### MUST
1. Três arquivos novos no KB `oci-vault` (concept + 2 patterns), espelhados em `.cursor/`.
2. Lição central em destaque no topo do pattern de rotação.
3. Rotação sem downtime (key antiga ativa até o smoke passar em todos os usuários de SO).
4. Smoke por usuário de SO com `--noprofile --norc` e Python absoluto da venv; saída só `OK`
   + indicação de valor não vazio — nunca trecho do secret.
5. Troubleshooting com 401, 403/IAM, `InvalidKeyFilePath`, manual OK / DAG falha e os dois
   anti-patterns (só um usuário atualizado; PEM sem editar user/fingerprint).
6. Regra "não reiniciar por padrão" com a exceção do systemd (`Environment=` / `OCI_CONFIG_FILE`).
7. Limpeza pós-revogação (remover PEM antigo com confirmação; registrar data e usuários de SO,
   sem valores).
8. Marcador de fonte em cada afirmação técnica.
9. Descoberta: skill `cloud-secrets` (description + ponte JIT), `index.md`, `quick-reference.md`,
   `_index.yaml`, cross-link no `airflow/quick-reference.md` — tudo espelhado em `.cursor/`.
10. Pytest hard verde dentro do `/validar`.

### SHOULD
- Ruído de pyenv/profile no troubleshooting.
- Checklist final linkável a wiki.

### COULD
- Smoke opcional ponta a ponta via `spark-submit` com o script de smoke do projeto.

### WON'T (neste ship)
- Azure Key Vault / paridade no `azure-keyvault`.
- Detalhes do produto (vão para o repo do produto).
- Caso golden no eval-gate.
- Validação Context-7 / `mcp_validated`.
- Mudança no `stack_map` do install.
- Resource Principal / Instance Principal (já em `auth-dual`).
- ADR — nenhuma decisão arquitetural contestável; é conteúdo de KB dentro de um domínio existente.

## User Stories

### Engenheiro de dados / plataforma (projeto-filho)
1. Como engenheiro que vai rotacionar a API key, quero ver no topo do pattern que **todos** os
   usuários de SO precisam do `config` editado, para não repetir o incidente de atualizar só um.
2. Como engenheiro, quero uma tabela de papéis com `airflow` e `hadoop` como exemplos, para
   mapear rapidamente quais usuários de SO do meu nó de borda são afetados.
3. Como engenheiro, quero rotacionar sem downtime (key nova ativa junto com a antiga), para
   não derrubar tasks em execução durante a troca.
4. Como engenheiro, quero comandos com placeholders (`<os_user>`, `<projeto>`) e permissões
   explícitas (700/600/`chown`), para executar sem adivinhar.
5. Como engenheiro, quero um smoke por usuário de SO que reproduza o contexto real da task
   (sem profile, venv absoluta), para validar antes de re-disparar a DAG.
6. Como engenheiro, quero que o smoke não imprima nenhum trecho do secret, para não vazar valor
   no terminal ou no histórico.
7. Como engenheiro, quero saber que não preciso reiniciar Airflow/YARN/Spark ao trocar `~/.oci`,
   e quando preciso (systemd), para evitar indisponibilidade desnecessária.
8. Como engenheiro, quero um passo de limpeza do PEM antigo e de registro da rotação, para
   fechar o ciclo de vida da key.
9. Como engenheiro, quero, opcionalmente, um smoke `spark-submit` genérico, para provar o
   caminho real via YARN.

### Troubleshooting (on-call)
10. Como on-call vendo `401 NotAuthenticated`, quero a causa provável (trio incoerente, key
    inativa) e a ação, para não suspeitar primeiro do OCID do secret.
11. Como on-call vendo "manual OK, DAG falha", quero saber que o `~/.oci` do usuário do
    orquestrador está desatualizado.
12. Como on-call vendo `403`, quero saber que a autenticação passou e falta policy IAM
    (`read secret-bundles`), com exemplo em placeholders.
13. Como on-call vendo `InvalidKeyFilePath`, quero saber que `key_file` precisa ser path
    absoluto sem comentário inline.
14. Como on-call vendo avisos de pyenv, quero saber que é ruído de profile e como contorná-lo.

### Agente (Claude/Cursor) em projeto-filho
15. Como agente, quero que a skill `cloud-secrets` dispare para "401 NotAuthenticated",
    "rotação de API key OCI", "InvalidKeyFilePath", "~/.oci/config" e "get_secret_bundle".
16. Como agente que chega pelo KB `airflow`, quero um cross-link para o troubleshooting do
    `oci-vault`.
17. Como agente, quero distinguir o que é documentação OCI do que foi observado em produção,
    para calibrar a confiança da resposta.

### Mantenedor do canônico / SI
18. Como mantenedor, quero um pytest que falhe se aparecer OCID, fingerprint ou bloco PEM real
    nos arquivos do slug, para que o KB de credenciais não vire vazamento.
19. Como mantenedor, quero que o teste garanta espelho idêntico `.claude/` ↔ `.cursor/`.
20. Como mantenedor, quero âncoras de conteúdo testadas, para que a lição central não seja
    removida numa edição futura sem o teste acusar.

## Implementation Decisions

- **Domínio existente:** o conteúdo entra no KB `oci-vault`; nenhum domínio novo. O install já
  propaga o diretório inteiro na categoria `cloud_secrets`.
- **Granularidade:** concept separado de patterns (padrão atual do KB), para o agente carregar
  só o troubleshooting quando a pergunta for sobre um erro.
- **Nomes de usuários de SO:** placeholders por papel nos comandos; `airflow` / `hadoop` só como
  exemplos na tabela de papéis e no relato do incidente.
- **Proveniência:** marcador `> Fonte: documentação OCI` ou
  `> Fonte: observado em produção (2026-11-03)` por afirmação; `mcp_validated` e `confidence`
  seguem `null`.
- **Smoke:** saída sem fatiamento do valor (`OK` + valor não vazio).
- **Sobreposição de keys:** OCI aceita mais de uma API key ativa por usuário (limite documentado
  de 3) — base do passo sem downtime.
- **Descoberta:** gatilhos na description da skill `cloud-secrets` (único texto que o agente vê);
  `auth-dual` ganha só um ponteiro, sem reescrita.
- **Espelho:** toda edição em KB e skill replicada em `.cursor/` com conteúdo idêntico.
- **Sem ADR:** não há decisão arquitetural contestável.

## Testing Decisions

- **Seam:** os arquivos markdown do KB e da skill (comportamento externo = o que o agente lê).
  Sem teste de implementação, porque não há código.
- **Teste hard novo** em `tests/data_engineering/`, no estilo do teste de catálogo de
  `cloud-secrets` já existente:
  1. os 3 arquivos novos existem em `.claude/` e `.cursor/` com conteúdo idêntico;
  2. `index.md`, `quick-reference.md` e `_index.yaml` referenciam os 3;
  3. guardrail de SI nos arquivos do slug: nenhum OCID não-placeholder, nenhum bloco
     `BEGIN ... PRIVATE KEY`, nenhum fingerprint não-placeholder;
  4. âncoras do pattern de rotação: `airflow` e `hadoop`, edição do `config` por usuário de SO,
     "não reiniciar", `--noprofile --norc`, smoke sem fatiamento do valor;
  5. âncoras do troubleshooting: `401`, `403`, `InvalidKeyFilePath`, "manual OK, DAG falha";
  6. description da skill `cloud-secrets` contém `401` e `rotação` nos dois runtimes;
  7. `airflow/quick-reference.md` aponta para o troubleshooting do `oci-vault` nos dois runtimes.
- **Regressão:** testes existentes de `cloud-secrets` e de install continuam verdes.
- **Soft (revisor-codigo):** checklist de comportamento do `01-grill.md` (camada soft).
- **Gate:** `/validar` (ruff + mypy + pytest) + evidence-gate `collect|check` por task.

## SI Considerations

- Nível **b**: o domínio é credencial, sem dataset nem PII.
- Artefatos só com placeholders (`ocid1.<tipo>.oc1..<PLACEHOLDER>`, `xx:xx:...`,
  `/home/<os_user>/.oci/<key>.pem`); nenhum bloco PEM, nenhum valor de secret.
- O smoke não imprime trecho do secret (regra "nunca logar secret" de `rules/seguranca.md`).
- Passo de limpeza é destrutivo → o KB manda confirmar antes.
- Usernames OCI de pessoas, hostname, DAG e paths do produto ficam fora — guardrail no pytest
  para OCID/PEM/fingerprint; revisão soft para o resto.

## Out of Scope

Ver **WON'T** acima. Follow-up específico do produto em sessão própria, no repo do produto.

## Further Notes

- `git fetch` não verificado na sessão; 25 mudanças não relacionadas na working tree ficam fora
  dos commits deste slug.
- Título de PR sugerido:
  `feat(kb-oci-rotacao-api-key): rotação de API key OCI multiusuário no oci-vault`.
