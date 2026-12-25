# Context Engineering — Retrospectiva de Ship

Ship em: 2026-10-11

## Métricas de entrega (via /scorecard)

Período do fluxo: 2026-10-11. Branch `feat/context-engineering`, HEAD `cab6a89`, zero commits à frente da base. `gh` não está instalado. `git log cab6a89..HEAD` está vazio. `metrics/entregas.jsonl` tem 98 linhas, issues 1–106. As issues 107–116 não aparecem. Sem SHA, esta retrospectiva não appenda entrega.

O scorecard do arquivo histórico (issues 1–106) mede outro conjunto: critérios 380/380, mediana de tentativas 1, revisor 44 aprovado / 54 com ressalvas / 0 bloqueado, `intervencoes_humanas == 0` em 98/98. Esse agregado não inclui este fluxo.

| Métrica | Valor |
|---|---|
| Tasks entregues | 10/10 com `Status: done` em `tasks/context-engineering/` e no `tasks/README.md` |
| Critérios de aceite atendidos | 34/34 no evidence-gate do ship (checks 107–116, exit 0) |
| Tentativas medianas até gate verde | 1,5 nas notas das tasks (cinco com 1, cinco com 2). Sem linha em `entregas.jsonl` |
| Veredito do revisor: aprovado / ressalvas / bloqueado | 3 / 7 / 0 (notas das tasks; sem bloqueante) |
| Intervenções humanas | sem dado — `entregas.jsonl` não tem 107–116 |
| Taxa de autonomia | sem dado — o scorecard não vê estas tasks até um commit humano com SHA |
| Change-failure | sem dado (`gh` ausente; nenhuma task local reaberta neste ship) |
| Lead time | sem dado de issue tracker |
| Gate do pacote | 37 passed em `tests/context_builder` (pytest neste ship, 0,49s) |
| Suíte cheia | 579 passed, número reportado pelo build na task 116; esta fase não reexecutou a suíte inteira |

### Por issue

Aceite vem do `evidence_gate check` deste ship. Gate e revisor vêm das notas da task. Autonomia fica sem dado em todas.

| # | Título | Aceite | Gate (tent.) | Revisor | Lead time | Autônoma |
|---|---|---|---|---|---|---|
| 107 | Contrato das cinco fases | 5/5 | verde (2) | aprovado com ressalvas | sem dado | sem dado |
| 108 | Render do default | 4/4 | verde (1) | aprovado com ressalvas | sem dado | sem dado |
| 109 | Override por chave da task | 2/2 | verde (2) | aprovado com ressalvas | sem dado | sem dado |
| 110 | Render recusa path e fase | 3/3 | verde (2) | aprovado com ressalvas | sem dado | sem dado |
| 111 | Write substitui o handoff | 3/3 | verde (1) | aprovado | sem dado | sem dado |
| 112 | Espelho opcional no Cursor | 2/2 | verde (1) | aprovado | sem dado | sem dado |
| 113 | Skill e render da fase 4 | 3/3 | verde (2) | aprovado com ressalvas | sem dado | sem dado |
| 114 | Wiring de render e write | 5/5 | verde (1) | aprovado com ressalvas | sem dado | sem dado |
| 115 | Foundation sem seed | 3/3 | verde (1) | aprovado | sem dado | sem dado |
| 116 | ADR, spec e guia do canônico | 4/4 | verde (2) | aprovado com ressalvas | sem dado | sem dado |

### Leitura para stakeholders

O kernel de contexto por fase está no working tree da branch local: contrato, CLI, skill, ADR 007 e prova mecânica nas dez tasks. O scorecard do repositório ainda para na issue 106, porque não houve commit nem linha em `metrics/entregas.jsonl`. Sete tasks saíram com ressalva e nenhuma virou bloqueante. O fetch Azure deste dia falhou com HTTP 403; o acordo `branch-local` de 2026-10-11 permanece, sem sync fingido.

## O que funcionou bem

- As dez tasks fecharam `done` e o evidence-gate do ship passou em 107–116 (34 critérios, exit 0).
- O drift de contexto veio limpo. A task 116 já tinha atualizado `CLAUDE.md` e derivado `AGENTS.md`. Este ship não editou esses guias.
- O pacote `tests/context_builder` fechou com 37 passed neste ship.
- O contrato de uma fase, um manifesto e um handoff segurou o loop sem agent novo.

## O que melhorar

- O scorecard não enxerga 107–116 enquanto `entregas.jsonl` espera o SHA. A fase 5 chegou ao ship com tasks `done` e zero linhas novas.
- Sete vereditos saíram com ressalva. As notas registram o ajuste; este ship não abriu regressão extra.
- A telemetria vazou para o slug `visao-grafica-fluxo-agentes` e para a pasta solta `context-builder`. O emit fail-soft não impede o path errado.

## Armadilhas encontradas (para o próximo projeto)

- Fetch Azure em 2026-10-11 devolveu HTTP 403. O acordo humano `branch-local` autoriza seguir na branch `feat/context-engineering` sem `--ff-only`. O remoto não foi conferido.
- Working tree suja é a entrega deste SDD. Sem acordo de commit, o ship arquiva a prosa e deixa o SHA para o humano.
- `.claude/projetos/visao-grafica-fluxo-agentes/fluxo/events.jsonl` (espelho `.cursor/` e `live.html`) tem 15 eventos de 2026-10-11 com `task_id` 65, no arquivo de 39 linhas. Não foram revertidos.
- A pasta solta `.claude/projetos/context-builder/fluxo/` guarda telemetria com slug errado (`context-builder`). Não foi apagada.
- O `check_context_drift.py --warn` avisou 26 variáveis de ambiente do host fora do `CLAUDE.md`. Este projeto não as rastreia; ficam fora do sync.
- No emit de `harness-ship`, o append em `events.jsonl` do slug correto passou. O push de `stack.json` avisou filesystem somente leitura e seguiu fail-soft.

## ADRs desta implementação

- [ADR-007](../../../docs/adr/007-kernel-context-builder.md): kernel de contexto por fase SDD, CLI `render|write`, sem LLM e sem fundir com memory-gate.

## Harness — o que aprendemos

- YAML + `config/context_builder/` + skill `context-handoff` + foundation sem seed cobriram o fluxo. Não faltou officer de contexto.
- Drift limpo no ship confirma que a task 116 já tinha sincronizado o guia. O próximo agente lê o kernel que existe.
- O evidence-gate prova o aceite por task. O `/scorecard` prova a entrega commitada. Os dois ficaram desalinhados de propósito até o SHA humano.
- Candidato a endurecer depois, fora deste kernel: o emit deveria recusar slug que não é o projeto SDD ativo, para `task_id` 65 não cair em `visao-grafica-fluxo-agentes` nem nascer a pasta `context-builder/fluxo/`.
