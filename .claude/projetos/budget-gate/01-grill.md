# Budget Gate — Grill & Requisitos

Slug: `budget-gate`  
Branch: `feat/budget-gate`  
Grill fechado em: 2026-10-11  
SI: **b** · Tipo: **e** (evolução de framework no canônico, sem produto)  
Fontes: `00-ideia.md`, `00b-codebase.md`, sessão `/grill-me` de 2026-10-11, `sketch/harness-evolution/plan.md` (Loop 4), `INVENTARIO-E-EVOLUCAO-HARNESS.md` §12  
Define gravado em: 2026-10-11

> Decisões 1–17 fechadas no `/grill-me`. A lente de concorrência fechou no define. Não reabrir.

## Checklist de completude (qualquer tipo)

| Dimensão | Status |
|---|---|
| Problema real (não sintoma) | OK — sessão longa não tem teto local de prompts nem de minutos |
| Usuários / personas | OK — ver seção abaixo |
| Critérios de sucesso mensuráveis | OK — ver seção abaixo |
| Out of scope | OK — ver WON'T |
| Restrições técnicas | OK — um kernel, contador local, hook fail open, sem seed de estado |
| SLA / performance | OK — best effort; o hook não espera lock; sem alvo de latência |

Pipeline, Medallion e AI-DEV-KIT: N/A — tipo **e**, sem escopo de pipeline.

## Contexto (da sessão /grill-me)

### Problema

Sessões longas não têm limite de turns, tokens ou dinheiro. O Cursor é assinatura: o harness não vê dólar por token. O sketch já pedia um teto manual de cerca de 15 interações e 90 minutos. No disco não existem `budget-gate.yaml`, `config/budget_gate/`, eventos `budget_warning` / `budget_exhausted`, nem hook de prompt.

### Usuários

| Persona | Pain / necessidade |
|---|---|
| Mantenedor do canônico | Um kernel no formato já shipado (YAML na raiz + `config/` + CLI + pytest + hooks dual-runtime), sem fundir com `/validar`, evidence-gate, eval-gate ou agent-policies |
| Humano no IDE | Ver o aviso ao cruzar 80% e ter o próximo prompt recusado quando o ledger estoura |
| Agents SDD | No enter, declarar o slug ativo para o segundo ledger contar |
| `harness-ship` | Apagar o ponteiro do slug ativo e deixar o acumulado para o delta já gravado na entrega |
| Leitor do `/scorecard` | Ver turns e minutos da entrega, sem moeda |

### Objetivos (MoSCoW)

**MUST:**

- Contrato `budget-gate.yaml` na raiz, com dois ledgers e soft aos 80% (piso inteiro)
- Sessão do IDE: `max_turns` 15, `max_minutes` 90. Slug: `max_turns` 80, `max_minutes` 480
- 1 turn = 1 prompt do usuário submetido ao IDE. Subagentes no mesmo prompt não somam
- Sessão: minutos = agora − `sessionStart` (ociosidade dentro da sessão conta). Zera no `sessionStart`
- Slug: minutos = soma dos trechos ativos (do prompt que declara o slug até o próximo prompt de outro slug ou até o fim da sessão). Acumula pela vida do slug. A noite entre sessões não entra
- Estado gitignored em `.harness/budget/`: `session.json`, `slugs/{slug}.json`, `active-slug`
- `active-slug` é gravado no enter dos agents do `sdd_map` (fases 0–4). O hook não lê o texto do prompt
- Prompt com `active-slug` soma na sessão e no slug. Sem arquivo, soma só na sessão
- O prompt que atinge o máximo passa. O seguinte, com o ledger já estourado, é recusado sem somar de novo. Minuto já no teto recusa antes de somar turn
- Soft deixa o prompt passar e emite `budget_warning`. Hard recusa o prompt e emite `budget_exhausted`. Uma vez por ledger ao cruzar a faixa
- Payload do evento: `ledger` (`session` \| `slug`), `metric` (`turns` \| `minutes`), `value`, `limit`. Sem texto de prompt
- CLI `python -m config.budget_gate check|status` só lê. `check` sai 1 se já estourou e sai 0 abaixo do hard-stop. `status` imprime e sai 0
- Quem soma é o hook. Pytest pode chamar `check` sem gastar orçamento
- Hooks nos dois runtimes: Cursor `sessionStart` + `beforeSubmitPrompt`; Claude `SessionStart` + `UserPromptSubmit`. Engine único em `config/budget_gate/`
- Falha do hook (timeout, JSON inválido, store ilegível) é fail open: o prompt passa e o stderr leva warning. Cursor com `failClosed: false`
- Escrita do ledger sem mutex (última escrita vale). Turn perdido na corrida é aceito. Segundo `sessionStart` zera de novo a sessão
- Ship apaga `active-slug` e preserva `slugs/{slug}.json`
- No close da entrega, `custo_estimado` opcional é o delta do slug desde a entrega anterior: `{"turns": N, "minutes": M}`. A primeira entrega do slug leva o acumulado. Sem moeda. Linha antiga omite o campo
- `/scorecard` mostra turns/minutos quando os dois inteiros existem
- Install foundation always-on: copia o YAML e os hooks. Sem seed de contador. O primeiro `sessionStart` cria o estado. Sem agent budget officer
- Ortogonal a `/validar`, evidence-gate, eval-gate e agent-policies

