# Governance Reforçada — Decisões de Harness

Slug: `governance-reforcada`  
Branch: `feat/governance-reforcada`  
Data: 2026-10-12  
PRD: `02-prd.md`  
Judge: grill e PRD pulados em 2026-10-12 — sem `01b-judge.md` / `02b-judge.md`  
Plano fechado no design. A implementação é `/to-tasks` → `harness-build`.

> Este ship evolui o canônico (framework). Não cria `.claude/` de produto-filho.
> CONTEXT_REBIND não se aplica. Este turno não gera contrato, código, hook, skill, ADR nem guia.

## Invariantes (sempre valem)

- Um kernel, o `agent-policies` expandido. Evidence, fluxo e entregas continuam em arquivos separados
- SI **a**. Sem `[AVISO_LGPD]` e sem `rules/pii.md` neste canônico. A skill de PII não reclassifica o SDD
- Precedência `deny` → `pr` → `ask` → `allow`
- `pr` bloqueia na sessão, com mensagem de pull request, e ignora `HARNESS_ALLOW_DESTRUCTIVE`
- `deny` antigo conserva o bypass com `AUDIT` no stderr
- Marca de Airflow e sufixo de catálogo vêm do perfil. Sem marca, as famílias novas deixam passar
- Perfil `.harness/policies/project_profile.yaml` permanece seed KEEP
- Skill `pii-scan` não é git hook. Segredo continua no `.githooks/pre-commit`
- `policy_block` não leva o texto do comando. `run_id` é opcional na evidência e nas entregas
- O agente não chama API de portal. Sem tag `prod-*`
- Remote aplicado na §1.3 deste repositório só depois de confirmação humana. Este plano não a registra
- Espelho `.claude/` ↔ `.cursor/` na mesma sessão em que o build editar skill, rule ou hook
- Commit e push só com acordo explícito
- §1.3: hook ausente e `--no-verify` continuam contornando o freio local

## Naming fechado no design

| Item | Escolha | Motivo |
|---|---|---|
| Contrato | `agent-policies.yaml` | Severidade `pr` e famílias `airflow` e `databricks-uc` no kernel que já existe |
| Pacote | `config/agent_policies/` | Matcher, guard, generate e hooks. O motor do `pii-scan` fica no mesmo pacote, chamado pela skill |
| Perfil | `.harness/policies/project_profile.yaml` | `prod_markers`, `catalog_suffix`, `pii_allow`. Seed KEEP |
| Template | `config/agent_policies/templates/policies/project_profile.yaml` | Instalação nova nasce com as três chaves. Re-install não sobrescreve o filho |
| Hooks | fios atuais Claude e Cursor | `pr` reusa exit 2 e `permission` deny. Sem fio novo |
| Evento | `policy_block` | Família, pattern, ação, `run_id`, `task_id` quando houver task. Sem comando |
| Campos opcionais | `run_id` em `audit.jsonl` e `entregas.jsonl` | `check` e `/scorecard` não exigem |
| Skill | `pii-scan` nos dois runtimes | `.claude/skills/pii-scan/` e `.cursor/skills/pii-scan/` roteiam o mesmo motor |
| Playbook | `docs/governance-playbook.md` | Azure DevOps e GitHub, fora do código, sem API |
| Rule | `seguranca.md` e o espelho `.mdc` | Três estados da §1.3. Não é rule nova |
| Guia | `docs/guia/06-seguranca.html` | Os mesmos três estados no guia didático |
| Cheatsheet | `docs/agent-policies-cheatsheet.md` | A §1.3 do kernel acompanha os três estados |
| ADR | `docs/adr/010-governance-reforcada.md` | 010 é o próximo depois do 009. Entregável do build |
| Testes | `tests/agent_policies/` e o caso do `pii-scan` | Estende o pacote que já trava deny/ask, hooks e §1.3 |

## Gate de redundância

| Candidato | Cobertura | Decisão |
|---|---|---|
| `agent-policies` | Deny/ask, bypass, hooks, generate | É o kernel deste loop. Ganha `pr`, duas famílias e a marca do perfil |
| `.githooks/pre-commit` | Heurística de segredo | Permanece o único hook de segredo. O `pii-scan` não entra ali |
| `git-hygiene` | Nome de branch e título de PR | Não vira branch protection. O push de tronco mora no matcher |
| `evidence-gate` | Aceite e `audit.jsonl` | Não classifica shell. Ganha `run_id` opcional |
| `fluxo-events` | Telemetria | Não decide o bloqueio. Ganha `policy_block` |
| `entregas.jsonl` / `/scorecard` | Linha de entrega | Não exigem `run_id`. O campo é opcional |
| `eval-judge` / `revisor-codigo` | Parecer | Não aplicam policy de portal. Permanecem |

Nenhum agent existente cobre a matriz. O PRD veta agent “policy officer”. O plano não cria agent.

## Mapa decisão → artefato → pilar

| Decisão | Artefato | Pilar | Quem lê |
|---|---|---|---|
| Severidade `pr` e precedência | `agent-policies.yaml` + matcher | validação | guard, hooks, pytest |
| Famílias `airflow` e `databricks-uc` | contrato, core always-on | validação | matcher |
| Push de tronco em `pr`; force continua `ask` | família `git` | validação | matcher |
| Overwrite com marca em `deny`; DROP/TRUNCATE atuais intactos | patterns das famílias | validação | matcher |
| Marca do filho | perfil KEEP + template | estado | matcher e `pii-scan` |
| Lista estática | `generate` | ferramentas | install / permissions |
| Bloqueio na sessão | hooks Claude e Cursor já existentes | validação | IDE |
| Trilha sem o comando | `fluxo-events.yaml` + emit no guard | ferramentas | live e pytest |
| Correlação opcional | audit e `entregas.jsonl` | estado | close; `check` e scorecard toleram ausência |
| Scan de CPF e e-mail | skill `pii-scan` nos dois runtimes + motor único | execução | o agent, sob demanda; pytest |
| Policies de portal | `docs/governance-playbook.md` | estado | humano |
| Três estados da §1.3 | `seguranca.md`, espelho `.mdc`, guia HTML, cheatsheet | estado | humano + próximo agente |
| ADR 010 | `docs/adr/010-governance-reforcada.md` + índice | estado | humano + agent |
| Propagação | install: seed KEEP + skill nos dois runtimes | ferramentas | `/install-harness` |

