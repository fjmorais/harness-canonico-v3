# Tool Registry — Retrospectiva de Ship

Ship em: 2026-10-13

## Métricas de entrega (via /scorecard)

| Métrica | Valor |
|---|---|
| Tasks entregues | 8 (issues 140–147) |
| Critérios de aceite atendidos | 100% (30/30) |
| Tentativas medianas até gate verde | 1 |
| Veredito do revisor: aprovado / ressalvas / bloqueado | 5 / 3 / 0 |
| Intervenções humanas | 0 |
| Taxa de autonomia | 100% (8/8) sem edição humana no código; merge sem dado |
| Eval | 9/9 em cada linha |
| Custo estimado | 12 turns e 100 minutes na issue 140; 0/0 nas issues 141–147 |
| run_id | sem dado |

## Scorecard de entrega — 2026-10-13

Fonte: `metrics/entregas.jsonl` (issues 140–147) e `git log 78b5aa7..HEAD`. `gh` não está instalado neste ambiente. Não houve push. O commit de ship ainda não existe.

### Resumo (agregado)

| Métrica | Valor | Tendência |
|---|---|---|
| Critérios de aceite atendidos | 100% (30/30) | — |
| Change-failure rate | sem dado de merge; nenhuma task 140–147 reaberta no índice local | — |
| Taxa de autonomia | 100% (8/8) sem edição humana no código; merge sem dado | — |
| Lead time mediano | mesmo dia (2026-10-13); lead time de pull request sem dado | — |
| Revisor: aprovado / ressalva / bloqueado | 5 / 3 / 0 | — |
| Tentativas medianas até o gate verde | 1 | — |
| Eval | 9/9 | — |
| Custo | 12 turns / 100 minutes (140); 0/0 (141–147) | — |
| run_id | sem dado | — |

### Por issue

| # | Título | Aceite | Gate (tent.) | Revisor | Eval | Custo | Autônoma |
|---|---|---|---|---|---|---|---|
| 140 | Contrato e dispatch de leitura | 3/3 | verde (1) | aprovado | 9/9 | 12 turns / 100 min | sim |
| 141 | Recusa de nome e de mount | 3/3 | verde (1) | aprovado | 9/9 | 0/0 | sim |
| 142 | Recusa de argumentos | 3/3 | verde (1) | aprovado | 9/9 | 0/0 | sim |
| 143 | Escalação de escrita | 3/3 | verde (1) | aprovado | 9/9 | 0/0 | sim |
| 144 | Teto de bytes dos argumentos | 3/3 | verde (1) | aprovado com ressalvas | 9/9 | 0/0 | sim |
| 145 | Retryable só com arquivo que existe | 4/4 | verde (1) | aprovado com ressalvas | 9/9 | 0/0 | sim |
| 146 | Uma recusa por chamada | 4/4 | verde (1) | aprovado com ressalvas | 9/9 | 0/0 | sim |
| 147 | Install, cheatsheet e ADR | 7/7 | verde (1) | aprovado | 9/9 | 0/0 | sim |

`run_id` ausente nas oito linhas. Lead time de cada issue: registro e commits no mesmo dia; pull request sem dado.

### Leitura para stakeholders

O dispatcher local valida a chamada e devolve um JSON estável, sem invocar a tool e sem abrir rede. As oito tasks fecharam no primeiro gate, com aceite 30/30 e evidence-gate revalidado no ship.

O risco que ficou está no teste do teto: argv acima de `MAX_ARG_STRLEN` não cabe em subprocess, então as tasks 144 e 146 exercem o teto por `main`. A task 145 trata o `OSError` de arquivo existente como diretório no lugar do manifesto.

`gh` não entrou neste scorecard. O fetch deste turno foi dispensado (sem TTY); o humano já tinha feito fetch com exit 0 em 2026-10-13. HEAD está em `779cab3`, à frente de `78b5aa7`. Não houve push. O commit de ship ainda depende de acordo.

## O que funcionou bem

- O kernel ficou ortogonal: contrato em `tool-registry.yaml`, CLI `dispatch` sem invocar a tool, `.mcp.json` always-on, sem agent “tool officer”.
- As oito tasks saíram `done` com `evidencias_ref` no manifesto e o `revalidate_tasks_for_ship` verde (`ok=True`, sem erros).
- O `eval` permaneceu 9/9 em cada linha. O gate verde saiu na primeira tentativa (mediana 1). Nenhuma intervenção humana nas oito issues.
- O `/sync-context` no fechamento não achou drift do kernel. `CLAUDE.md`, `CONTEXT.md` e `AGENTS.md` ficaram como estavam.

## O que melhorar

- Ressalva da 144: o teto de 2097152 bytes é exercido por `main`, porque o SO recusa um único argv acima de `MAX_ARG_STRLEN`. O número mora em `config/tool_registry/refusal.py`.
- Ressalva da 145: contrato ausente e contrato com `$ref` passam por `main` com o caminho default substituído no teste. O `OSError` do arquivo que existe é um diretório (`IsADirectoryError`).
- Ressalva da 146: o caso do teto contra o parse também usa `main`; os outros três casos usam subprocess.
- Judges de grill e de PRD foram pulados (sem `01b-judge.md` e sem `02b-judge.md`).

## Armadilhas encontradas (para o próximo projeto)

- Payload no teto de 2 MiB não cabe como argumento de subprocess. O teste do teto precisa chamar a função, senão o SO recusa antes do kernel.
- `evidencias_ref` relativo a `metrics/` é `../.claude/projetos/{slug}/evidencias/tasks/NN.yaml`.
- O sandbox devolve filesystem read-only em `fluxo/stack.json`. O emit segue fail-soft. A escrita do espelho `.cursor` pede permissão fora do sandbox.
- Working tree de outros slugs (`alpha`, `visao-grafica-fluxo-agentes`) não entra neste ship.
- Sem acordo explícito, o commit `chore: ship tool-registry` não existe. A métrica deste fechamento para no commit `779cab3`.

## ADRs desta implementação

- [ADR-011](../../../docs/adr/011-kernel-tool-registry.md): dispatcher local que valida a chamada e devolve JSON, sem invocar a tool e sem fundir com Context Builder, evidence-gate ou agent-policies.

## Harness — o que aprendemos

- O plano acertou o recorte: um kernel, install foundation que copia o YAML sem seed, ADR 007 intacto (a lista de tools não bloqueia o IDE).
- Drift do `/sync-context` neste fechamento: nenhum. O detector anotou 26 variáveis de ambiente fora do `CLAUDE.md` (este repositório não as rastreia) e 2 commits desde a última alteração do guia (`2c93f48` e `779cab3`). Nada disso pediu edição.
- Nenhum invariante de SI foi quase violado. O stdout de erro não ecoa argumento nem connection string. Sem tag `prod-*`.

## Git

- Branch: `feat/tool-registry`
- Base: `78b5aa7`
- Commit do kernel: `2c93f48` — `feat(tool-registry): validar chamada de tool sem invocar a tool`
- Commit das entregas: `779cab3` — `chore(tool-registry): registra entregas 140-147`
- Commit de ship: ainda não existe. Sem push. Sem PR.
