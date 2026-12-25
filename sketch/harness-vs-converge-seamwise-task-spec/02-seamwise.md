# Seamwise

Compilador de decomposição. Uma iniciativa aprovada entra. Saem um `TaskPlan/v1` revisado e uma linhagem presa a digest. Não há materialização de task e não há autoridade de despacho.

Leitura de 16 de outubro de 2026 em `/datalake/workspace/fabiano/bootcamp-dark-factory/app/seamwise/seamwise`. README e `VERSION`: release 0.2.0. Python 3.11+, Git. Task-Spec não é dependência de runtime.

A frase que o README usa como invariante: **Seamwise decompõe. Task-Spec contrata. Converge coordena.**

## Problema que resolve

A pergunta única do produto: como fatiar esta iniciativa nas costuras reais do sistema?

Ele mapeia fronteiras de responsabilidade com evidência, cria uma swimlane dona por costura, desce o trabalho para pernas de capacidade observáveis, prova ordem de dependência e contenção, para para revisão humana explícita, e projeta o resultado num TaskPlan portátil.

## Peças

| Peça | Onde | Papel |
|---|---|---|
| CLI | `src/seamwise/cli.py` | Click. Todo comando em `--json` devolve um `SeamwiseCLIResult/v1` |
| Motor | `src/seamwise/engine/` | `recipe`, `seams`, `planning`, `graph`, `compilation` |
| Estado | `src/seamwise/workspace.py` | `stage_state` e `next_steps_for_state` |
| Schemas | `schemas/` | recipe, seam-map, delivery-plan, review, task-graph, task-lineage, envelope |
| Skills de chat | `skills/` | cinco skills (`seamwise`, `to-seam-map`, `to-task-graph`, `to-delivery-plan`, `to-task-specs`). O chat propõe; não revisa |
| Instalador de skills | `seamwise install codex\|claude\|all` | Projeta skills. Não embute o Task-Spec |

`seamwise capabilities` anuncia `TaskPlan/v1`, `SeamwiseTaskPlanLineage/v1` e os comandos de coordenação. No código de `capabilities_command`, os dois flags saem fixos: `materializes_tasks: false` e `dispatch_authority: false`.

Workspace típico depois do compile:

```text
seamwise/
├── task-plan.json
└── task-plan-lineage.json
```

A linhagem amarra intenção, digest da revisão, digest do TaskPlan, e cada id de unidade à sua costura, swimlane, perna e digest da fonte.

## Fluxo

Comandos, na ordem que o README chama de primeira jornada:

```bash
seamwise init
seamwise recipe schema
seamwise map --source seamwise-recipe.yaml
seamwise plan          # para em DELIVERY_PLAN=NEEDS_REVIEW
seamwise review --accept --reviewer "..." --reason "..."
seamwise compile       # recusa sem recibo de revisão do digest atual
seamwise status
```

`prepare --source` só avança transformações já autorizadas e para na primeira fronteira. Não revisa e não compila por conta própria quando falta o aceite. Se a receita fornecida tiver outro sha256 que a já mapeada, o token é `PREPARE=SOURCE_CHANGED`: workspace limpo para a receita nova. O código não substitui projeção já revisada em silêncio.

`seamwise next` imprime só a próxima ação derivada do estado (`NEXT=READY`), dentro do mesmo envelope.

Códigos de saída lidos no README e em `constants.py`: 0 sucesso ou fronteira pretendida; 2 falta evidência, dono, decisão ou revisão; 3 contrato inválido; 4 conflito de integridade, concorrência ou topologia; 5 runtime do host ausente; 10 falha interna.

## O que garante a ordem

A função `next_steps_for_state` em `workspace.py` é uma escada sobre um snapshot só:

1. se há `issues`, resolver integridade;
2. senão `seamwise init`;
3. senão `seamwise map --source`;
4. senão `seamwise plan`;
5. senão `seamwise review --accept ...`;
6. senão `seamwise compile`;
7. senão entregar os dois JSON ao coordenador.

`compile_graph` em `engine/compilation.py` chama `verify_plan`. Se o plano falta, não está pronto, ou a revisão falta (`plan_missing`, `plan_not_ready`, `review_missing`), o token é bloqueio e os próximos passos apontam `plan` e `review`. O README completa: `compile` recusa cruzar a fronteira sem um recibo de revisão preso ao digest exato do delivery plan. Recibo fica obsoleto quando o plano muda.

O compile escreve TaskPlan e linhagem numa transação com lock. Reexecução produz os mesmos bytes. `status` reconstrói as projeções esperadas a partir das entradas canônicas revisadas; artefato alterado, parcial, extra ou obsoleto falha fechado.

`review` sem `--accept` não grava aceite (`explicit_acceptance_required`). Revisão não corre implícita.

Paths do repositório são canônicos e checados contra traversal, caixa, glob, colisão e escape por symlink. Relatório e pacote de chat explicam estado verificado e não criam autoridade. O Seamwise não recebe credencial nem chave de assinatura do Task-Spec.

## O que o Seamwise não faz

- Não escreve Markdown de Task-Spec, não autoriza despacho, não executa trabalho, não aceita entrega.
- Não importa, não vende, não invoca e não reimplementa o Task-Spec. A checagem manual de interoperabilidade, citada no README, é o humano (ou o Converge) chamar `taskspec plan --manifest seamwise/task-plan.json`. Validar continua sendo autoridade do Task-Spec.
- Na 0.2.0 saíram o Task Pack embutido, o console script `task-spec`, `seamwise tasks ...` e a materialização dentro de `compile`. O README manda instalar o Task-Spec à parte e não restaurar a lógica local de gate.
- As skills de chat não revisam plano e não criam autoridade de Task-Spec.

## Nota de leitura sobre "aposentadoria"

No clone do Task-Spec existe `tools/seamwise-retirement.patch`. O cabeçalho diz que é mudança companheira, não aplicada, e que só deve entrar depois da qualificação do toolkit. O README atual do Seamwise não contém esse aviso. Este estudo trata o Seamwise 0.2.0 como dono vivo da decomposição. O patch é intenção futura no outro repositório, não comportamento deste.
