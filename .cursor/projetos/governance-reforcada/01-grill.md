# Governance Reforçada — Grill

Slug: `governance-reforcada`  
Branch: `feat/governance-reforcada`  
Grill fechado em: 2026-10-12  
SI: **a** · Tipo: **e** (evolução de framework no canônico, sem produto)  
Fontes: `00-ideia.md`, `00b-codebase.md`, sessão `/grill-me` de 2026-10-12, `sketch/harness-evolution/plan.md` (Loop 5), `INVENTARIO-E-EVOLUCAO-HARNESS.md` §6.7

> Decisões 1–12 fechadas no `/grill-me`. ADR 010 não foi criado neste artefato.

## Checklist de completude

| Dimensão | Status |
|---|---|
| Problema real | OK — gates locais contornáveis (§1.3); sem matriz de risco; sem famílias de produção; sem scan de PII; trilhas soltas |
| Usuários / personas | OK — ver seção abaixo |
| Critérios de sucesso mensuráveis | OK — ver seção abaixo |
| Out of scope | OK — ver WON'T |
| Restrições técnicas | OK — um kernel `agent-policies` expandido; playbook fora do código; sem API de portal |
| SLA / performance | OK — best effort; o hook não espera rede; sem alvo de latência |

Pipeline, Medallion e AI-DEV-KIT: N/A — tipo **e**, sem escopo de pipeline.

## Contexto

### Problema

O matcher só devolve `deny`, `ask` ou `allow`. O contrato só aceita `deny` e `ask`. Comando fora do catálogo passa. Não há regra para Airflow de produção, escrita no Unity Catalog nem push direto no tronco. O pre-commit bloqueia segredo no diff e não varre CPF nem e-mail. Evidência, fluxo e entregas não compartilham `run_id`. O bypass `HARNESS_ALLOW_DESTRUCTIVE=1` libera todo `deny`.

### Usuários

| Persona | Necessidade |
|---|---|
| Mantenedor do canônico | Expandir o kernel que já existe, sem fundir evidence, fluxo e entregas num arquivo só |
| Humano no IDE | Ver o comando de produção bloqueado, com mensagem de pull request, e seguir editando a branch |
| Humano no portal | Seguir o playbook para ligar as três policies. O agente não mexe no Azure nem no GitHub |
| Projeto-filho | Declarar outra marca de produção no perfil que o re-install preserva |

### Objetivos (MoSCoW)

**MUST:**

- ADR 010, depois deste grill, com a matriz auto / ask / PR / deny
- Severidade nova `pr` em `agent-policies.yaml`. Precedência: `deny`, depois `pr`, depois `ask`, depois `allow`
- `pr` bloqueia na sessão, não aceita `HARNESS_ALLOW_DESTRUCTIVE` e a mensagem manda abrir pull request
- `deny` existente continua com o bypass auditado no stderr
- Famílias novas `airflow` e `databricks-uc` em `core_families`. O padrão só dispara com a marca de produção
- Família `git`: push cujo texto cita `main` ou `master` é `pr`. `git push --force` continua `ask`. `gh` / `az repos pr create` e o commit na branch continuam livres
- Marca padrão: texto `prod` ou `production` no Airflow; catálogo terminado em `_prod` no Unity Catalog. Sem marca, o comando continua livre
- `DROP` / `TRUNCATE` / overwrite destrutivo com essa marca continua `deny`
- Perfil do filho `.harness/policies/project_profile.yaml` (seed KEEP) ganha `prod_markers`, `catalog_suffix` e `pii_allow`. Chave ausente usa o padrão. Lista de PII vazia por padrão
- O `generate` inclui os `tool_deny` de `pr` junto com os de `deny`. Hoje ele só emite `deny`
- Hook Claude: ação `pr` sai exit 2, como o `deny`. Hook Cursor: `permission` deny. A mensagem é a de pull request
- Playbook Azure DevOps e GitHub, fora do código: push direto em `main` e `master` desligado; tronco só por pull request; no mínimo 1 revisor humano e o autor não conta
- Skill `pii-scan` no diff preparado para commit (`git diff --cached`). CPF ou e-mail: falha, mostra arquivo, tipo e valor mascarado. Diff vazio passa. Sem segundo git hook
- Segredo continua só no `.githooks/pre-commit`
- Evento de fluxo `policy_block` em `pr` e `deny`: família, pattern, ação, `run_id`, `task_id`. Sem texto do comando
- `run_id` opcional no `audit.jsonl` da evidência e na linha de `entregas.jsonl`. O `check` e o `/scorecard` não exigem o campo
- Atualizar `seguranca.md` e `docs/guia/06-seguranca.html` com os três estados: freio local, playbook, remote aplicado
- O estado "remote aplicado" só entra na §1.3 depois de confirmação humana de que as três policies estão ligadas neste repositório

