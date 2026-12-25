# PRD — Governance Reforçada

Slug: `governance-reforcada`  
Repo: Agent Harness Canônico (framework — não produto)  
Branch: `feat/governance-reforcada`  
Data: 2026-10-12  
Tipo: **e** — evolução do harness canônico  
SI: **a** (dados abertos, sintéticos ou públicos)  
Fontes: `00-ideia.md`, `00b-codebase.md`, `01-grill.md` (decisões 1–12 e lentes 1–10 fechadas; adversarial-judge do grill e deste PRD pulados)

> Decisões do grill/define estão fechadas. Este PRD as materializa. Não reabre severidade, bypass, marcas, skill de PII, correlação nem as três policies do playbook.

---

## Problem Statement

O freio de governança do canônico é local e incompleto. O matcher devolve `deny`, `ask` ou `allow`. O contrato só aceita `deny` e `ask`. Comando fora do catálogo passa. Não há família para Airflow de produção nem para escrita no Unity Catalog. Push cujo texto cita `main` ou `master` não é bloqueado pelo kernel. O pre-commit barra segredo no diff e não varre CPF nem e-mail. Evidência, fluxo e entregas não compartilham `run_id`. O bypass `HARNESS_ALLOW_DESTRUCTIVE=1` libera todo `deny`.

O sintoma é a §1.3: sem Edit policies e sem branch protection, `--no-verify` e um clone sem hooks contornam o gate. O problema real deste loop é a ausência da matriz de risco no kernel que já existe, e de um playbook que o humano aplica no portal. O agente não liga esse remote.

O sketch ainda fala em propose/apply. O grill fechou essa célula: `pr` é severidade que bloqueia o comando na sessão, com mensagem de pull request. `allow` é o que passa.

---

## Solution

Expandir o kernel `agent-policies`, no mesmo formato dos kernels já shipados, sem fundir evidence, fluxo e entregas:

1. Severidade nova `pr` no contrato. Precedência: `deny`, depois `pr`, depois `ask`, depois `allow`.
2. `pr` bloqueia na sessão. A mensagem manda abrir pull request. `HARNESS_ALLOW_DESTRUCTIVE` não libera `pr`.
3. `deny` existente continua com o bypass auditado no stderr.
4. Famílias core novas `airflow` e `databricks-uc`. O padrão só dispara com a marca de produção do perfil.
5. Na família `git`, push cujo texto cita `main` ou `master` é `pr`. `git push --force` sem essas palavras continua `ask`. Abrir pull request e o commit na branch continuam livres.
6. `DROP` / `TRUNCATE` que já são `deny` permanecem `deny`. Overwrite destrutivo com a marca é `deny` e vence `pr`.
7. O perfil KEEP do filho ganha `prod_markers`, `catalog_suffix` e `pii_allow`. Chave ausente usa o padrão. Lista presente substitui o padrão.
8. O `generate` inclui o `tool_deny` de `pr` junto com o de `deny`.
9. Hook Claude: `pr` sai exit 2. Hook Cursor: `permission` deny. A mensagem é a de pull request.
10. Playbook Azure DevOps e GitHub, fora do código. O agente não chama API de portal.
11. Skill `pii-scan` nos dois runtimes, sobre `git diff --cached`. Não é git hook. Segredo continua no pre-commit.
12. Evento `policy_block` em `pr` e `deny`, sem o texto do comando. `run_id` opcional no `audit.jsonl` e em `entregas.jsonl`.
13. `seguranca.md` e `docs/guia/06-seguranca.html` passam a nomear freio local, playbook e remote aplicado. Remote aplicado neste repositório só entra na §1.3 depois de confirmação humana.
14. ADR 010 registra a matriz e os WON'T. Este PRD não cria o arquivo.

### Costas de teste (seams)

A costura mais alta do matcher é a decisão devolvida para um comando: ação, família, pattern e mensagem. O teste usa diretório temporário e um perfil. Não olha a ordem interna dos helpers.

A costura do hook é o adapter que já existe: exit 2 no Claude e `permission` deny no Cursor. O teste não abre o IDE.

A costura do `pii-scan` é o comando da skill num repositório git temporário: exit code e a linha impressa. O teste afirma que o valor cru não aparece.

