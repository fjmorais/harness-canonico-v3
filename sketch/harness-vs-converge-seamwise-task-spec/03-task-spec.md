# Task-Spec

Contrato atômico entre autorização e aceite. O harness de código ainda escreve o código. O Task-Spec registra quem autorizou o quê, o que rodou e qual evidência existe.

Leitura de 16 de outubro de 2026 em `/datalake/workspace/fabiano/bootcamp-dark-factory/app/task-spec/task-spec-task-mesh`.

O README desse clone se descreve como candidato **3.10.0** (Latest no GitHub citado ali: `v3.10.0-rc.1`, ainda não qualificado). A release qualificada citada é **v3.9.0**. O Converge 0.2.0, lido à parte, pina Task-Spec **3.8.0** e diz que 3.9.x não é suportado. Os dois números são fatos de dois READMEs. Não os achate.

## Problema que resolve

Agente de código erra o "pronto", o "pode mexer" e o "quem disse sim". Transcrição de chat não é contrato. Teste verde não é autorização. Branch mergeado não é prova de que a capacidade pedida existe.

Cada unidade ganha um contrato durável: o resultado, os paths em que pode escrever, a evidência que conta como feito, o orçamento de execução, e um selo criptográfico preso àquela revisão. Byte alterado é revisão nova (`hmac-sha256-v3` sobre `TaskRevision/v1`).

## Peças

Números que o README atribui ao candidato 3.10.0, com fonte no próprio texto:

| Medida | Valor citado | Onde o README aponta |
|---|---|---|
| Comandos | 43 no topo, 76 com subcomandos | `src/cli/commands.json` |
| Contratos de máquina | 58 schemas JSON | `spec/schemas/` |
| Estratégias de execução | 5 receitas pinadas | `taskspec recipe list` |
| Adaptadores TaskMesh | Codex, Claude Code, Grok Build, OMP | `harness/mesh-adapters/` |
| Formato de autoria | v3 é o default; v1–v4 são legíveis; v4 é opt-in | `spec/task-spec-v3.md` |

TaskMesh é o plano de controle local e opcional: agenda, leases com fencing, worktrees, tentativas, reparo limitado, recuperação. Só corre folha que já tem selo válido. Não alarga o escopo do selo.

Há skill de chat para Codex, Kimi, Claude, Grok e Cursor (`.cursor/skills/task-spec/` no README). O Converge, no README dele, não espelha essa skill.

## Fluxo

Dois caminhos, um contrato. Iniciativa quando o resultado cruza donos. Autoria direta quando a mudança pequena já está entendida (`taskspec new ...`).

Caminho de iniciativa, como o README e `docs/guides/toolkit/decomposition.md` descrevem no candidato 3.10:

```bash
taskspec init
taskspec setup signing
taskspec decompose init <id> --intent-file intent.md
taskspec decompose prepare <id> --recipe recipe.yaml   # valida e projeta; não aprova
taskspec decompose review <id> --accept --reviewer ... --reason ...
taskspec decompose compile <id>                        # TaskPlan + linhagem; não sela execução
taskspec plan --manifest tasks/.plans/<id>/task-plan.json
taskspec batch --plan ...                              # folhas ainda sem selo
taskspec validate / dod / author-doctor
taskspec gate --stamp tasks/T-....md                   # único carimbo de signed_off
taskspec mesh run --initiative <id> --execute
taskspec mesh accept                                   # supervisor
```

Estágios e quem decide, tabela do README:

| Estágio | Quem decide | Artefato | Superfície |
|---|---|---|---|
| Intenção | Humano, com a skill | `intent.md`, digests, decisões abertas | `decompose init` |
| Decomposição | Revisor humano | review assinado, TaskPlan, `TaskPlanLineage/v1` | `prepare`, `review`, `compile` |
| Contrato atômico | Autorizador humano | selo `hmac-sha256-v3` | `validate`, `dod`, `author-doctor`, `gate --stamp` |
| Execução | TaskMesh, dentro do orçamento assinado | tentativas, leases, evidência de round | `mesh run`, `status`, `resume` |
| Aceite | Supervisor | `AcceptanceRecord/v1` | `mesh accept`, `accept --stamp` |
| Prova e release | Humano, no CI/CD que ele já tem | lacunas de capability proof | `status --initiative`, `graph --view capabilities` |

