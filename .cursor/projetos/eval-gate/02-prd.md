# PRD — Eval Gate

Slug: `eval-gate`  
Repo: Agent Harness Canônico (framework — não produto)  
Branch: `feat/eval-gate`  
Data: 2026-10-11  
Tipo: **e** — evolução do harness canônico  
SI: **b** (logs e métricas de uso, sem PII direto)  
Fontes: `00-ideia.md`, `00b-codebase.md`, `01-grill.md` (decisões 1–16 fechadas; adversarial-judge do grill pulado)

> Decisões do grill/define estão fechadas. Este PRD as materializa. Não reabre rubrica, judge nem o contrato do golden set.

---

## Problem Statement

Um gate verde não prova que a mudança no harness continua boa. `/validar` prova lint, tipo e pytest. O evidence-gate prova que o comando do critério saiu 0 e que o log cabe no manifesto. O `revisor-codigo` emite parecer no mesmo runtime de quem gerou a mudança. O `adversarial-judge` contesta grill ou PRD e não trava o fluxo.

O sintoma é aceitar um diff porque a suíte passou. O problema real é a ausência de um kernel que confronte uma mini-árvore congelada com uma rubrica e falhe quando o resultado divergir do pino. Memória, contexto, aceite, telemetria e deny de shell já têm dono. Essa prova mecânica não tem.

---

## Solution

Um kernel `eval-gate`, no mesmo formato dos kernels já shipados, ortogonal a eles:

1. Contrato versionado na raiz, com as três rubricas e as asserções permitidas.
2. Engine determinística. `run` e `report` não chamam modelo e não abrem rede.
3. Cada caso é uma mini-árvore congelada mais um `case.yaml`. O `run` não chama agente.
4. O campo `expect` é o único pino. Não há arquivo de baseline ao lado.
5. `run` sai 1 se algum caso divergir. `report` imprime a contagem e sai 0.
6. Três rubricas — DE, infra, refactor — com no mínimo três casos cada, e com as duas polaridades.
7. O agent `eval-judge` lê a entrega (diff e rubrica) numa sessão limpa. O veredito fica em arquivo. Não entra no pytest e não trava o ship.
8. O `harness-build` chama o judge depois do `run`, em passo opcional. Falha do agent ou diff ausente: o build segue.
9. No close, a linha da entrega ganha `eval.matched` e `eval.total`. O `/scorecard` mostra a fração. O `check` do evidence-gate não exige o campo. O `collect` não executa o eval.
10. Install foundation sem seed. O YAML e o agent vão para o filho. Os casos golden ficam no canônico.

A regressão mora no pytest, que invoca `run`. Não há `Makefile` neste repositório.

### Costas de teste (seams)

A costura mais alta é a CLI `run` e `report`, no mesmo estilo de `tests/memory_gate/` e `tests/evidence_gate/`. O teste olha exit code, stdout e o fato de o fixture permanecer intacto. Não inspeciona helper privado.

O wiring do `harness-build`, do close e do `/scorecard` é teste de texto, como nos kernels anteriores. O `eval-judge` é teste de instrução do agent (o que ele pode ler), não de chamada de modelo.

Essas costas já foram fechadas nas decisões 1–16.

---

## Goals (MoSCoW)

**MUST:** o contrato, a CLI, as três rubricas com o mínimo de casos, o pino `expect`, os exits de `run` e `report`, o agent `eval-judge` com call site fail-soft, o par `eval.matched` / `eval.total` no close, a fração no `/scorecard`, install sem seed, pytest, ADR 008.

**SHOULD:** nada além do MUST neste loop.

**COULD:** nada neste loop.

**WON'T:** eval online em produção; ensemble de modelos; baseline separado do `expect`; bloqueio de ship pelo veredito; `Makefile`; seed e `.harness/eval-gate`; fundir o eval no `collect`; OpenRouter no `eval-judge`; substituir o `adversarial-judge`; event type novo de fluxo-events; teto de 2 MiB copiado de outro kernel; agent “eval officer”.

---

## User Stories

