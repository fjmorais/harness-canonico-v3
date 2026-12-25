# Eval Gate — Retrospectiva de Ship

Ship em: 2026-10-11

## Métricas de entrega (via /scorecard)

Período do fluxo: 2026-10-11. Branch `feat/eval-gate`. A entrega do kernel está em `5c20642`. As issues 117–125 foram gravadas em `metrics/entregas.jsonl` depois desse SHA, com `eval` 9/9 da suíte `report`. Não houve push.

| Métrica | Valor |
|---|---|
| Tasks entregues | 9/9 com `Status: done` em `tasks/eval-gate/` e no `tasks/README.md` |
| Critérios de aceite atendidos | 35/35 nas tasks (checks `[x]`) e evidence-gate do ship (tasks 117–125, exit 0) |
| Tentativas medianas até gate verde | 1 (oito tasks com 1, a 117 com 2) |
| Veredito do revisor: aprovado / ressalvas / bloqueado | 8 / 1 / 0 (a ressalva é a 118; sem bloqueante) |
| Intervenções humanas | 0 nas nove linhas. O humano retomou o build uma vez, sem editar o diff |
| Taxa de autonomia | 9/9 (`intervencoes_humanas` 0) |
| Eval | 9/9 em cada linha. É a suíte inteira no `report`, não um placar por task |
| Change-failure | sem dado de issue tracker; nenhuma task local reaberta neste ship |
| Lead time | sem dado de issue tracker |
| Gate do pacote | 36 passed em `tests/eval_gate`; `mypy config/eval_gate` sem issues |

### Por issue

Aceite vem dos critérios marcados e do `evidence_gate check` com `--entregas`. Gate e revisor vêm das notas da task. Autonomia é 0 intervenções em todas. Lead time continua sem issue tracker.

| # | Título | Aceite | Gate (tent.) | Revisor | Lead time | Autônoma |
|---|---|---|---|---|---|---|
| 117 | Contrato das três rubricas | 5/5 | verde (2) | aprovado | sem dado | sim |
| 118 | CLI run e report | 4/4 | verde (1) | aprovado com ressalvas | sem dado | sim |
| 119 | Golden da rubrica DE | 4/4 | verde (1) | aprovado | sem dado | sim |
| 120 | Golden da rubrica infra | 4/4 | verde (1) | aprovado | sem dado | sim |
| 121 | Golden da rubrica refactor | 4/4 | verde (1) | aprovado | sem dado | sim |
| 122 | Judge e call site no build | 4/4 | verde (1) | aprovado | sem dado | sim |
| 123 | Close e fração no scorecard | 4/4 | verde (1) | aprovado | sem dado | sim |
| 124 | Install foundation sem seed | 3/3 | verde (1) | aprovado | sem dado | sim |
| 125 | ADR, cheatsheet e guia | 3/3 | verde (1) | aprovado | sem dado | sim |

### Leitura para stakeholders

O kernel de eval offline está no commit `5c20642`: contrato, CLI, três rubricas, judge fail-soft, close com `eval.matched`/`eval.total` e ADR 008. O scorecard passa a ver 117–125 em `metrics/entregas.jsonl`, cada uma com fração 9/9. Uma task saiu com ressalva e nenhuma virou bloqueante. Não houve push.

## O que funcionou bem

- As nove tasks fecharam `done` e o evidence-gate do ship passou em 117–125 (exit 0).
- O detector automático de drift veio limpo. `AGENTS.md` já estava derivado do `CLAUDE.md`.
- O pacote `tests/eval_gate` fechou com 36 passed neste ship.
- O pino `expect` separou a prova mecânica do parecer do judge.

## O que melhorar

- O ship arquivou as tasks `done` antes do SHA. O acordo posterior gravou as linhas; o próximo fluxo pode appendar no mesmo dia do commit, sem esperar um segundo pedido.
- A task 118 saiu com ressalva: os ramos infra e refactor do mapa de estratégias ainda não tinham fixture naquele momento. As tasks 120 e 121 cobriram isso depois. Este ship não abriu regressão extra.
- O build foi interrompido e retomado na 124. O índice chegou a marcar 117–123 como done com a 124 ainda aberta.

## Armadilhas encontradas (para o próximo projeto)

- Working tree suja era a entrega deste SDD. Sem acordo, o ship arquiva a prosa. O acordo chegou depois e as linhas usam o SHA `5c20642`.
- `git status` neste ship mostra `fluxo/events.jsonl` e `live.html` alterados em `visao-grafica-fluxo-agentes` (`.claude` e `.cursor`). Não foram revertidos.
- O `check_context_drift.py --warn` avisou 26 variáveis de ambiente do host fora do `CLAUDE.md`. Este projeto não as rastreia; ficam fora do sync.
- O glossário `CONTEXT.md` não listava memory-gate, context-builder nem eval-gate. O detector automático não vê essa tabela. Este ship acrescentou os três termos, porque o código já existe.

## ADRs desta implementação

- [ADR-008](../../../docs/adr/008-kernel-eval-gate.md): kernel de eval offline, CLI `run|report`, pino `expect`, judge fail-soft, sem fundir com o evidence-gate.

## Harness — o que aprendemos

- YAML + `config/eval_gate/` + agent `eval-judge` + foundation sem seed cobriram o fluxo. Não faltou officer de eval.
- O evidence-gate prova o aceite por task. O `/scorecard` prova a entrega commitada. Os dois se encontram quando a linha traz `evidencias_ref` e o SHA `5c20642`.
- A ressalva da 118 mostra que um mapa de estratégias sem fixture das outras rubricas parece verde cedo. O corte em tasks separadas segurou a prova.