`validate` não é o gate. O runbook `docs/runbooks/first-spec-walkthrough.md` diz que `signed_off` continua `false` depois do validate. `signed_off: true` escrito à mão, sem `signed_off_by` / `signed_off_at`, é rejeitado. O carimbo sai de `safe-to-delegate.sh --stamp` / `taskspec gate --stamp`.

No mesh, selo obsoleto, escape de escopo ou enforcement indisponível param. Duas rodadas sem progresso, ou orçamento esgotado, estacionam. Evals que passam esperam supervisor. Receita é resolvida antes do selo, para um update posterior da biblioteca não mudar o trabalho já autorizado.

O demo (`taskspec demo`) exercita plano, selo, handoff, eval e aceite num repositório descartável. Tokens citados: `PLAN=VALID`, `DOD=COMPLETE`, `VERDICT=DELEGATE TIER=1`, `HANDOFF=TaskHandoff/v3`, `EVAL=PASS`, `ACCEPTED=1`.

## O que garante a ordem

- **Revisão antes de compilar, compilação antes de materializar, selo antes de executar.** `prepare` não aprova. `compile` e `batch` não selam. `mesh run` só entra em folha com selo válido e dependências prontas.
- **Selo preso à revisão exata.** Mudou um byte, a autorização anterior não cobre.
- **Decisões humanas separadas:** aprovar o plano, autorizar a task, aceitar como supervisor, fazer deploy. Reparo rotineiro dentro da receita autorizada não pede decisão nova. Ação de tool negada para na fronteira reportada.
- **Objeção `OPEN` é resultado válido.** O guia de decomposição manda não marcar objeção como aceita só para o prepare passar.
- **Mudança relevante de receita, dependência, prova ou fonte exige autorização de novo.** Folha não relacionada conserva o snapshot anterior (`decompose impact`).

Formatos v3 de task carregam outcome, paths graváveis, dependências, evals e orçamento. O gate roda os evals para provar que executam; eval vermelho em trabalho ainda não construído é esperado.

## O que o Task-Spec não faz

- Não é agente de código, serviço hospedado, nem bot de merge. Não faz merge e não faz push. Não alarga o escopo de uma task selada. Não afirma verdade semântica do produto.
- Não substitui o CI/CD de release. A prova de capacidade e a decisão de release ficam com quem opera o pipeline existente.
- No README, decomposição nativa e receitas do candidato 3.10 são opt-in enquanto a qualificação de harness e o piloto comparativo não fecham. A v3.9.0 publicada, no mesmo README, não traz decomposição nativa nem receitas.
- Trabalho pequeno pode nascer direto numa task atômica. Design, teste e deploy grudam no trabalho que lhes diz respeito; não viram swimlanes obrigatórias.

## Sobreposição com o Seamwise, sem colapsar os dois

O candidato 3.10 ganhou `taskspec decompose` com o mesmo vocabulário: costura, swimlane, perna, review, compile, TaskPlan. Isso é capacidade parecida com a do Seamwise 0.2.0.

O Converge 0.2.0 continua tratando decomposição como motor externo (Seamwise) e pina Task-Spec 3.8.0, anterior a essa decomposição nativa. O Seamwise 0.2.0 continua declarando `materializes_tasks: false`. O patch `tools/seamwise-retirement.patch` neste clone está explícito como não aplicado.

Lição para o estudo: ter os dois comandos no disco não significa que a autoridade já foi unificada. Quem coordena (Converge) ainda exige motores separados e um selo que nenhum recibo de compose pode forjar.