1. Como mantenedor do canônico, quero um contrato só de eval, para a rubrica não se misturar com aceite, telemetria, memória ou contexto.
2. Como mantenedor, quero três rubricas nomeadas (DE, infra, refactor), para cada tipo de mudança ter a lista fechada de asserções.
3. Como autor de um caso DE, quero as asserções `no_live_sdk_import`, `no_secret_literal` e `rule_id_in_norm`, para a mini-árvore provar filesystem, placeholder e chave na norma.
4. Como autor de um caso infra, quero `dual_tree_mirror`, `stack_map_entry` e `seed_flag_matches_template`, para o fixture provar espelho, entrada de install e coerência do seed.
5. Como autor de um caso refactor, quero `cli_verbs`, `yaml_public_keys` e `pytest_nodeids` contra a `surface` do próprio caso, para a superfície pública caber numa árvore só.
6. Como autor da suíte, quero no mínimo três casos por rubrica, com pelo menos um `expect: pass` e um `expect: fail`, para os dois lados derrubarem o score.
7. Como `run`, quero ler a mini-árvore congelada, para não chamar agente nem rede.
8. Como `run`, quero sair 1 quando um caso `pass` quebra alguma asserção, para a regressão aparecer no pytest.
9. Como `run`, quero sair 1 quando um caso `fail` passa em todas as asserções, para um motor que deixou a violação escapar contar como divergência.
10. Como `run`, quero sair 0 só quando todo caso coincide com o `expect`, para o verde significar o pino inteiro.
11. Como `report`, quero imprimir `matched` e `total` e sair 0 mesmo com divergência, para o close ler a contagem sem transformar o relatório em gate.
12. Como close, quero gravar esses dois inteiros na linha da entrega, para o `/scorecard` mostrar a fração.
13. Como `/scorecard`, quero a fração quando os dois campos existem, e “sem dado” quando a linha antiga não os tem, para o relatório não inventar número.
14. Como evidence-gate, quero o `check` verde sem o campo de eval, para o aceite de comando continuar ortogonal.
15. Como evidence-gate, quero o `collect` sem chamar o eval, para o manifesto não virar rubrica.
16. Como `harness-build`, quero chamar o `eval-judge` depois do `run`, em passo opcional, para a avaliação da entrega não herdar o transcript de quem gerou.
17. Como `harness-build`, quero seguir quando o judge falha ou quando não há diff, para o parecer não derrubar o build.
18. Como `eval-judge`, quero receber só o diff da entrega e a rubrica, para não ler transcript, HANDOFF nem a prosa de quem gerou.
19. Como `eval-judge`, quero gravar `aprovado`, `ressalvas` ou `bloqueado` em `judge.md`, para o veredito existir em arquivo e ficar fora do pytest.
20. Como operador do ship, quero o veredito fora da condição de fechamento, para este loop não tratar parecer como branch protection.
21. Como instalador, quero o YAML e o agent na foundation, sem seed, para o filho receber o contrato e os casos golden ficarem no canônico.
22. Como autor de testes, quero pytest no comportamento externo da CLI, para o aceite não depender de helper privado.
23. Como responsável de SI, quero fixture sintético, sem identificador direto, para o nível b não virar PII no golden set.
24. Como responsável de SI, quero `no_secret_literal` quebrando caso com literal de segredo, para placeholder continuar sendo a única forma versionada.
25. Como quem roda o `run` duas vezes, quero o fixture e o pino iguais, para a repetição ser segura.
26. Como quem grava o judge de novo, quero o `judge.md` substituído, para a segunda escrita ser o veredito corrente.
27. Como autor do ADR 008, quero o escopo de um kernel e a lista WON'T, para o loop seguinte não herdar eval online nem ensemble.

---

## Implementation Decisions

- Um pacote novo, ao lado dos kernels existentes. O `collect` do evidence-gate não ganha passo de eval.
- Duas operações públicas de CLI: `run` e `report`.
- Rubricas e asserções permitidas:

```text
de:       no_live_sdk_import, no_secret_literal, rule_id_in_norm
infra:    dual_tree_mirror, stack_map_entry, seed_flag_matches_template
refactor: cli_verbs, yaml_public_keys, pytest_nodeids
```

- `no_live_sdk_import` recusa import de SDK live (`databricks`, `oci`, `azure`) na mini-árvore.
- `rule_id_in_norm` exige a chave no YAML da norma do fixture, no formato `DE-A001`.
- `seed_flag_matches_template` olha o fragmento de `stack_map` do fixture: `"seed": true` só com o diretório `from` presente. O eval-gate em si não declara seed. A asserção continua valendo para o fixture.
- `dual_tree_mirror` exige o par `.claude` / `.cursor` no fixture. Rule segue `.md` no Claude e `.mdc` no Cursor.
- Caso refactor traz `surface` com as três listas. A comparação é contra essa declaração, não contra uma pasta `before/`.
- Semântica do pino: `expect: pass` exige todas as asserções listadas. `expect: fail` exige ao menos uma quebrada. Todas passando num caso `fail` é divergência.
- Caso ilegível falha a asserção. Se o `expect` era `pass`, o caso diverge. Se o `expect` era `fail`, a falha da asserção coincide com o pino (lente 6 do grill).
- Suíte vazia (zero casos): `run` sai 1. Verde com `total` 0 não é prova.
- `report` escreve uma linha estável para o close parsear, e sai 0:

```text
matched=<int> total=<int>
```

- Contagem: `matched` é o número de casos cujo resultado coincide com `expect`. `total` é o número de casos. A fração do scorecard é essa razão, calculada na leitura. A linha de entrega guarda os dois inteiros, não um float.
- Linha antiga de `metrics/entregas.jsonl` permanece válida sem o par. O close das entregas novas acrescenta:

```text
"eval": { "matched": <int>, "total": <int> }
```