**SHOULD:**

- Nada além do MUST neste loop

**COULD:**

- Nada neste loop

**WON'T:**

- Model routing automático (Loop 4b)
- Calcular dólar por token, ou campo de moeda obrigatório
- Dev Loop com slug (`prompt-crafter` / `dev-loop-executor` não gravam `active-slug`). O prompt do `/dev` continua contando na sessão
- Verbo `reset` na CLI
- Seed KEEP de `.harness/budget/` ou de contador versionado
- Mutex no ledger
- Fundir o budget em `/validar`, no `collect`/`check` do evidence-gate, no eval-gate ou numa família do agent-policies
- Agent “budget officer”
- Texto de prompt, PII ou secret no evento e no ledger

### Out of Scope

Tudo em WON'T. ADR 009 e o kernel **não** são criados neste artefato.

### Restrições

- Um kernel. Contador local. Sem billing de nuvem e sem rede no `check`/`status`
- SI nível **b**: métricas de sessão, sem identificador direto e sem texto de prompt. Sem `[AVISO_LGPD]`
- SLA: best effort. O hook não espera lock. Sem alvo de latência
- Git: branch `feat/budget-gate` (não é tronco). Base `a76911e`, igual a `origin/master` em 2026-10-11. Working tree suja só com `.claude/projetos/budget-gate/` e `.cursor/projetos/budget-gate/`. Sem commit, stash, push, reset ou clean neste turno
- §1.3: hook local, ledger e `custo_estimado` são forjáveis. Recusar o prompt não é branch protection

## Decisões (1–17) — fechadas

| # | Tema | Escolha |
|---|---|---|
| 1 | Turn | 1 prompt do usuário no IDE |
| 2 | Ledgers | Sessão do IDE e slug quando declarado. Estourar qualquer um arma o gate |
| 3 | Soft / hard | Soft deixa passar e emite `budget_warning`. Hard recusa o próximo prompt e emite `budget_exhausted` |
| 4 | Default da sessão | 15 turns, 90 min, soft aos 80% |
| 5 | Default do slug | 80 turns, 480 min, soft aos 80% |
| 6 | Reset e estado | Sessão zera no `sessionStart`. Slug acumula a vida toda. `.harness/budget/` gitignored. Sem verbo `reset` |
| 7 | CLI | `check` e `status` só leem. O hook soma, e só quando o prompt vai passar |
| 8 | Falha do hook | Fail open |
| 9 | Minutos | Sessão: relógio cheio. Slug: só trechos ativos |
| 10 | `custo_estimado` | Delta do slug `{"turns", "minutes"}`, sem moeda |
| 11 | Slug ativo | Arquivo `active-slug` gravado no enter do SDD |
| 12 | Dev Loop | Fora. Prompt do `/dev` conta na sessão |
| 13 | Eventos | Uma vez por ledger ao cruzar a faixa |
| 14 | Ship | Apaga `active-slug` e preserva o ledger |
| 15 | Runtimes | Cursor e Claude neste loop |
| 16 | Install | Foundation always-on, sem seed de contador |
| 17 | Ortogonalidade | Não entra em `/validar`, evidence-gate, eval-gate nem agent-policies |

80% é piso inteiro: 12/72 na sessão e 64/384 no slug.

## Vault / secrets cloud

- Usa cofre cloud?: **não**
- Provedor: N/A
- N/A — sem key vault. A ideia e o SI não declaram cofre. Contadores locais não são secret.

## Especificações implícitas detectadas