**SHOULD:**

- Nada além do MUST neste loop

**COULD:**

- Nada neste loop

**WON'T:**

- Tag `prod-*`
- O agente ligar Edit policy ou branch protection por API
- Pipeline obrigatório no merge, code owners
- Gitleaks, telefone, nome, endereço, IP na skill de PII
- Isenção silenciosa de `tests/`
- Fundir evidência, fluxo e entregas num único arquivo
- Nova severidade que o hook "devolve PR" sem bloquear o comando
- `HARNESS_ALLOW_DESTRUCTIVE` liberando `pr`

### Out of Scope

Tudo em WON'T. O ADR 010 e o código do kernel não são criados neste artefato.

### Restrições

- O hook lê o texto do comando. `git push origin HEAD`, sem a palavra `main` ou `master`, não casa o padrão. Quem segura esse caso é a policy do portal
- O `generate` de hoje ignora severidade diferente de `deny`. O define precisa incluir `pr` na lista estática e no exit 2
- SI nível **a**. A skill de PII é capacidade do framework. Sem `[AVISO_LGPD]` e sem `rules/pii.md` neste canônico
- Git: branch `feat/governance-reforcada`. Sem commit neste turno
- §1.3: quem remove o hook ou usa `--no-verify` ainda contorna o freio local

## Decisões (1–12) — fechadas

| # | Tema | Escolha |
|---|---|---|
| 1 | Server-side | Playbook fora do código. §1.3 nomeia freio local, playbook e remote aplicado. O agente não altera o portal. Remote aplicado só com confirmação humana |
| 2 | Célula PR | Absorvida pela decisão 5. Não é uma ação solta do matcher |
| 3 | Tabela de risco | Airflow de produção e escrita UC de produção: só por pull request. `DROP` / `TRUNCATE` / overwrite de produção: bloqueia. O que já é bloqueio ou pergunta permanece |
| 4 | Marca de produção | `prod` ou `production` no texto do Airflow. Catálogo terminado em `_prod`. Sem marca, livre. O canônico não guarda hostname nem lista de catálogos |
| 5 | Comando de produção na sessão | Bloqueia, com mensagem de pull request. Editar, commitar e abrir o pull request continuam livres. O merge humano aplica |
| 6 | Push no tronco | `git push` para `main` ou `master` bloqueia com a mesma mensagem. Force continua perguntando. Abrir PR com `gh` / `az` continua livre |
| 7 | Bypass | `HARNESS_ALLOW_DESTRUCTIVE=1` libera os `deny` antigos, com auditoria. Não libera `pr` |
| 8 | Contrato | Severidade `pr`. Precedência `deny` → `pr` → `ask` → `allow` |
| 9 | Skill de PII | Diff preparado para commit. CPF ou e-mail falham, valor mascarado. Telefone, nome, endereço e IP ficam fora. Segredo fica no pre-commit. Sem segundo hook |
| 10 | Correlação | Arquivos separados. Chave `run_id`. Evento `policy_block` sem texto do comando. `run_id` opcional na evidência e nas entregas |
| 11 | Marca do filho | `prod_markers` e `catalog_suffix` em `.harness/policies/project_profile.yaml`. Re-install preserva. Ausente = padrão da decisão 4 |
| 12 | Playbook | Azure DevOps e GitHub: sem push direto em `main`/`master`; tronco só por pull request; no mínimo 1 revisor humano e o autor não conta. Sem pipeline obrigatório, sem code owners, sem tag `prod-*` |

