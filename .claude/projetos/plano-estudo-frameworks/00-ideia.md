# Plano de estudos para comparação de framework

## Ideia

Eu quero fazer um sketch que contenha um material de estudo que por meio da leitura possa fazer eu entender o que significa o framework converge, seamwise e o task-spec e ainda um material de estudo que ajude a eu entender o meu harness canonico v2 e por fim, como que eu faco para deixar o meu harness canonico v2 com a mesma característica do modelo de converge + seamwise + task-spec.

Itens como como é cada um o que tem em um e nao tem no outro e como que eu faco para deixar o meu harness canonico v2 igual ou muito proximo ao converge + seamwise + task-spec.

Segue local do repositrio do harness canonico: /DATALAKE/workspace/fabiano/agent-harness-canonico-v2

Segue o local do converge: /datalake/workspace/fabiano/bootcamp-dark-factory/app/converge

Segue o local do seamwise: /datalake/workspace/fabiano/bootcamp-dark-factory/app/seamwise

Segue o local do task-spec: /datalake/workspace/fabiano/bootcamp-dark-factory/app/task-spec

O converge+semwise+taskspec eles sao separados.

Para o harnesse canonico v2 juntar tudo isso, e um instalador apenas seria melhor?

Como garantir que cada etapa seja seguida na ordem correta, em caso de do harnesse canonico v2 seja adaptado?

O sketch deve ser salvo em: /DATALAKE/workspace/fabiano/agent-harness-canonico-v2/sketch e criar uma subpasta. A pasta gravada foi `sketch/harness-vs-converge-seamwise-task-spec/` (kebab-case, no lugar do nome com maiúsculas e `+`).

## Alvo

Material de estudo e, se o fluxo seguir, um plano para aproximar o harness canônico v2 da característica do trio. O workspace é o próprio canônico. CONTEXT_REBIND não se aplica. `CLAUDE.md` e `AGENTS.md` não foram reescritos neste turno.

O sketch de leitura já está no disco, em sete arquivos (`README.md` e `01` a `06`). Este `00-ideia.md` não substitui essa leitura. A recomendação registrada lá, ainda sem implementação: um instalador só para propagar o método (`/install-harness`); papéis separados para decidir (Seamwise decompõe, Task-Spec sela, Converge coordena). A ordem próxima do trio seria um condutor que recusa a fase seguinte quando a evidência anterior não está no disco.

## SI Assessment

Nível: a — Não; apenas dados abertos, sintéticos ou públicos.

Declaração humana em 2026-10-16.

Implicações:
- Harness mínimo de SI já presente em `rules/seguranca.md`.
- Sem `[AVISO_LGPD]`.
- Sem deny list extra de escrita em produção por causa deste nível.
- Sem `rules/pii.md` novo neste SDD.

## Tipo de Projeto

e — Outro: plano de estudos para comparação de framework.

Stack prevista: leitura comparada de Converge 0.2.0, Seamwise 0.2.0, Task-Spec (clone local candidato 3.10.0; o Converge pina 3.8.0) e do harness canônico v2. Entregável desta fase: sketch em `sketch/harness-vs-converge-seamwise-task-spec/`. Sem aplicação, sem pipeline, sem Databricks.

Gates de pipeline, Medallion e AI-DEV-KIT não se aplicam: a ideia não descreve pipeline, medallion, bronze, silver, gold, ingestão, DLT nem Spark.

## Git

- Branch: `feat/harness-master-class` (já aberta; não é tronco). O nome sugerido para um SDD isolado seria `feat/plano-estudo-frameworks`. Não abri outra branch neste turno.
- HEAD: `ecc595b` (`ecc595b40194259e123b825b2f53cdcbc4ccff62`).
- Fetch: `git fetch origin` com rede irrestrita concluiu sem erro de fetch em 2026-10-16. `refs/remotes/origin/HEAD` não existe neste clone. O tronco local encontrado é `master`.
- Upstream: a branch atual não tem upstream.
- Working tree já suja antes deste arquivo: `sketch/harness-master-class/` (untracked), `sketch/harness-vs-converge-seamwise-task-spec/` (untracked) e `.harness/memory/sessions.jsonl` (modificado pelo extract pedido). Nada disso foi commitado, guardado em stash ou descartado.
- Tronco: nunca commitar SDD direto no `master`/`main`.

## Próximos passos

1. O material de estudo está em `sketch/harness-vs-converge-seamwise-task-spec/`. A leitura fecha o pedido.
2. Grill interrompido em 2026-10-16 a pedido humano: só estudo, sem implementação. A resposta intermediária que pedia um condutor no canônico foi revogada.
3. Sem `harness-define`, sem PRD de kernel e sem build.
