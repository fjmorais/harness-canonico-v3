# eval-gate — cheatsheet (1 página)

Kernel de **eval offline** do harness. O `expect` é o único pino.
Eval não é aceite (evidence-gate), não é `/validar`, não é o parecer do
`revisor-codigo` e não é o `adversarial-judge`. Não unifica com esses freios.

## CLI

```bash
python -m config.eval_gate run
python -m config.eval_gate report
python -m config.eval_gate ship-gate
python -m config.eval_gate waiver --motivo "..." --responsavel "..." --referencia "..." --cobre excecao
```

Sem LLM e sem rede. `run` sai 1 se algum caso divergir do `expect` ou se a
suíte estiver vazia. `report` imprime `matched=<int> total=<int>` e sai 0.
`run` grava `.harness/eval-gate/last-run.json` com exit, contagem e os três
hashes. O diretório é gitignored e não tem seed.

## Casos

`tests/eval_golden/<rubrica>/<id>/` fica no canônico. Três rubricas: DE,
infra e refactor. Mínimo de três casos, com `expect: pass` e `expect: fail`.

## Judge

O `eval-judge` lê o diff da entrega e a rubrica, em sessão limpa. O
`harness-build` chama esse passo depois do `run`, fail-soft. O veredito
não entra no pytest, não trava o ship e não dispara a pergunta do ship.

## Close

A linha da entrega ganha `eval.matched` e `eval.total`. O `/scorecard`
mostra a fração. O `evidence-gate check` não exige o campo. O `collect`
não executa o eval. Também não exige `eval_ship`.

## Ship

O fechamento roda `run` e depois `ship-gate`. O last-run guarda os hashes do
código, do contrato e da suíte.

- Arquivo ausente: `{"action":"block","reason":"not_run"}`, exit 2.
- Hash diferente: `{"action":"block","reason":"stale"}`, exit 2.
- Suíte vazia, divergência ou mudança sem caso: exit 2, salvo waiver completo.
- Prova verde e atual: `{"action":"proceed"}`, exit 0.

O exit 1 do `run` continua sendo falha. Waiver exige motivo, responsável e
referência, e não cobre resultado ausente, antigo nem mudança de `expect`.
O `expect` aprovado fica em `tests/eval_golden/expect-approvals.json`.
Não há alvo `make test`. O judge segue fail-soft.

## Install

Foundation copia `eval-gate.yaml` e o agent `eval-judge`. O pacote
`config/eval_gate/` entra com `config/`. Sem seed. `.harness/eval-gate/`
não entra no install.

## SI

Nível **b**. Fixture sintético, sem identificador direto. §1.3: `judge.md`
e a linha de entregas são locais. O veredito não impede merge.