A costura da correlação é o JSONL: o evento não tem o texto do comando; uma linha antiga de audit e de entregas sem `run_id` continua válida; o `check` do evidence-gate e o `/scorecard` não exigem o campo.

O wiring de texto cobre o playbook, a rule, o guia HTML, o ADR, o seed KEEP e a skill nos dois runtimes.

Essas costas já foram fechadas nas decisões 1–12 e nas lentes 1–10.

---

## Goals (MoSCoW)

**MUST:** severidade `pr` e a precedência; famílias `airflow` e `databricks-uc` com marca; push de tronco em `pr`; `deny` antigo com bypass; `pr` sem bypass; perfil KEEP com as três chaves; `generate` com `tool_deny` de `pr`; hooks dos dois runtimes; playbook dos dois portais; skill `pii-scan` nos dois runtimes; evento `policy_block`; `run_id` opcional na evidência e nas entregas; atualização de `seguranca.md` e de `docs/guia/06-seguranca.html`; ADR 010; pytest.

**SHOULD:** nada além do MUST neste loop.

**COULD:** nada neste loop.

**WON'T:** tag `prod-*`; o agente ligar Edit policy ou branch protection por API; pipeline obrigatório no merge; code owners; gitleaks; telefone, nome, endereço e IP na skill; isenção silenciosa de `tests/`; fundir evidência, fluxo e entregas num arquivo só; severidade que devolve um pull request sem bloquear o comando; `HARNESS_ALLOW_DESTRUCTIVE` liberando `pr`.

---

## User Stories

