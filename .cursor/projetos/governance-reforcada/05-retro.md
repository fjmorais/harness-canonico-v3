# Governance Reforçada — Retrospectiva de Ship

Ship em: 2026-10-12

## Métricas de entrega (via /scorecard)

| Métrica | Valor |
|---|---|
| Tasks entregues | 7 (issues 133–139) |
| Critérios de aceite atendidos | 100% (33/33) |
| Tentativas medianas até gate verde | 1 nas tasks 133, 134, 135 e 137; 136, 138 e 139 sem dado |
| Veredito do revisor: aprovado / ressalvas / bloqueado | 3 / 1 / 0 entre as quatro tasks com nota; 136, 138 e 139 sem dado |
| Intervenções humanas | 0 registradas nas notas; merge sem dado |
| Taxa de autonomia | 7/7 sem edição humana anotada no código; merge sem dado |

## Scorecard de entrega — 2026-10-12

Fonte: `metrics/entregas.jsonl` (linhas 133–139), notas das tasks e `git log origin/master..HEAD`. `gh` não está instalado neste ambiente. Não houve push.

### Resumo (agregado)

| Métrica | Valor | Tendência |
|---|---|---|
| Critérios de aceite atendidos | 100% (33/33) | — |
| Change-failure rate | sem dado de merge; nenhuma task reaberta no índice local | — |
| Taxa de autonomia | 7/7 sem edição humana anotada; merge sem dado | — |
| Lead time mediano | mesmo dia (2026-10-12); lead time de pull request sem dado | — |
| Revisor: aprovado / ressalva / bloqueado | 3 / 1 / 0; três tasks sem dado | — |
| Tentativas medianas até o gate verde | 1 (quatro tasks); três sem dado | — |
| Eval | sem dado | — |
| Custo | sem dado | — |
| run_id | sem dado | — |

### Por issue

| # | Título | Aceite | Gate (tent.) | Revisor | Lead time | Autônoma |
|---|---|---|---|---|---|---|
| 133 | Severidade pr no push do tronco | 6/6 | verde (1) | aprovado com ressalvas (3, aplicadas no mesmo diff) | mesmo dia | sim |
| 134 | Famílias Airflow e Unity Catalog | 6/6 | verde (1) | aprovado | mesmo dia | sim |
| 135 | Lista estática do generate | 4/4 | verde (1) | aprovado | mesmo dia | sim |
| 136 | Skill pii-scan | 6/6 | verde (sem dado) | sem dado | mesmo dia | sim |
| 137 | Policy block e run_id | 4/4 | verde (1) | aprovado | mesmo dia | sim |
| 138 | Install e seed KEEP | 3/3 | verde (sem dado) | sem dado | mesmo dia | sim |
| 139 | Playbook, docs e ADR | 4/4 | verde (sem dado) | sem dado | mesmo dia | sim |

### Leitura para stakeholders

O freio local ganhou a severidade `pr`: push cujo texto cita `main` ou `master` bloqueia na sessão e pede pull request. A variável que libera o `deny` antigo não libera `pr`. Airflow com marca de produção e escrita em catálogo terminado em `_prod` entram no mesmo grupo. `DROP`, `TRUNCATE` e overwrite com a marca continuam em `deny`.

O playbook descreve o que um humano liga no Azure DevOps e no GitHub. Este ship não aplicou policy no portal e não afirma que o remote deste repositório está protegido.

O buraco de medição está nas tasks 136, 138 e 139: o evidence-gate fechou verde, e as notas não guardam tentativa de gate nem veredito do revisor. O `gh` não entrou no cálculo.

## O que funcionou bem

- As sete tasks saíram com critérios marcados e com evidence-gate verde (133: 6, 134: 6, 135: 4, 136: 6, 137: 4, 138: 3, 139: 4).
- A task 133 registrou a 1ª tentativa verde e o veredito com três ressalvas, aplicadas no mesmo diff antes do commit `07dab9b`.
- O ADR 010 já estava no índice, com os WON'T e com a frase de que o remote deste repositório não está declarado como protegido.
- A branch permaneceu `feat/governance-reforcada`, um commit à frente de `origin/master`, com fast-forward possível.

## O que melhorar

- As linhas de `metrics/entregas.jsonl` só nasceram no ship, porque o commit de implementação esperou acordo humano.
- O orçamento da sessão estourou em minutos durante a task 136. O fechamento de 136, 138 e 139 não deixou veredito nem contagem de tentativas nas notas.
- O detector automático de drift olha stack e variáveis de ambiente. Ele disse “em sync” enquanto o `CLAUDE.md` ainda descrevia só `deny` e `ask` e contava 25 skills.

## Armadilhas encontradas (para o próximo projeto)

- `evidencias_ref` é resolvido a partir de `metrics/`. O path que o check aceita é `../.claude/projetos/{slug}/evidencias/tasks/NN.yaml`.
- `origin/HEAD` não é symbolic ref. O tronco deste clone é `master`.
- `gh` ausente neste ambiente. Sem push, lead time de pull request fica sem dado.
- O sandbox devolveu filesystem read-only ao gravar `fluxo/stack.json`. O emit do evento seguiu fail-soft.
- `.claude/projetos/alpha/` está untracked e fora deste fluxo. Não entra no commit de ship.

## ADRs desta implementação

- [ADR-010](../../../docs/adr/010-governance-reforcada.md): severidade `pr`, famílias `airflow` e `databricks-uc`, skill `pii-scan`, playbook sem API, três estados da §1.3.

## Harness — o que aprendemos

- O plano acertou o que ficou de fora: tag `prod-*`, API de portal, pipeline obrigatório, code owners e agent “policy officer”.
- A rule de segurança, a cheatsheet e o playbook já nomeavam os três estados. O `CLAUDE.md` e o `CONTEXT.md` não. O sync de fechamento teve de escrever isso à mão.
- O inventário passou de 25 para 26 skills porque `pii-scan` entrou nos dois runtimes.
- Drift do detector automático: nenhum item de stack. Drift de prosa corrigido neste ship: severidade `pr`, famílias `airflow` e `databricks-uc`, skill `pii-scan`, playbook, três estados e a contagem 26.
