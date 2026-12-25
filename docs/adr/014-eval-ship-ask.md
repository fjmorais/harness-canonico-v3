# ADR 014 — Eval no ship: exit 1 do run pede humano

Supersedida em parte por ADR 018 — o fechamento roda a prova, resultado antigo não vale, e a falha só segue com waiver completo.

- **Status:** Aceita
- **Data:** 2026-10-14
- **Decisores:** mantenedores do Agent Harness Canônico
- **Contexto:** fechamento do `harness-ship` diante do exit do `eval-gate run`

## Contexto

A ADR 008 deixou o `eval-judge` fail-soft e o close com o par
`eval.matched` / `eval.total`. O `harness-ship` não consultava o exit do
`run`. Um eval divergente podia encerrar o fluxo sem pergunta. Bloquear o
ship pelo veredito do judge continua fora: esse WON'T da ADR 008 permanece.

O corpo da ADR 008 segue aceito no restante, inclusive judge fail-soft e
sem Makefile. Esta ADR cobre só a pergunta humana quando o `run` já saiu 1.

## Decisão

1. O gatilho é somente o exit 1 de `python -m config.eval_gate run`
   (divergência ou suíte vazia). O ship não dispara `run`. Campo
   `eval.matched` / `eval.total` ausente não pergunta. O veredito do
   `eval-judge` não dispara a pergunta e não trava o ship.
2. O `run` grava `.harness/eval-gate/last-run.json` com `{"exit": 0}` ou
   `{"exit": 1}`. O diretório é gitignored. Não há seed no install. Arquivo
   ausente significa que o `run` não rodou neste fluxo.
3. `python -m config.eval_gate ship-gate` lê só esse arquivo.
   - Sem arquivo: stdout `{"action":"proceed","reason":"not_run"}`, exit 0.
   - Exit 0: stdout `{"action":"proceed"}`, exit 0.
   - Exit 1: stdout `{"action":"ask"}`, exit 2.
4. No `ask`, o `harness-ship` para e pergunta, em hitl e em afk. Não
   escolhe sozinho.
   - Seguir: grava na linha de entrega `eval_ship: {"decision": "continue"}`
     e o ship continua. Não há merge de branch neste passo.
   - Encerrar: não grava waiver de sucesso. O ship para com exit não-zero.
5. `evidence-gate check` não exige `eval` nem `eval_ship`. O `collect` não
   executa o eval. Não há alvo `make test`.

### Alternativas

- Travar o ship sozinho no exit 1. Rejeitada: a pessoa decide se segue.
- Ignorar o exit 1. Rejeitada: a divergência sumiria no fechamento.
- Perguntar pelo veredito do judge. Rejeitada: o judge permanece fail-soft.

### WON'T

- Bloqueio de ship pelo veredito do `eval-judge`
- `Makefile` e alvo `make test`
- Seed de `.harness/eval-gate`
- `git merge` neste passo
- Agent novo para a pergunta

## Consequências

- Run ausente e exit 0 seguem sem pergunta.
- Exit 1 só pergunta se o last-run existir. Suíte vazia entra nesse caso
  quando o `run` tiver sido executado.
- A função de waiver só anexa a linha de sucesso com
  `eval_ship.decision=continue` depois de um ask. `stop` não anexa.

## Impacto em SI/LGPD

SI **b**. A CLI não lê secret e não chama rede. Não logar diff, veredito,
secret nem PII. No máximo exit e action. Honesty §1.3: o last-run e a linha
de entrega são locais e forjáveis. A pergunta não impede merge por si.
