# Harness canônico v2 e o trio Converge, Seamwise, Task-Spec

Material de estudo. A leitura deve bastar para entender o que cada framework é, o que um tem e o outro não tem, e como o harness canônico v2 poderia ficar com a mesma característica do trio sem virar um único binário de produto.

Data da leitura: 16 de outubro de 2026. Branch de trabalho já aberta pelo humano: `feat/harness-master-class`. Este sketch não abre SDD.

## Por que a pasta se chama assim

O nome pedido na conversa era `harness-canonicoVSconverge+seamwise+task-spec`. Ele mistura maiúsculas e o sinal `+`, que quebra kebab-case e fica ruim em path. A pasta ficou `harness-vs-converge-seamwise-task-spec`: minúsculas, hífens, os quatro nomes na ordem da leitura, sem operador no meio.

## Mapa de leitura

| Tempo | Arquivos | O que você sai sabendo |
|---|---|---|
| 10–15 min | Este README, depois [05-comparacao.md](05-comparacao.md) e [06-como-aproximar.md](06-como-aproximar.md) | A recomendação e a matriz |
| Leitura completa (técnica) | [01](01-converge.md) → [02](02-seamwise.md) → [03](03-task-spec.md) → [04](04-harness-canonico-v2.md) → 05 → 06 | Cada peça sozinha, depois o contraste |
| Leitura conceitual (HTML) | [html-leitura/index.html](html-leitura/index.html) — sessões 01 a 06 | Conceito e relações, pouco técnico; ~15–25 min por sessão com pausa e checagem |

Os guias HTML foram gerados com a skill `make-slide-bootcamp-style` a partir de `roteiros-leitura/`. Detalhes em [html-leitura/README.md](html-leitura/README.md).

Cada arquivo de conceito se lê sozinho. A comparação assume que você aceita o resumo; se um fato parecer forte demais, volte ao arquivo da peça e ao path citado.

Tom de referência (não copiado): `sketch/harness-evolution/README.md` e `sketch/harness-master-class/README.md`. Aqueles sketches medem anéis do próprio canônico. Este mede quatro árvores diferentes.

Os guias HTML em `html-leitura/` seguem a **mesma abordagem pedagógica** da master class: conceito → caso → **mapa no disco** + exemplos reais de comando e artefato. **Fio narrativo (sessões 1–3):** `iniciativa-antifraude-tempo-real` (stream + features + gRPC + audit LGPD) — Converge (lane FULL, `cvg/`), Seamwise (TaskPlan / swimlanes), Task-Spec (folha `T-DAPI-003`). Referência: `roteiros-leitura/_caso-estudo-antifraude.md`. Sessões 04 e 07 concentram o canônico.

## O que o sketch responde

1. O que significa Converge, Seamwise e Task-Spec, um de cada vez.
2. O que o harness canônico v2 é hoje: framework de agents, skills, KBs e rules, propagado por `/install-harness`, com gates locais.
3. Como aproximar o canônico da característica do trio: autoridade única por decisão, sequência derivada de evidência, revisão humana antes da máquina.

Duas perguntas fechadas neste material, com recomendação no arquivo 06:

- Juntar os três papéis no canônico: um instalador apenas seria melhor?
- Se o canônico for adaptado, como garantir que cada etapa siga na ordem correta?

## Onde o código foi lido

Os paths que o pedido citou são pais. O repositório git de cada produto está um nível abaixo. Linux distingue maiúsculas; os clones responderam em `/datalake/...` (minúsculo).

| Peça | Path lido |
|---|---|
| Harness canônico v2 | `/DATALAKE/workspace/fabiano/agent-harness-canonico-v2` |
| Converge 0.2.0 | `/datalake/workspace/fabiano/bootcamp-dark-factory/app/converge/converge` |
| Seamwise 0.2.0 | `/datalake/workspace/fabiano/bootcamp-dark-factory/app/seamwise/seamwise` |
| Task-Spec (clone local: candidato 3.10.0) | `/datalake/workspace/fabiano/bootcamp-dark-factory/app/task-spec/task-spec-task-mesh` |

Fato de versão, para não misturar árvores: o README do Converge pina Task-Spec **3.8.0** e declara que 3.9.x não é suportado. O clone local do Task-Spec descreve a si mesmo como candidato **3.10.0**, com decomposição nativa opt-in. A comparação usa os dois fatos. Não trata o pin e o clone como a mesma release.

## Resposta humana do brainstorm

Declaração em 2026-10-16, depois deste sketch.

- SI: **a)** dados abertos, sintéticos ou públicos.
- Tipo: **e)** outro — plano de estudos para comparação de framework.

O SDD da fase 0 está em `.claude/projetos/plano-estudo-frameworks/` (espelho em `.cursor/projetos/plano-estudo-frameworks/`). Gates de pipeline, Medallion e AI-DEV-KIT não entram: a ideia não descreve pipeline.

Em 2026-10-16 o grill foi interrompido a pedido humano. O entregável é este sketch. A resposta que apontava um condutor no canônico foi revogada. Sem implementação.

## O que este sketch não faz

Não copia código de produto para dentro do canônico. Não edita `sketch/harness-evolution/` nem `sketch/harness-master-class/`. Não faz commit, push, stash, reset ou clean. Não reescreve `CLAUDE.md` nem `AGENTS.md`. Não afirma que o remoto deste repositório está protegido.