## O que o build vai criar ou alterar

O design só registra o plano. Quem implementa é o `harness-build`, depois de `/to-tasks`.

### Contrato

- `agent-policies.yaml` aceita `pr` além de `deny` e `ask`
- `core_families` ganha `airflow` e `databricks-uc`
- Patterns de publicar, religar e disparar Airflow, de escrita UC, de overwrite com marca e de push cujo texto cita `main` ou `master`
- O matcher aplica a marca lida do perfil. Chave ausente usa `prod`, `production` e `_prod`. Lista presente substitui o padrão

### Perfil KEEP

- Template e schema do perfil ganham `prod_markers`, `catalog_suffix` e `pii_allow`
- `seed: true` permanece KEEP. Re-install não sobrescreve `.harness/policies/project_profile.yaml`
- `pii_allow` vazia não isenta caminho. Não há isenção de `tests/`

### Hooks e generate

- `generate` coloca na lista estática o `tool_deny` de `deny` e de `pr`
- Claude: `pr` sai exit 2. Cursor: `permission` deny. Mensagem de pull request
- Bypass só no `deny`, com `AUDIT` no stderr
- Falha do motor: omitida ou `deny` fecha; `ask` abre. Stdin inválido continua negado
- O fio do hook não é trocado

### Skill pii-scan

- `SKILL.md` em `.claude/skills/pii-scan/` e em `.cursor/skills/pii-scan/`
- Um motor só, no pacote do kernel, invocado pela skill. Não é segundo git hook
- `git diff --cached`: CPF ou e-mail falham com arquivo, tipo e máscara; diff vazio e legível passa; falha do git sai 1 sem conteúdo
- O pre-commit de segredo permanece

### Evento e campos opcionais

- `policy_block` no contrato do fluxo-events
- Payload sem texto do comando. `task_id` quando há task. `run_id` segue o gerador do fluxo se a chamada não trouxer um
- Falha do emit não muda a ação do hook
- `run_id` opcional no `audit.jsonl` e na linha de `entregas.jsonl`. Ausência continua válida. `check` e `/scorecard` não exigem o campo

### Playbook, rule, guia e ADR

- `docs/governance-playbook.md`: Azure DevOps e GitHub; sem push direto em `main`/`master`; tronco só por pull request; no mínimo 1 revisor humano e o autor não conta. Sem pipeline obrigatório, sem code owners, sem tag `prod-*`, sem API
- `seguranca.md` e `.cursor/rules/seguranca.mdc`: freio local, playbook e remote aplicado
- `docs/guia/06-seguranca.html` e `docs/agent-policies-cheatsheet.md` com os mesmos três estados
- O texto não afirma que o remote deste repositório está protegido
- ADR 010 e o índice em `docs/adr/`. Entregável do build, não deste turno

### Testes

- Estender `tests/agent_policies/` para contrato, precedência, famílias, git, bypass, generate, perfil, hooks e dogfood da §1.3
- Caso do `pii-scan` em repositório temporário, incluindo falha do git e glob de `pii_allow`
- Caso do `policy_block` sem o comando, e do `run_id` ausente no audit, nas entregas, no `check` e no `/scorecard`
- Caso de texto do playbook, da rule, do guia e do seed KEEP

### Agentes criados neste turno

Nenhum arquivo de agent.

### Agents e commands a estender no build

Nenhum agent novo. O hook já é o call site do matcher. A skill é sob demanda, não um passo obrigatório do SDD. O close da entrega pode gravar `run_id` quando já existir um run; não inventa o campo. Espelho `.cursor/` na mesma sessão em que o build criar a skill ou editar a rule.

### Rules

Nenhuma rule nova. O build atualiza `seguranca.md` e o espelho `.mdc`.

### KBs

Nenhum KB novo.

### Skills

Nenhuma skill neste turno. O build cria `pii-scan` nos dois runtimes.

### Settings / hooks

O build não adiciona evento de hook. Ajusta a decisão `pr` nos adapters que já estão em `PreToolUse` e `beforeShellExecution`. A lista `permissions` gerada passa a incluir o `tool_deny` de `pr` quando o `generate` rodar no build. O `failClosed` do deny permanece o do kernel atual.

## O que não entra neste loop

- Tag `prod-*`
- API de portal
- Pipeline obrigatório e code owners
- Gitleaks, telefone, nome, endereço e IP no scan
- Isenção silenciosa de `tests/`
- Arquivo único de evidência, fluxo e entregas
- Ação que devolve pull request sem bloquear
- Bypass de `pr`
- Agent “policy officer”
- Confirmação de remote aplicado neste repositório
- Rebind de `CLAUDE.md` para produto-filho
- Edição, neste turno de design, de `agent-policies.yaml`, `config/`, `docs/adr/`, `CLAUDE.md` e `AGENTS.md`

## Próximo passo

Rode `/to-tasks` para fatiar o PRD em tasks locais (`tasks/governance-reforcada/`). Depois diga `harness-build` para implementar. `/to-issues` não se aplica: este desenho não publica issue no GitHub nem no Azure DevOps.