| Lente | Registro |
|---|---|
| **1** Falha de dependência externa | N/A para API de billing. Engine local. JSON inválido ou store ilegível: fail open (decisão 8) |
| **2** Concorrência | Sem mutex. Última escrita do JSON vale. Turn perdido na corrida é aceito. O prompt não espera lock. Confirmado pelo humano em 2026-10-11 |
| **3** Idempotência | `check` e `status` repetidos não somam. Cada prompt permitido soma 1. Segundo `sessionStart` zera de novo a sessão |
| **4** Auth | N/A — CLI e hook locais, sem tenant |
| **5** Dados sensíveis | SI **b** já coberto. Ledger guarda contadores e slug. Sem texto de prompt, sem PII, sem secret |
| **6** Limites | É o próprio kernel: 15/90 na sessão, 80/480 no slug, soft no piso de 80% |
| **7** Auditoria | `budget_warning` e `budget_exhausted` uma vez por ledger. Payload com `ledger`, `metric`, `value`, `limit` |
| **8** Erro visível | Hard-stop recusa o prompt. Falha do hook avisa no stderr e deixa passar |
| **9** Ciclo de vida | `session.json` é substituído no `sessionStart`. O JSON do slug vive com o slug. Sem PII, sem trilha de esquecimento LGPD. Ship não zera o acumulado |
| **10** Contrato externo | Payload de hook do IDE pode mudar. Parse inválido cai no fail open. Sem API de preço de modelo |

## Esboço de contrato

```text
budget-gate.yaml
  session: max_turns 15, max_minutes 90, soft_ratio 0.8
  slug:    max_turns 80, max_minutes 480, soft_ratio 0.8

config/budget_gate/                 # check | status; sem rede; só leitura
.harness/budget/                    # gitignored; criado no sessionStart
  session.json
  active-slug
  slugs/{slug}.json

Hooks
  Cursor: sessionStart, beforeSubmitPrompt
  Claude: SessionStart, UserPromptSubmit
  fail open; failClosed false

fluxo-events
  budget_warning | budget_exhausted
  uma vez por ledger ao cruzar
  payload: ledger, metric, value, limit

Close da entrega
  custo_estimado: {turns, minutes}   # delta do slug; opcional
  /scorecard mostra turns/minutos
  evidence-gate check não exige o campo
```

## Critérios de sucesso mensuráveis

- **Sessão:** no 12º turn ou aos 72 min emite `budget_warning` uma vez e o prompt passa; no prompt seguinte a 15 turns, ou com 90 min já atingidos, o hook recusa sem somar de novo e emite `budget_exhausted` uma vez
- **Slug:** o mesmo desenho em 64/384 (soft) e 80/480 (hard), só com `active-slug` presente
- **CLI:** `check` sai 1 com ledger estourado e sai 0 abaixo disso; `status` sai 0; nenhum dos dois altera o JSON
- **Falha:** hook com store ilegível deixa o prompt passar
- **Corrida:** duas escritas simultâneas não bloqueiam o prompt; a última escrita permanece
- **Ship:** `active-slug` some; `slugs/{slug}.json` permanece
- **Entrega:** a linha nova pode trazer `custo_estimado.turns` e `custo_estimado.minutes`; linha antiga sem o campo continua válida; `/scorecard` mostra o par quando os dois inteiros existem
- **Install:** foundation copia YAML e hooks; não há `seed: true` de contador
- **SI:** evento e ledger sem texto de prompt e sem identificador direto

## Invariantes que se mantêm

- Um kernel, contador local, sem billing
- Dois ledgers, soft e hard
- CLI só lê; hook soma
- Fail open, sem mutex
- Ortogonal a `/validar`, evidence-gate, eval-gate e agent-policies
- SI nível b
- Git hygiene: sem commit neste turno; SDD fora do tronco
- §1.3: o hook não impede merge

## Define (2026-10-11)

O define releu `00-ideia.md`, `00b-codebase.md` e o Q&A do grill. A lente 2 estava em aberto e fechou em última escrita sem mutex.

| Gate | Resultado |
|---|---|
| Completude (passo 2) | Seis dimensões OK |
| Pipeline / Medallion / AI-DEV-KIT (2a, 2c) | N/A — tipo e, sem pipeline |
| Vault (2b) | N/A — sem key vault |
| Lentes 1–10 | Lente 2 perguntada e fechada; as demais já cobertas ou N/A |
| Git | Branch `feat/budget-gate` ≠ tronco. Working tree só com este slug. Sem commit |

ADR 009 não foi criado neste turno. O kernel não foi implementado.

## Judge (adversarial, grill/PRD)

- Status: **pulado** — o humano escolheu, em 2026-10-11, seguir direto para o `harness-design`. Sem `01b-judge.md`.
- O adversarial-judge continua consultivo, via OpenRouter, só para grill ou PRD.

## Próximo passo

Diga `harness-design` para gerar o PRD e montar o harness. ADR 009 continua entregável da fase 0, com as decisões 1–17 fechadas. Não foi criado neste turno.