1. Como mantenedor do canônico, quero a severidade `pr` no contrato que já existe, para a matriz morar no `agent-policies` e não num kernel paralelo.
2. Como matcher, quero a precedência `deny`, depois `pr`, depois `ask`, depois `allow`, para o comando mais restritivo vencer quando dois patterns casam.
3. Como humano no IDE, quero o comando `pr` bloqueado com mensagem de pull request, para eu seguir editando a branch e abrir o pull request.
4. Como humano, quero editar, commitar na branch e abrir o pull request com `gh` ou `az repos pr create` livres, para o bloqueio atingir o comando de produção e o push no tronco.
5. Como operador de bypass, quero `HARNESS_ALLOW_DESTRUCTIVE=1` liberando um `deny` antigo com `AUDIT` no stderr, para o atalho atual continuar auditado.
6. Como operador de bypass, quero o mesmo ambiente ignorado num `pr`, para produção não passar por variável de sessão.
7. Como mantenedor, quero a família `airflow` no core, para publicar, religar e disparar com a marca cair em `pr`.
8. Como mantenedor, quero o mesmo verbo Airflow sem a marca em `allow`, para desenvolvimento local continuar livre.
9. Como mantenedor, quero a família `databricks-uc` no core, para escrita cujo catálogo termina no sufixo configurado cair em `pr`.
10. Como mantenedor, quero escrita em catálogo `dev` ou `sandbox` em `allow`, para o sufixo `_prod` ser a marca e não uma lista de hostnames.
11. Como mantenedor, quero `DROP` e `TRUNCATE` que já são `deny` continuando `deny` sem exigir marca, para o catálogo atual não afrouxar.
12. Como mantenedor, quero overwrite destrutivo com a marca em `deny`, para essa escrita vencer o `pr` da mesma família.
13. Como mantenedor, quero `git push` cujo texto cita `main` ou `master` em `pr`, para o push direto no tronco parar na sessão.
14. Como mantenedor, quero `git push --force` sem essas palavras continuando `ask`, para o force recuperável permanecer pergunta.
15. Como mantenedor, quero `git push --force` que também cita `main` ou `master` em `pr`, para a precedência valer nesse cruzamento.
16. Como mantenedor, quero `git push origin HEAD` sem as palavras `main` e `master` em `allow` no kernel, para esse caso ficar com a policy do portal.
17. Como projeto-filho, quero `prod_markers`, `catalog_suffix` e `pii_allow` no perfil KEEP, para outra marca sobreviver ao re-install.
18. Como projeto-filho, quero chave ausente valendo o padrão, para um perfil antigo continuar válido.
19. Como projeto-filho, quero lista presente substituindo o padrão, para `prod_markers: [live]` não continuar casando `prod`.
20. Como `generate`, quero o `tool_deny` de `deny` e de `pr` na lista estática, para o permissionamento do Claude enxergar o bloqueio novo.
21. Como `generate`, quero `ask` fora dessa lista, para pergunta humana não virar deny estático.
22. Como hook Claude, quero `pr` saindo exit 2, para o runtime bloquear o Bash como já bloqueia o `deny`.
23. Como hook Cursor, quero `pr` devolvendo `permission` deny e a mensagem de pull request, para o processo continuar no contrato atual do adapter.
24. Como hook com motor quebrado, quero severidade omitida ou `deny` fechando e `ask` abrindo, para `pr` não virar um fail open novo.
25. Como hook com JSON inválido no stdin, quero a negação que o adapter já faz, para entrada quebrada continuar negada.
26. Como humano no portal, quero um playbook Azure DevOps e outro GitHub, para ligar as três policies sem o agente chamar API.
27. Como leitor da §1.3, quero os três estados nomeados — freio local, playbook e remote aplicado — para o texto não tratar hook local como branch protection.
28. Como leitor da §1.3 deste repositório, quero o remote aplicado dependente de confirmação humana, para o doc não afirmar proteção que ninguém confirmou.
29. Como autor da skill, quero `pii-scan` lendo só `git diff --cached`, para o diff preparado ser o alvo e o segredo continuar no pre-commit.
30. Como autor da skill, quero CPF ou e-mail falhando com arquivo, tipo e valor mascarado, para o valor cru não aparecer na saída.
31. Como autor da skill, quero diff vazio e legível passando, para um stage limpo não virar falha.
32. Como autor da skill, quero falha do `git diff --cached` saindo 1, com mensagem de diff ilegível e sem conteúdo, para erro de git não contar como diff vazio.
33. Como projeto-filho, quero `pii_allow` como globs de caminho, vazia por padrão, para a exceção ser explícita e `tests/` não ganhar isenção silenciosa.
34. Como fluxo, quero `policy_block` em cada `pr` e cada `deny`, com família, pattern, ação, `run_id` e `task_id` quando houver task, para a trilha não levar o texto do comando.
35. Como fluxo com falha ao gravar o evento, quero o fail-soft atual, para a ação do hook permanecer a que o matcher decidiu.
36. Como evidence-gate, quero `run_id` opcional no `audit.jsonl`, para linha antiga sem o campo continuar válida e o `check` não exigi-lo.
37. Como close da entrega, quero `run_id` opcional na linha de `entregas.jsonl`, para o `/scorecard` não exigi-lo e os três arquivos continuarem separados.
38. Como responsável de SI, quero este SDD no nível **a**, para a skill ser capacidade do framework sem `[AVISO_LGPD]` e sem `rules/pii.md` neste canônico.
39. Como autor do ADR 010, quero a matriz e a lista WON'T no próximo número livre, para o loop seguinte não herdar tag `prod-*` nem API de portal.

---

## Implementation Decisions

- Um kernel só. O pacote `config/agent_policies/` ganha a severidade `pr`. Evidence-gate, fluxo-events e `metrics/entregas.jsonl` continuam arquivos separados. O elo novo é o campo opcional `run_id` e o evento `policy_block`.
- O contrato passa a aceitar `deny | ask | pr` em cada pattern. A precedência é do matcher: primeiro `deny`, depois `pr`, depois `ask`, senão `allow`.
- `pr` é ação de bloqueio, distinta de `deny` para bypass e para a mensagem. A mensagem cita pull request. O comando não segue.
- `HARNESS_ALLOW_DESTRUCTIVE=1` só curto-circuita `deny` para `allow` e escreve o `AUDIT` atual no stderr, com família e pattern. Em `pr` o bypass é ignorado.
- Falha do motor permanece o par atual: severidade omitida ou `deny` fecha; `ask` abre. `pr` não é severidade assumida nessa falha. JSON inválido no stdin continua negado pelos dois adapters.
- Famílias novas no core, always-on: `airflow` e `databricks-uc`. O verbo mora no contrato. A marca mora no perfil e o matcher exige as duas coisas. Sem a marca, o comando dessas famílias fica `allow`.
- Marca padrão de Airflow: o texto do comando contém `prod` ou `production` como substring. Publicar, religar (unpause) e disparar (trigger) com essa marca são `pr`. O canônico não guarda hostname.
- Marca padrão do Unity Catalog: identificador de catálogo terminado em `_prod`. Escrita nesse catálogo é `pr`. Catálogo `dev` ou `sandbox` fica `allow`. O canônico não guarda lista de catálogos.
- `DROP` / `TRUNCATE` que o catálogo já classifica como `deny` permanecem `deny` mesmo sem marca. Overwrite destrutivo só vira `deny` quando a marca de Airflow ou o sufixo de catálogo está presente. Nesse cruzamento, `deny` vence `pr`.
- Família `git`: pattern novo de push cujo texto cita `main` ou `master`, severidade `pr`. `push-force`, `reset-hard` e `clean-fdx` continuam `ask`. Se o force e o tronco casam juntos, `pr` vence. `git commit`, `gh pr create` e `az repos pr create` não entram nesses patterns.
- `git push origin HEAD`, sem `main` nem `master` no texto, não casa o pattern. A policy do portal é quem segura esse caso.
- Perfil `.harness/policies/project_profile.yaml`, seed KEEP. Chaves novas, todas opcionais no arquivo:

