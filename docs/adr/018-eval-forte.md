# ADR 018 — Eval Gate: prova fresca no fechamento e waiver completo

- **Status:** Aceita
- **Data:** 2026-10-15
- **Decisores:** mantenedores do Agent Harness Canônico

## Contexto

O anel de avaliação estava parcial. A prova existia, mas o fechamento não a executava. Um resultado antigo podia ser aceito. Uma falha seguia com um “continuar” simples. Mudar a resposta esperada não pedia registro humano.

O juiz de outro modelo fica de fora. Não há como escolher um segundo modelo nesta etapa. O `eval-judge` continua consultivo e não trava o fechamento.

## Decisão

1. O `harness-ship` executa `python -m config.eval_gate run` e depois `ship-gate`.
2. O `last-run` guarda o exit, a contagem e três hashes: código, contrato e suíte. Hash diferente bloqueia como resultado antigo.
3. Prova ausente, antiga, vazia ou divergente bloqueia. Ausente e antiga não aceitam waiver.
4. Waiver de falha ou de mudança sem caso novo exige motivo, responsável e referência, amarrados aos mesmos três hashes. A saída da CLI não repete esses textos.
5. Mudar `expect`, asserções ou `surface` exige o registro em `tests/eval_golden/expect-approvals.json`, com os mesmos três campos. Essa mudança não se cobre com waiver.
6. Mudança em path de `watched` no `eval-gate.yaml` exige um `case.yaml` novo ou waiver `nao_aplicavel`.
7. O veredito do `eval-judge` não bloqueia. Não há alvo `make test`. O `evidence-gate check` não exige o campo. O `collect` não executa o eval.

## Alternativas

- Exigir um segundo modelo para julgar a entrega. Rejeitada: não há como escolher outro modelo agora.
- Manter a pergunta “seguir ou parar” sem registro. Rejeitada: a exceção ficava sem motivo, nome nem referência.
- Confiar só na data do último run. Rejeitada: um resultado antigo passaria como atual.

## Consequências

- Fechar sem prova, ou com prova de outro código, para.
- Prova verde e atual segue.
- Waiver incompleto não libera o fechamento.
- O juiz segue fail-soft. O exit 1 do `run` continua sendo falha da suíte.

## Impacto em SI/LGPD

SI **b**. A CLI não lê secret e não chama rede. Não logar diff, veredito, motivo, responsável, referência, secret nem PII. No máximo exit e action. Honesty §1.3: o last-run e o waiver são locais e forjáveis. O bloqueio não impede merge por si.
