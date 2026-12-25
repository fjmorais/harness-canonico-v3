# Budget Gate — Decisões de Harness

Slug: `budget-gate`  
Branch: `feat/budget-gate`  
Data: 2026-10-11  
PRD: `02-prd.md`  
Judge: grill (b) + PRD (b) pulados — sem `01b-judge.md` / `02b-judge.md`  
Plano confirmado pelo humano em 2026-10-11.

> Este ship evolui o canônico (framework). Não cria `.claude/` de produto-filho.
> CONTEXT_REBIND não se aplica. Implementação fica para `/to-tasks` → `harness-build`.

## Invariantes (sempre valem)

- Um kernel, uma autoridade. O budget não se funde com `/validar`, evidence-gate, eval-gate nem agent-policies
- SI **b**. Ledger e evento sem texto de prompt e sem identificador direto. Sem `[AVISO_LGPD]`
- CLI só lê: `check` sai 1 se já estourou e sai 0 abaixo disso; `status` imprime e sai 0
- Quem soma é o hook. Fail open se o engine falhar. Escrita do JSON sem mutex
- 1 turn = 1 prompt do usuário. Sessão 15/90. Slug 80/480. Soft no piso de 80%
- Sem agent budget officer. Sem verbo `reset`
- Espelho `.claude/` ↔ `.cursor/` na mesma sessão em que o build editar agent, command, rule ou hook
- Commit e push só com acordo explícito
- §1.3: ledger, hook e `custo_estimado` são locais; recusar o prompt não impede merge

## Naming fechado no architect

| Item | Escolha | Motivo |
|---|---|---|
| CLI | `python -m config.budget_gate check\|status` | Grill: só estes verbos, só leitura. `--slug` opcional só escolhe qual ledger ler |
| Contrato | `budget-gate.yaml` na raiz | Defaults de sessão e de slug, `soft_ratio` 0.8 |
| Pacote | `config/budget_gate/` | Engine, CLI e a função que fecha o trecho |
| Estado | `.harness/budget/` gitignored | `session.json`, `active-slug`, `slugs/{slug}.json` |
| Eventos | `budget_warning`, `budget_exhausted` | Uma vez por ledger e por métrica, no fluxo do slug ativo |
| Close | `custo_estimado.turns` e `custo_estimado.minutes` | Delta do slug, sem moeda |
| Docs | `docs/budget-gate-cheatsheet.md` | Uma página + ortogonalidade |
| ADR | `docs/adr/009-kernel-budget-gate.md` | 009 é o próximo depois do 008 |
| Testes | `tests/budget_gate/` | CLI, decisão do hook com relógio injetado, wiring de texto |

## Gate de redundância

| Candidato | Cobertura | Decisão |
|---|---|---|
| `agent-policies` | Deny de shell destrutivo, fail closed no deny | Não conta prompt nem minuto. Permanece. O hook de budget é outro evento e fica fail open |
| `fluxo-events` | Telemetria de fase e agent | Não decide recusa. Ganha dois event types; não vira o contador |
| `eval-judge` / `revisor-codigo` | Parecer de qualidade | Não medem sessão. Permanecem |

Nenhum agent existente cobre o contador. O PRD veta agent “budget officer”. O plano não cria agent.

## Mapa decisão → artefato → pilar

| Decisão | Artefato | Pilar | Quem lê |
|---|---|---|---|
| Tetos e soft 0.8 | `budget-gate.yaml` | validação | loader + testes |
| Engine e CLI só leitura | `config/budget_gate/` | validação | hook, pytest, close |
| Estado local | `.harness/budget/` + linha no `.gitignore` | estado | hook e CLI |
| Recusa do próximo prompt | hooks Cursor `sessionStart` + `beforeSubmitPrompt`; Claude `SessionStart` + `UserPromptSubmit` | validação | IDE |
| Slug ativo no enter SDD | instrução nos agents do `sdd_map` fases 0–4 | execução | o próprio agent, no enter |
| Dev Loop fora | sem instrução nova em `prompt-crafter` e `dev-loop-executor` | execução | esses agents |
| Fechar trecho e apagar ponteiro | instrução no `harness-ship` chama a função pública do pacote | execução | ship |
| Delta na entrega | helper do close + texto do `/scorecard` | validação | close e scorecard |
| Dois event types | `fluxo-events.yaml` | ferramentas | emit do hook e o render |
| Foundation sem seed de contador | `stack_map` copia YAML e hooks; `config/` já entra | ferramentas | `/install-harness` |
| Ortogonalidade | `docs/budget-gate-cheatsheet.md` | estado | humano + próximo agente |
| ADR 009 | `docs/adr/009-kernel-budget-gate.md` | estado | humano + agent |
| Contagem no guia do canônico | `CLAUDE.md` / `AGENTS.md` no ship | estado | próximo agente |

## O que o architect NÃO gera agora

Código, contrato YAML, hooks, cheatsheet, ADR, gitignore e o texto novo dentro dos agents, do ship, do close e do `/scorecard` ficam para o `harness-build`, depois de `/to-tasks`. Este arquivo é o contrato do plano.

### Agentes criados neste turno

Nenhum arquivo de agent.

### Agents e commands a estender no build

- Agents do `sdd_map` (fases 0–4): no enter, gravam `.harness/budget/active-slug` com o slug do fluxo
- `harness-ship`: apaga o ponteiro e chama a função que fecha o trecho aberto. Não zera `slugs/{slug}.json`
- Close da entrega: grava `custo_estimado` quando há slug. `evidence-gate check` não exige o campo. `collect` não roda o budget
- `/scorecard`: mostra turns e minutos quando os dois inteiros existem; linha antiga fica “sem dado”
- Espelho `.cursor/` na mesma sessão
- `install-harness`: YAML e hooks na foundation, sem `seed: true` do diretório de estado. O hook novo não substitui o do agent-policies

### Rules

Nenhuma rule nova. A cheatsheet carrega a ortogonalidade.

### KBs

Nenhum KB novo.

### Skills

Nenhuma skill nova.

### Settings / hooks

O build acrescenta os hooks de sessão e de prompt nos dois runtimes. `failClosed` do hook de budget fica falso. A lista `permissions` do `settings.json` não muda. O hook `beforeShellExecution` / `PreToolUse` do agent-policies permanece.

## O que não entra neste loop

- Model routing e dólar por token
- Campo de moeda em `custo_estimado`
- Slug no Dev Loop
- Verbo `reset` e seed de `.harness/budget/`
- Mutex
- Fusão com `/validar`, evidence-gate, eval-gate ou agent-policies
- Agent “budget officer”
- Texto de prompt no ledger ou no evento
- Rebind de `CLAUDE.md` para produto-filho
- `Makefile`

## Próximo passo

Rode `/to-tasks` para fatiar o PRD em tasks locais (`tasks/budget-gate/`). Depois diga `harness-build` para implementar. `/to-issues` não se aplica: o `CLAUDE.md` não declara issue tracker.
