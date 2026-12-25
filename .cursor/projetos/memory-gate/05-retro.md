# Memory Gate — Retrospectiva de Ship

Ship em: 2026-10-11

## Métricas de entrega (via /scorecard)

Período: 2026-10-11. Fonte de sessão: `metrics/entregas.jsonl` issues 99–106, commit `93f48bc`. `gh` não está instalado. Não há commits `feat(#N)` por task: as oito tasks fecharam no mesmo commit, depois do acordo de commit no ship.

| Métrica | Valor |
|---|---|
| Tasks entregues | 8 |
| Critérios de aceite atendidos | 100% (24/24) |
| Tentativas medianas até gate verde | 1 |
| Veredito do revisor: aprovado / ressalvas / bloqueado | 4 / 4 / 0 |
| Intervenções humanas | 0 mid-task |
| Taxa de autonomia | 100% (8/8) |
| Change-failure | sem dado no GitHub; nenhuma task local reaberta |
| Lead time | sem dado de issue tracker; tasks locais abertas e fechadas em 2026-10-11 |

### Por issue

| # | Título | Aceite | Gate (tent.) | Revisor | Lead time | Autônoma |
|---|---|---|---|---|---|---|
| 99 | Contrato YAML e loader | 3/3 | verde (1) | aprovado | sem dado | sim |
| 100 | CLI append grava o episódio | 3/3 | verde (1) | aprovado com ressalvas | sem dado | sim |
| 101 | Extract grava lição e bloco semântico | 3/3 | verde (1) | aprovado | sem dado | sim |
| 102 | Prefetch filtra o slug | 3/3 | verde (1) | aprovado com ressalvas | sem dado | sim |
| 103 | Teto do episódio com corte de cauda | 2/2 | verde (1) | aprovado com ressalvas | sem dado | sim |
| 104 | Seed KEEP na foundation | 3/3 | verde (1) | aprovado | sem dado | sim |
| 105 | Wiring de build e ship | 4/4 | verde (1) | aprovado com ressalvas | sem dado | sim |
| 106 | ADR, cheatsheet e guia do canônico | 3/3 | verde (1) | aprovado | sem dado | sim |

### Leitura para stakeholders

O kernel de memória está no canônico, com prova mecânica nas oito tasks. O risco que ficou são as quatro ressalvas do revisor: quebra de linha no append, prefetch com contrato inválido, linha maior que o teto e aspas no snippet do extract. A próxima sprint pode tratá-las como regressão, sem misturar com o loop de contexto.

## O que funcionou bem

- O grill fechou oito decisões antes de qualquer código. O build não reabriu o contrato.
- Cada fatia já nascia com o teste nomeado. O pacote fechou com 24 testes verdes.
- A revalidação do evidence-gate no ship passou nas oito tasks, inclusive o vínculo com `entregas.jsonl`.
- O drift de contexto, depois do build, veio limpo. O guia do canônico já descrevia o kernel.

## O que melhorar

- O scorecard só ficou calculável depois do commit. A fase 5 tinha tasks `done` sem linha em `entregas.jsonl`.
- Quatro tasks saíram com ressalva. Nenhuma virou teste de regressão neste ship.
- O fetch Azure falhou no início. A branch local não foi conferida contra o remoto.

## Armadilhas encontradas (para o próximo projeto)

- Não arquivar o fluxo sem `evidencias_ref` resolvível a partir de `metrics/`. O check junta o path com o diretório de `entregas.jsonl`.
- Evoluir o canônico não é projeto-filho. O rebind de contexto não se aplica, e um harness novo por cima do `.claude/` do framework seria o erro.
- O snippet de extract com aspas duplas quebra se o bullet tiver `"`. O `|| true` esconde essa falha.
- `stack.json` da telemetria pode falhar com filesystem somente leitura. O emit do evento segue. A pilha causal não.

## ADRs desta implementação

- [ADR-006](../../../docs/adr/006-kernel-memory-gate.md): kernel de memória episódica e semântica, um contrato, sem embeddings e sem Dev Loop.

## Harness — o que aprendemos

- O formato YAML + `config/` + CLI + seed KEEP + foundation segurou o loop inteiro. Não faltou agent novo.
- O ship precisa do SHA para a entrega. Acordo de commit no fim do fluxo atrasa o scorecard, e isso é o contrato de git, não um defeito do kernel.
- Drift automático não viu as 26 variáveis de ambiente do host. O projeto não as rastreia no `CLAUDE.md`. Ficam fora do sync.
- Candidato a endurecer depois, fora deste kernel: o extract do ship não deve depender de aspas no texto livre.
