# Eval Gate — Decisões de Harness

Slug: `eval-gate`  
Branch: `feat/eval-gate`  
Data: 2026-10-11  
PRD: `02-prd.md`  
Judge: grill (b) + PRD (b) pulados — sem `01b-judge.md` / `02b-judge.md`  
Plano confirmado pelo humano em 2026-10-11.

> Este ship evolui o canônico (framework). Não cria `.claude/` de produto-filho.
> CONTEXT_REBIND não se aplica. Implementação fica para `/to-tasks` → `harness-build`.

## Invariantes (sempre valem)

- Um kernel, uma autoridade. O eval não se funde com evidence-gate, `/validar`, `revisor-codigo` nem `adversarial-judge`
- SI **b**. Fixture sintético, sem identificador direto. Sem `[AVISO_LGPD]`
- CLI determinística: `run` e `report` sem LLM e sem rede
- `expect` é o único pino. `run` sai 1 na divergência ou com suíte vazia. `report` imprime `matched` e `total` e sai 0
- `harness-build` chama o `eval-judge` depois do `run`, fail-soft. O veredito não trava o ship e não entra no pytest
- Sem hook de IDE. Sem seed. Casos golden só no canônico
- Espelho `.claude/` ↔ `.cursor/` na mesma sessão em que o build editar agent, command ou rule
- Commit e push só com acordo explícito
- §1.3: `judge.md` e a linha de entregas são locais; o veredito não impede merge

## Naming fechado no architect

| Item | Escolha | Motivo |
|---|---|---|
| CLI | `python -m config.eval_gate run\|report` | Mesmo padrão dos outros kernels |
| Contrato | `eval-gate.yaml` na raiz | Fonte única versionada |
| Pacote | `config/eval_gate/` | PRD e grill |
| Casos | `tests/eval_golden/<rubrica>/<id>/case.yaml` + mini-árvore | Pino `expect`; fora do install |
| Agent | `eval-judge` em `workflow/` | Sessão limpa; não é o template `eval-runner` |
| Veredito | `.claude/projetos/{slug}/eval/judge.md` + espelho `.cursor` | Um arquivo por slug; segunda escrita substitui |
| Close | `eval.matched` e `eval.total` na linha de `metrics/entregas.jsonl` | Inteiros; o `/scorecard` mostra a fração |
| Docs | `docs/eval-gate-cheatsheet.md` | Uma página + ortogonalidade |
| ADR | `docs/adr/008-kernel-eval-gate.md` | 008 é o próximo depois do 007 |
| Testes | `tests/eval_gate/` | Costura na CLI, prior art evidence e memory |

## Gate de redundância

| Candidato | Cobertura | Decisão |
|---|---|---|
| `revisor-codigo` | Parecer no mesmo runtime, bloqueia o build por instrução | Não cobre sessão limpa nem rubrica determinística. Permanece |
| `adversarial-judge` | Segunda opinião de grill/PRD via OpenRouter, não bloqueia | Não lê diff de entrega nem golden set. Permanece |
| Template `eval-runner` | Roda uma suíte e devolve veredito | A suíte deste loop é a CLI. Não criar esse agent |

O `eval-judge` fica abaixo de 60% de overlap com os dois agents acima: o pacote é diff + rubrica, sem transcript, e o exit do `run` não muda.

## Mapa decisão → artefato → pilar

| Decisão | Artefato | Pilar | Quem lê |
|---|---|---|---|
| Três rubricas e asserções permitidas | `eval-gate.yaml` | validação | loader + testes |
| Engine `run` / `report` | `config/eval_gate/` | validação | CLI e pytest |
| Golden set congelado | `tests/eval_golden/` | validação | `run` |
| Pytest do comportamento externo | `tests/eval_gate/` | validação | `/validar` |
| Judge da entrega, sessão limpa | agent `eval-judge` (espelho `.cursor/`) | execução | `harness-build` |
| Call site fail-soft depois do `run` | instrução em `harness-build` | execução | agent de build |
| Fração por entrega | campo `eval` em `metrics/entregas.jsonl` + texto do `/scorecard` | validação | close e scorecard |
| Foundation sem seed | `stack_map` copia YAML e o agent; `config/` já entra | ferramentas | `/install-harness` |
| Ortogonalidade | `docs/eval-gate-cheatsheet.md` | estado | humano + próximo agente |
| ADR 008 | `docs/adr/008-kernel-eval-gate.md` | estado | humano + agent |
| Contagem no guia do canônico | `CLAUDE.md` / `AGENTS.md` no ship | estado | próximo agente |

## O que o architect NÃO gera agora

Código, contrato YAML, casos golden, cheatsheet, ADR, o agent `eval-judge` e o texto novo dentro de `harness-build`, do close e do `/scorecard` ficam para o `harness-build`, depois de `/to-tasks`. Este arquivo é o contrato do plano.

### Agentes criados neste turno

Nenhum arquivo de agent. O build cria `eval-judge`.

### Agents e commands a estender no build

- `eval-judge`: workflow, `model: inherit`, lê diff e rubrica, grava `judge.md`, não corrige código
- `harness-build`: depois do `run`, chama o judge fail-soft
- `/scorecard`: mostra `matched/total` quando o par existe; linha antiga fica “sem dado”
- Close da entrega: grava os dois inteiros. `evidence-gate check` não exige o campo. `collect` não roda o eval
- Espelho `.cursor/` na mesma sessão
- `install-harness`: YAML e agent na foundation, sem `seed: true`

### Rules

Nenhuma rule nova. A cheatsheet carrega a ortogonalidade.

### KBs

Nenhum KB novo.

### Skills

Nenhuma skill nova.

### Settings / hooks

Nenhum hook de IDE. `settings.json` e `hooks.json` não mudam por causa deste kernel.

## O que não entra neste loop

- Eval online em produção e ensemble de modelos
- Baseline de score separado do `expect`
- Bloqueio de ship pelo veredito
- `Makefile`, seed e `.harness/eval-gate`
- Fusão com o `collect`
- OpenRouter no `eval-judge`
- Event type novo de fluxo-events
- Agent `eval-runner` e agent “eval officer”
- Rebind de `CLAUDE.md` para produto-filho

## Próximo passo

Rode `/to-tasks` para fatiar o PRD em tasks locais (`tasks/eval-gate/`). Depois diga `harness-build` para implementar. `/to-issues` não se aplica: o `CLAUDE.md` não declara issue tracker.