Consequência das decisões 9 e 11, registrada aqui para o define: a exceção de PII é a lista `pii_allow` no mesmo `project_profile.yaml`. Vazia por padrão. Cada item é um glob de caminho. Não há isenção de `tests/`.

## Vault / secrets cloud

- Usa cofre cloud?: **não**
- Provedor: N/A
- O loop não escolhe OCI nem Azure Key Vault. Segredo no diff continua no pre-commit. A skill de PII não lê cofre.

## Especificações implícitas detectadas

O `harness-define` releu `00-ideia.md`, `00b-codebase.md` e as decisões 1–12 em 2026-10-12. Pipeline, Medallion e AI-DEV-KIT continuam N/A (tipo **e**). A lente 1 foi fechada no mesmo dia com a resposta humana sobre a falha do `git diff --cached`.

| Lente | Registro |
|---|---|
| **1** Falha de dependência externa | O hook não chama o portal e não espera rede (decisão 1). Falha ao gravar `policy_block` herda o fail-soft do fluxo-events e não muda a ação do hook. Resposta humana em 2026-10-12: se `git diff --cached` falha, `pii-scan` sai **1**, com mensagem de que o diff não pôde ser lido, sem imprimir conteúdo. Diff vazio e legível continua passando (decisão 9). Falha do git não conta como diff vazio. |
| **2** Concorrência | N/A — cada comando é classificado na própria invocação. O matcher não guarda decisão compartilhada. Dois `policy_block` seguem o append do fluxo, sem mutex novo. |
| **3** Idempotência | Repetir o comando reavalia com o mesmo YAML, perfil e ambiente. O bypass não vira licença permanente. Re-install preserva `project_profile.yaml` (decisão 11). Cada bloqueio `pr` ou `deny` acrescenta um `policy_block` (decisão 10). |
| **4** Autenticação/autorização | O agente não altera o portal. O merge e as três policies ficam com o humano (decisões 1 e 12). `HARNESS_ALLOW_DESTRUCTIVE=1` libera só `deny` (decisão 7). Sem tenant de produto. |
| **5** Dados sensíveis | SI nível **a**. A skill mascara CPF e e-mail e não imprime o valor cru (decisão 9). `policy_block` não leva o texto do comando (decisão 10). Segredo continua no pre-commit. `pii_allow` é glob de caminho, vazio por padrão. |
| **6** Abuso e limites | N/A — hook e skill locais, sem API multi-usuário e sem quota. O grill não fixa latência. Sem teto novo de payload neste loop. |
| **7** Auditoria | Bypass de `deny` continua no stderr, com família e pattern (decisão 7). `policy_block` grava família, pattern, ação, `run_id` e `task_id`, sem o comando (decisão 10). `run_id` é opcional na evidência e nas entregas. |
| **8** Erro visível | `pr` bloqueia com mensagem de pull request: Claude sai 2 e o Cursor devolve `permission` deny (decisões 5 e 8). `pii-scan` com CPF ou e-mail falha e mostra arquivo, tipo e máscara (decisão 9). Motor quebrado permanece o contrato atual do guard: severidade omitida ou `deny` fecha; `ask` abre. A decisão 3 mantém esse par. |
| **9** Ciclo de vida | N/A — este loop não grava PII. `policy_block` não tem texto de comando. A rotação do fluxo continua a do kernel atual. O perfil do filho permanece no re-install. |
| **10** Contrato externo | O casamento é pelo texto do comando. Sem a marca, o comando segue livre (decisão 4). Push cujo texto não cita `main` ou `master` fica com a policy do portal (restrição já no grill). JSON inválido no stdin do hook continua negado, como o adapter já faz. |

## Esboço de contrato