```text
prod_markers: [prod, production]   # ausente = este padrão; presente = substitui
catalog_suffix: _prod              # ausente = este padrão; presente = substitui
pii_allow: []                      # globs de caminho; vazio = sem exceção
```

- `families` do perfil continua a lista de extras opt-in. Re-install não sobrescreve o arquivo. Perfil antigo, sem as chaves novas, usa o padrão.
- `generate` emite `tool_deny` de pattern `deny` e de pattern `pr`. Pattern `ask` continua de fora. A lista estática não distingue a mensagem de pull request; quem distingue é o hook, na hora do comando.
- Hooks atuais permanecem o fio. Claude: ação `pr` sai exit 2. Cursor: `permission` deny e o processo no exit 0 que o adapter já usa. Os dois mostram a mensagem de pull request.
- Cada bloqueio `pr` ou `deny` emite `policy_block`. Payload: família, pattern, ação, `run_id`, e `task_id` quando há task ativa. Sem texto do comando. `run_id` ausente na chamada segue o gerador que o fluxo-events já tem. Falha ao gravar herda o fail-soft e não muda a ação.
- `ask` e `allow` não emitem `policy_block`. Repetir o comando reavalia. Cada bloqueio acrescenta um evento. Sem mutex novo.
- `audit.jsonl` e `entregas.jsonl` aceitam `run_id` opcional. A chave entra quando o close já tem um run. Linha antiga sem a chave continua válida. O `check` do evidence-gate não exige o campo. O `/scorecard` não exige o campo. Nenhum dos dois gera `run_id` para preencher buraco.
- Playbook em documento versionado, fora do código e sem cliente de API. Dois portais, as mesmas três policies: push direto em `main` e `master` desligado; tronco só por pull request; no mínimo 1 revisor humano e o autor não conta. Sem pipeline obrigatório, sem code owners, sem tag `prod-*`.
- A §1.3 em `seguranca.md` (e no espelho `.mdc`) e em `docs/guia/06-seguranca.html` nomeia os três estados. O estado remote aplicado descreve o que a confirmação humana autoriza a afirmar. Este loop não registra essa confirmação para este repositório.
- Skill `pii-scan` em `.claude/skills/pii-scan/` e o espelho em `.cursor/skills/pii-scan/`. Os dois roteiam um motor só. O motor não é git hook e não altera `.githooks/pre-commit`.
- Entrada do motor: `git diff --cached`. CPF ou e-mail: exit 1, com arquivo, tipo e máscara, e sem o valor cru. Diff vazio e legível: exit 0. Falha do git: exit 1, mensagem de que o diff não pôde ser lido, sem imprimir conteúdo. Caminho que casa `pii_allow` fica de fora. Lista vazia não isenta nada. `tests/` não tem isenção implícita.
- A skill não lê cofre. Telefone, nome, endereço, IP e segredo ficam fora dela. Segredo continua no pre-commit.
- ADR `docs/adr/010-governance-reforcada.md` e a linha no índice. O número 010 é o próximo depois do 009. Este PRD não cria o arquivo.
- Este loop evolui o canônico. O design não rebinda `CLAUDE.md` para produto-filho e não cria agent novo. Não há agent “policy officer”.
- Install: o seed do perfil permanece `seed: true` KEEP. O template do perfil nasce com as três chaves para instalação nova. A skill entra na propagação do filho, nos dois runtimes. O hook que já existe não é substituído por outro fio.