- O objeto `eval` fica ao lado de `evidencias_ref`. O `check` não passa a exigir `eval`.
- Agent `eval-judge` em workflow, nos dois runtimes, `model: inherit`. Pacote de entrada: diff da entrega e identificador da rubrica. Saída: `judge.md` do slug, com espelho no outro runtime. Vereditos: `aprovado`, `ressalvas`, `bloqueado`.
- Call site: instrução no `harness-build`, depois do `run`, fail-soft. Sem hook de IDE.
- Install: foundation copia o YAML e o agent. `config/eval_gate/` entra porque `config/` já é copy. Sem entrada `seed: true`. `tests/eval_golden/` não entra no `stack_map`.
- Sugestão de implementação, sem mudar o contrato: cada asserção é uma estratégia registrada num mapa `id → verificador`. Incluir asserção nova não edita o laço do `run`.
- ADR 008 registra o kernel, a ortogonalidade e os WON'T. O número 008 é o próximo depois do 007 (context-builder). Este PRD não cria o arquivo do ADR.
- Este loop evolui o canônico. O architect não rebinda `CLAUDE.md` para um produto-filho.

Esboço que o grill já fixou:

```text
eval-gate.yaml
config/eval_gate/          # run | report
tests/eval_golden/<rubrica>/<id>/
  case.yaml                # id, rubric, expect, assertions [, surface]
  <mini-árvore>

python -m config.eval_gate run      # exit 1 se algum caso divergir, ou se total = 0
python -m config.eval_gate report   # matched=<int> total=<int> ; exit 0
```

---

## Testing Decisions

Um bom teste olha o comportamento de fora: exit code, a linha `matched`/`total`, e a mini-árvore intacta depois do `run`. Não afirma ordem interna de helpers.

Módulos cobertos: contrato carregável, `run`, `report`, as nove asserções, polaridade pass/fail, suíte vazia, caso ilegível, wiring de texto no `harness-build` e no close.

Prior art: `tests/evidence_gate/` (exit e manifesto; aqui o eval não entra no `collect`) e `tests/memory_gate/` (CLI sem modelo, install sem confundir seed). O campo novo em entregas segue o teste de schema que já protege `evidencias_ref`, com a diferença de que `eval` é opcional na leitura e obrigatório só no close novo.

Casos mínimos:

- Cada rubrica tem pelo menos três fixtures, com as duas polaridades.
- `run` sai 1 quando um `pass` quebra e quando um `fail` passa em todas.
- `run` sai 0 quando todos os pinos coincidem, e o diretório do caso fica igual.
- `run` sai 1 com zero casos.
- `report` imprime `matched` e `total` e sai 0 mesmo se `matched` for menor que `total`.
- `run` e `report` não resolvem host e não importam cliente de modelo.
- O texto do `harness-build` cita o judge como passo fail-soft, depois do `run`.
- O close grava `eval.matched` e `eval.total`. Um `check` do evidence-gate sem esse campo continua verde.
- Install do eval-gate não declara `seed: true`.

Fora do CI obrigatório: chamada real de modelo do `eval-judge`, eval online e ensemble.

---

## Out of Scope

Eval online em produção. Ensemble de modelos. Baseline de score separado do `expect`. Bloqueio de ship pelo veredito. `Makefile`. Seed KEEP e `.harness/eval-gate`. Fusão com o `collect`. OpenRouter dentro do `eval-judge`. Substituição do `adversarial-judge`. Event type novo. Teto de 2 MiB neste kernel. Agent “eval officer”. Reescrita do `.claude/` canônico como se este fosse um projeto-filho. Propagação dos casos golden para o filho.

---

## SI Considerations

Nível **b**. Logs e métricas de uso, sem identificador direto. Sem `[AVISO_LGPD]` (isso é nível c). Sem cofre de secrets.

O golden set é sintético. `no_secret_literal` quebra literal de segredo no fixture. A CLI não lê vault e não chama rede. O `judge.md` é texto local. §1.3: o arquivo e a linha de entregas são forjáveis; o veredito não impede merge. O exit 0 do `report` não prova ausência de PII no diff que o judge leu.

Permissões: leitura dos fixtures e escrita de `judge.md` no slug, mais o append da linha de entrega no close. Sem DDL, sem produção, sem credencial.

---

## Further Notes

- Git: branch `feat/eval-gate` em `0a8d7b3`, igual a `origin/master` no fetch de 2026-10-11 feito fora do sandbox. O sandbox sozinho devolve 403 do proxy. Working tree suja só com o slug `eval-gate`. Este PRD não cria commit.
- Não há issue tracker declarado no `CLAUDE.md` deste framework. O PRD fica em `projetos/eval-gate/02-prd.md`, como memory-gate e context-engineering. Não foi aberto issue no GitHub e não foi criado `PRD.md` na raiz do canônico.
- Judge adversarial deste PRD: **pulado (b)** em 2026-10-11. Sem `02b-judge.md`.
- O `/harness-architect` ainda não rodou. Ele apresenta o Harness Plan e espera confirmação antes de gerar arquivo de harness.
- ADR 008 continua por escrever. O kernel continua por implementar.
- Lente 6 permanece como o grill fechou: caso ilegível falha a asserção e, no `expect: fail`, essa falha coincide com o pino.

---

## Próximo passo

Harness Plan confirmado em `03-harness.md`. Próximo: `/to-tasks` e depois `harness-build`. O architect não gerou o kernel.