```text
agent-policies.yaml
  severity: deny | ask | pr
  precedência: deny, pr, ask, allow
  core_families: as atuais + airflow + databricks-uc
  git.push-trunk: pr     # texto cita main ou master
  git.push-force: ask    # permanece
  airflow publicar/religar/disparar com marca: pr
  databricks-uc escrita com sufixo de catálogo: pr
  DROP/TRUNCATE/overwrite com marca: deny

.harness/policies/project_profile.yaml    # seed KEEP
  families:            # extras opt-in, como hoje
  prod_markers: [prod, production]
  catalog_suffix: _prod
  pii_allow: []        # globs; vazio = sem exceção

Hooks
  pr → Claude exit 2; Cursor permission deny
  mensagem: a mudança segue por pull request
  deny antigo → bypass com AUDIT no stderr
  pr → bypass ignorado

generate
  tool_deny de deny e de pr entram na lista estática

pii-scan
  entrada: git diff --cached
  CPF ou e-mail → exit 1, arquivo + tipo + máscara
  git diff --cached falha → exit 1, mensagem de diff ilegível, sem conteúdo
  diff vazio e legível → passa
  não imprime o valor cru
  não é git hook

fluxo
  policy_block: family, pattern, action, run_id, task_id
  sem texto do comando

audit.jsonl e entregas.jsonl
  run_id opcional
  evidence-gate check não exige
  /scorecard não exige

playbook (docs, fora do código)
  Azure DevOps e GitHub
  três policies da decisão 12
```

## Critérios de sucesso mensuráveis

- Comando Airflow com `prod` ou `production` é bloqueado e a mensagem cita pull request. O mesmo comando sem a marca passa
- Escrita em catálogo terminado em `_prod` é bloqueada. Catálogo `dev` ou `sandbox` passa
- `DROP` / `TRUNCATE` com a marca continua bloqueado como `deny`
- `git push origin main` e `git push origin master` são bloqueados. `git push --force` pergunta. Abrir pull request não é bloqueado
- `HARNESS_ALLOW_DESTRUCTIVE=1` libera um `deny` antigo e não libera um `pr`
- Perfil do filho com outra marca sobrevive a um re-install
- `pii-scan` falha com CPF ou e-mail no diff preparado, mostra valor mascarado e passa com diff vazio e legível
- `pii-scan` sai 1 quando `git diff --cached` falha, diz que o diff não pôde ser lido e não imprime conteúdo
- `policy_block` sai sem o texto do comando
- Linha nova de entregas pode trazer `run_id`. Linha antiga sem o campo continua válida
- O playbook descreve as três policies nos dois portais. A §1.3 não afirma que este remote está protegido sem confirmação humana

## Invariantes que se mantêm

- Freio local continua contornável por hook ausente e por `--no-verify`
- `deny` antigo conserva o bypass auditado
- Evidence, fluxo e entregas continuam em arquivos separados
- Pre-commit continua dono de segredo
- SI nível a neste canônico
- Tag `prod-*` fora deste loop
- Sem commit neste turno

## Define (2026-10-12)

O `harness-define` fechou as lentes 1–10. A lente 1 recebeu a resposta humana: `git diff --cached` com falha faz `pii-scan` sair 1, sem imprimir conteúdo. As decisões 1–12 permanecem fechadas.

| Gate | Resultado |
|---|---|
| Completude (passo 2) | Seis dimensões OK |
| Pipeline / Medallion / AI-DEV-KIT | N/A — tipo e, sem pipeline |
| Vault | N/A — sem key vault |
| Lentes 1–10 | Fechadas. Nenhuma pergunta de lente em aberto |
| Git | Branch `feat/governance-reforcada`, base `df15730`, igual a `origin/master` |
| ADR 010 | Não criado neste turno. O kernel não foi implementado |

## Judge (adversarial)

- Status: **aguardando o humano**. A pergunta foi devolvida ao agente pai e ainda não teve resposta. Sem `01b-judge.md`.

## Próximo passo

Rode `harness-design` para gerar o PRD e montar o harness, depois da escolha do judge. ADR 010 continua entregável citado da fase 0 e não foi criado neste turno.