Esboço que o grill já fixou:

```text
agent-policies.yaml
  severity: deny | ask | pr
  precedência: deny, pr, ask, allow
  core_families: as atuais + airflow + databricks-uc
  git push cujo texto cita main ou master: pr
  git push --force: ask
  airflow publicar/religar/disparar com marca: pr
  databricks-uc escrita com sufixo de catálogo: pr
  DROP/TRUNCATE já deny: permanece deny
  overwrite com marca: deny

.harness/policies/project_profile.yaml    # seed KEEP
  prod_markers: [prod, production]
  catalog_suffix: _prod
  pii_allow: []

Hooks
  pr → Claude exit 2; Cursor permission deny
  mensagem: a mudança segue por pull request
  deny → bypass com AUDIT no stderr
  pr → bypass ignorado

pii-scan
  git diff --cached
  CPF ou e-mail → exit 1, arquivo + tipo + máscara
  git diff --cached falha → exit 1, sem conteúdo
  diff vazio e legível → passa
  não é git hook

policy_block: family, pattern, action, run_id, task_id
  sem texto do comando

audit.jsonl e entregas.jsonl
  run_id opcional
  evidence-gate check não exige
  /scorecard não exige
```

---

## Testing Decisions

Um bom teste olha o comportamento de fora: a ação do matcher, o exit do adapter, a linha do `pii-scan`, o JSON do evento e a linha antiga sem `run_id`. Não afirma a string interna do regex além do que o caso de fora exige.

Módulos cobertos: contrato com `pr`, precedência, famílias novas com e sem marca, git, bypass, `generate`, perfil com chave ausente e com lista substituta, hooks, `pii-scan`, `policy_block`, campo opcional, playbook e §1.3.

Prior art: `tests/agent_policies/` (catálogo, guard, hooks, dogfood da §1.3), `tests/evidence_gate/` (campo que o `check` não exige) e `tests/fluxo_events/` (event type novo e payload). O `pii-scan` usa um repositório git temporário, no mesmo espírito de fixture isolada.

Casos mínimos:

- O contrato carrega um pattern `pr`. Pattern com severidade fora de `deny | ask | pr` continua rejeitado.
- Comando que casa `deny` e `pr` devolve `deny`. Comando que casa `pr` e `ask` devolve `pr`. Comando só `ask` devolve `ask`. Comando fora do catálogo devolve `allow`.
- Airflow de publicar, religar ou disparar com `prod` ou `production` devolve `pr` e a mensagem cita pull request. O mesmo comando sem a marca devolve `allow`.
- Escrita em catálogo terminado em `_prod` devolve `pr`. Catálogo `dev` ou `sandbox` devolve `allow`.
- `DROP` / `TRUNCATE` já cobertos pelo catálogo continuam `deny` sem marca. Overwrite com a marca devolve `deny`. Overwrite sem a marca não usa essa regra nova.
- `git push origin main` e `git push origin master` devolvem `pr`. `git push --force` sem essas palavras devolve `ask`. `git push --force origin main` devolve `pr`. `git push origin HEAD` devolve `allow`. `git commit`, `gh pr create` e `az repos pr create` devolvem `allow`.
- `HARNESS_ALLOW_DESTRUCTIVE=1` transforma um `deny` antigo em `allow` e deixa rastro `AUDIT` no stderr. O mesmo ambiente mantém um `pr` bloqueado.
- `generate` inclui `tool_deny` de `pr` e de `deny`, e deixa `ask` de fora.
- Perfil sem as chaves novas usa `prod`, `production` e `_prod`. Perfil com outra marca usa só essa marca. O teste do seed continua declarando KEEP para `project_profile.yaml`.
- Hook Claude: `pr` sai exit 2. Hook Cursor: `permission` deny. Os dois levam a mensagem de pull request. Stdin inválido continua negado.
- Motor quebrado com severidade omitida ou `deny` fecha. Severidade `ask` abre.
- `pii-scan` sai 1 com CPF ou e-mail, mostra arquivo, tipo e máscara, e a saída não contém o valor cru. Diff vazio e legível sai 0. `git diff --cached` com falha sai 1, diz que o diff não pôde ser lido e não imprime conteúdo.
- Glob em `pii_allow` isenta esse caminho. Caminho fora do glob falha. Não existe isenção automática de `tests/`.
- `policy_block` de um `pr` e de um `deny` traz família, pattern e ação, e não traz o texto do comando. Falha ao emitir não muda a ação.
- Linha de audit e linha de entregas sem `run_id` continuam válidas. O `check` do evidence-gate fica verde sem o campo. O texto do `/scorecard` não exige o campo.
- O playbook descreve as três policies nos dois portais e não contém cliente de API nem tag `prod-*`.
- `seguranca.md`, o espelho `.mdc` e `docs/guia/06-seguranca.html` nomeiam freio local, playbook e remote aplicado. O texto não afirma que o remote deste repositório está protegido.
- A skill existe nos dois runtimes e aponta para o mesmo motor. `.githooks/pre-commit` continua dono de segredo.

