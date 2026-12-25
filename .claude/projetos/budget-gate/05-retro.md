# Budget Gate — Retrospectiva de Ship

Ship em: 2026-10-12

## Métricas de entrega (via /scorecard)

| Métrica | Valor |
|---|---|
| Tasks entregues | 7 (issues 126–132) |
| Critérios de aceite atendidos | 100% (32/32) |
| Tentativas medianas até gate verde | 2 |
| Veredito do revisor: aprovado / ressalvas / bloqueado | 2 / 5 / 0 no veredito final |
| Intervenções humanas no código | 0 |
| Taxa de autonomia | 7/7 na implementação; merge sem dado |
| Eval | 9/9 em cada linha |
| Custo estimado | sem dado — o campo não foi gravado nestas linhas |

## Scorecard de entrega — 2026-10-11 a 2026-10-12

### Resumo

| Métrica | Valor | Tendência |
|---|---|---|
| Critérios de aceite atendidos | 100% (32/32) | — |
| Change-failure rate | sem dado de merge; nenhuma task reaberta | — |
| Taxa de autonomia | 7/7 sem edição humana no código | — |
| Lead time | tasks em 2026-10-11, commit em 2026-10-12 | — |
| Revisor final: aprovado / ressalva / bloqueado | 2 / 5 / 0 | — |
| Tentativas medianas até o gate verde | 2 | — |
| Eval | 9/9 | — |
| Custo | sem dado | — |

### Por issue

| # | Título | Aceite | Gate (tent.) | Revisor final | Lead time | Autônoma |
|---|---|---|---|---|---|---|
| 126 | Contrato e CLI da sessão | 7/7 | verde (2) | ressalvas, aplicadas | ~1 dia | sim |
| 127 | Ledger do slug e trecho | 4/4 | verde (1) | ressalvas, cobertas | ~1 dia | sim |
| 128 | Hook, eventos e fail open | 6/6 | verde (2) | ressalvas | ~1 dia | sim |
| 129 | Delta de custo e scorecard | 5/5 | verde (2) | ressalvas | ~1 dia | sim |
| 130 | Wiring do SDD e do ship | 3/3 | verde (1) | ressalvas | ~1 dia | sim |
| 131 | Install, hooks e gitignore | 4/4 | verde (2) | aprovado | ~1 dia | sim |
| 132 | Cheatsheet, ADR e guia | 3/3 | verde (1) | aprovado | ~1 dia | sim |

### Leitura para stakeholders

O teto local existe: a sessão corta em 15 prompts ou 90 minutos, o slug em 80 ou 480, e o próximo prompt é recusado quando o ledger estoura. O aviso aos 80% e a falha do hook deixam o trabalho seguir. Não há dólar nem roteamento de modelo.

O risco que ficou é de install: o `stack_map` copia o YAML, e os scripts de hook entram pelo gerador de `hooks.json` e `settings.json`. Um filho pode receber o ponteiro do hook sem o script, se a cópia foundation não listar o arquivo.

`gh` não entrou neste scorecard. O fetch para o Azure DevOps pediu senha e não concluiu. O `origin/master` em cache (`a76911e`) continua ancestral do HEAD. Não houve push.

## O que funcionou bem

- As 17 decisões do grill viraram critérios com teste nomeado antes do código.
- O evidence check das sete tasks ficou verde, inclusive com `evidencias_ref` relativo a `metrics/`.
- O `eval-gate run` continuou 9/9. O judge ficou fail-soft e não travou o fechamento.
- O espelho `.claude` / `.cursor` acompanhou agents, hooks e o projeto do slug.

## O que melhorar

- O revisor bloqueou 128, 129 e 131 no meio do caminho. O bloqueio achou fase de evento, call site do custo e comportamento do hook. Vale transformar esses três em teste na task, antes do primeiro gate.
- A task 128 ainda tem ressalva aberta: YAML inválido do contrato cai na mesma mensagem de store ilegível e não tem teste próprio.
- O judge leu só o diff de arquivos já rastreados, antes do commit, e por isso tratou ADR e tasks novas como ausentes. O parecer de arquivo novo precisa de `git status`, não só de `git diff`.

## Armadilhas encontradas (para o próximo projeto)

- A linha de entrega pede SHA. Sem acordo de commit, o JSONL fica vazio e o ship não tem métrica.
- `evidencias_ref` relativo ao diretório `metrics/` é `../.claude/projetos/{slug}/evidencias/tasks/NN.yaml`. Path absoluto passa no check desta máquina e quebra em outro clone.
- O sandbox devolve filesystem read-only em `.cursor/` e em `fluxo/stack.json`. O emit segue fail-soft. A escrita do espelho pede permissão fora do sandbox.
- Fetch no Azure DevOps sem device de senha não prova que o remoto está parado.

## ADRs desta implementação

- [ADR-009](../../../docs/adr/009-kernel-budget-gate.md): contador local de turns e minutos, sem billing e sem model routing.

## Harness — o que aprendemos

- O plano de harness acertou: nenhum agent novo, CLI só leitura, hook fail open, ortogonal a `/validar`, evidence-gate, eval-gate e agent-policies.
- Faltou no plano deixar explícito que os scripts de hook também são `kind: copy` no `stack_map`, não só o YAML.
- Drift do `/sync-context` neste fechamento: nenhum. O guia já descrevia o kernel no commit `e6c0bf1`. A nota do detector sobre variáveis de ambiente continua de fora, porque este repositório não as rastreia no `CLAUDE.md`.
- Nenhum invariante de SI foi quase violado. Ledger e evento seguem sem texto de prompt.

## Git

- Commit do kernel: `e6c0bf1` — `feat(budget-gate): limitar a sessão local por turns e minutos`
- Branch: `feat/budget-gate`
- Sem push. `.claude/projetos/alpha/` ficou de fora dos dois commits.