Fora do CI obrigatório: abrir o Cursor ou o Claude para ver o hook ao vivo, e ligar as policies no Azure DevOps ou no GitHub.

---

## Out of Scope

Tag `prod-*`. API de portal para ligar Edit policy ou branch protection. Pipeline obrigatório no merge. Code owners. Gitleaks. Telefone, nome, endereço e IP na skill de PII. Isenção silenciosa de `tests/`. Fusão de evidência, fluxo e entregas num arquivo só. Severidade que devolve um pull request sem bloquear o comando. Bypass de `pr` por `HARNESS_ALLOW_DESTRUCTIVE`. Agent “policy officer”. Reescrita do `.claude/` canônico como se este fosse um projeto-filho. Cofre OCI ou Azure Key Vault. `[AVISO_LGPD]` e `rules/pii.md` neste canônico.

---

## SI Considerations

Nível **a**. Dados abertos, sintéticos ou públicos. Sem `[AVISO_LGPD]`. Sem `rules/pii.md` neste canônico. A skill de PII é capacidade do framework para projetos-filhos e não reclassifica este SDD.

O evento `policy_block` não leva o texto do comando. O `pii-scan` mostra arquivo, tipo e máscara, e não imprime o valor cru. O bypass de `deny` continua no stderr com família e pattern. Segredo no diff continua no pre-commit, que não imprime o valor. A skill não lê cofre.

§1.3: hook ausente e `--no-verify` continuam contornando o freio local. O playbook é o passo humano. Remote aplicado só pode ser afirmado depois de confirmação humana de que as três policies estão ligadas neste repositório. Este PRD não traz essa confirmação.

Permissões: o matcher lê o comando da sessão e o perfil local. O `pii-scan` lê o diff preparado. Sem DDL, sem escrita em produção, sem credencial e sem rede no hook.

---

## Further Notes

- Git: branch `feat/governance-reforcada`, HEAD `df15730fcbd51008da90df7a16c0baaedb5848df`, igual a `master` e a `origin/master` no fetch deste turno (2026-10-12, fora do sandbox). `refs/remotes/origin/HEAD` não é symbolic ref. O tronco comparado foi `master`.
- Working tree suja aceita pelo humano. Este PRD não faz stash, commit, push, reset nem clean. `.claude/projetos/alpha/` permanece. `budget-gate.yaml` modificado fica fora deste artefato.
- Não há issue tracker neste desenho. O PRD fica só em `.claude/projetos/governance-reforcada/02-prd.md` e no espelho `.cursor/`. Não foi criado `PRD.md` na raiz. Não foi aberta issue no GitHub nem no Azure DevOps.
- Judge adversarial do grill: **pulado** em 2026-10-12, por pedido explícito do humano. Sem `01b-judge.md`.
- Judge adversarial deste PRD: **pulado** no mesmo pedido. Sem `02b-judge.md`.
- O plano do harness está em `03-harness.md`. Este turno não edita `agent-policies.yaml`, `config/`, `docs/adr/`, `CLAUDE.md` nem `AGENTS.md`.
- ADR 010 continua por escrever. O kernel continua por implementar.

---

## Próximo passo

Harness planejado em `03-harness.md`. Próximo: `/to-tasks` e depois `harness-build`. O design não gerou o kernel.
