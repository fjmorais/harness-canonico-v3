# PRD — Budget Gate

Slug: `budget-gate`  
Repo: Agent Harness Canônico (framework — não produto)  
Branch: `feat/budget-gate`  
Data: 2026-10-11  
Tipo: **e** — evolução do harness canônico  
SI: **b** (métricas de sessão, sem PII direto)  
Fontes: `00-ideia.md`, `00b-codebase.md`, `01-grill.md` (decisões 1–17 fechadas; lente 2 sem mutex; adversarial-judge do grill pulado)

> Decisões do grill/define estão fechadas. Este PRD as materializa. Não reabre turn, ledgers, tetos, fail open nem o formato de `custo_estimado`.

---

## Problem Statement

Uma sessão longa de agente não tem teto. O humano descobre o custo tarde, no painel da assinatura do Cursor, e o harness não vê dólar por token. O sketch já pedia um limite manual de cerca de 15 interações e de 90 minutos. Isso continua prosa.

O sintoma é a sessão que não acaba. O problema real é a ausência de um contador local, com aviso e parada, que o hook consulte antes do próximo prompt. Memória, contexto, eval, aceite, telemetria e deny de shell já têm dono. Esse teto não tem.

---

## Solution

Um kernel `budget-gate`, no mesmo formato dos kernels já shipados, ortogonal a eles:

1. Contrato versionado na raiz, com os tetos da sessão e do slug e a razão de soft.
2. Dois ledgers locais e gitignored. A sessão zera no `sessionStart`. O slug acumula a vida do slug.
3. 1 turn é 1 prompt do usuário no IDE. O hook soma. A CLI só lê.
4. Soft deixa o prompt passar e emite `budget_warning` uma vez. Hard recusa o prompt seguinte e emite `budget_exhausted` uma vez.
5. Falha do hook deixa o prompt passar. Escrita do JSON sem mutex.
6. O slug ativo é um arquivo de uma linha, gravado no enter do SDD. O Dev Loop não grava esse arquivo.
7. O ship apaga o ponteiro e fecha o trecho de minutos aberto. O acumulado do slug permanece.
8. No close da entrega, `custo_estimado` guarda o delta do slug em turns e minutos, sem moeda. O `/scorecard` mostra o par. O evidence-gate não exige o campo.
9. Install foundation copia o contrato e os hooks. Não há seed de contador.
10. ADR 009 registra o kernel, a ortogonalidade e os WON'T. Este PRD não cria o arquivo do ADR.

### Costas de teste (seams)

A costura mais alta da CLI é `check` e `status`, no mesmo estilo de `tests/eval_gate/` e `tests/evidence_gate/`. O teste olha exit code e stdout. Não olha helper privado de formatação.

A costura do hook é a função que decide permitir ou recusar, chamada com um relógio e um diretório temporário. O teste não abre o IDE. A função de fechar o trecho ativo é costura pública do pacote, porque `check` e `status` não escrevem.

O wiring dos agents, do ship, do close, do `/scorecard`, do install e do `fluxo-events.yaml` é teste de texto, como nos kernels anteriores.

Essas costas já foram fechadas nas decisões 1–17 e na lente 2.

---

## Goals (MoSCoW)

**MUST:** o contrato, a CLI só leitura, os dois ledgers com os defaults, o hook dual-runtime fail open, os eventos uma vez por cruzamento, o arquivo `active-slug`, o fechamento do trecho no fim da sessão e no ship, o delta `custo_estimado`, a leitura no `/scorecard`, o gitignore do estado, o pytest, o ADR 009, install sem seed de contador.

**SHOULD:** nada além do MUST neste loop.

**COULD:** nada neste loop.

**WON'T:** model routing; dólar por token; campo de moeda; slug no Dev Loop; verbo `reset`; seed de contador; mutex; fundir com `/validar`, evidence-gate, eval-gate ou agent-policies; agent “budget officer”; texto de prompt no ledger ou no evento.

---

## User Stories

1. Como mantenedor do canônico, quero um contrato só de budget, para o teto não se misturar com aceite, eval, telemetria ou deny de shell.
2. Como mantenedor, quero os defaults 15 turns e 90 minutos na sessão, e 80 turns e 480 minutos no slug, para o YAML já nascer com o número do grill.
3. Como mantenedor, quero a razão de soft 0,8 com piso inteiro, para o aviso cair em 12/72 e em 64/384.
4. Como humano no IDE, quero que 1 prompt meu conte 1 turn, para subagente dentro desse prompt não inflar o ledger.
5. Como humano, quero a sessão contando o relógio desde o `sessionStart`, ociosidade inclusa, para o corte de 90 minutos ser o da sessão aberta.
6. Como humano, quero um `sessionStart` novo zerando a sessão, para o dia seguinte não herdar os 15 prompts de ontem.
7. Como humano, quero o slug somando só o trecho em que ele esteve ativo, para a noite entre duas sessões ficar fora dos 480 minutos.
8. Como agent SDD, quero gravar o slug ativo no enter, para o prompt seguinte contar no projeto certo.
9. Como agent do Dev Loop, quero não gravar slug, para o `/dev` não consumir o orçamento de um SDD.
10. Como humano sem slug ativo, quero o prompt contando só na sessão, para um chat solto ainda ter teto.
11. Como hook, quero deixar passar o prompt que atinge o máximo, para o 15º turn da sessão ser o último permitido.
12. Como hook, quero recusar o prompt seguinte sem somar de novo, para o ledger não continuar depois do corte.
13. Como hook, quero recusar antes de somar quando o minuto já estourou, para o relógio não depender de mais um turn.
14. Como hook, quero emitir `budget_warning` uma vez por ledger e por métrica ao cruzar o soft, para o painel não repetir o aviso em todo prompt.
15. Como hook, quero emitir `budget_exhausted` uma vez por ledger e por métrica ao armar o hard, para a recusa seguinte ser silenciosa no fluxo.
16. Como hook, quero o payload só com ledger, métrica, valor e limite, para o texto do prompt não ir parar no evento.
17. Como hook com engine quebrado, quero o prompt passando e um warning no stderr, para um JSON ilegível não travar o IDE.
18. Como duas escritas simultâneas, quero a última versão do arquivo valendo, para o hook não esperar lock.
19. Como `check`, quero sair 1 quando a sessão ou o slug ativo já estourou, e sair 0 abaixo disso, para o pytest ver o gate sem gastar turn.
20. Como `status`, quero ver os números e sair 0 mesmo estourado, para o relatório não virar bloqueio.
21. Como autor de testes, quero repetir `check` e `status` sem mudar o JSON, para a CLI ser idempotente.
22. Como `harness-ship`, quero apagar o ponteiro do slug e fechar o trecho aberto, para o prompt depois do ship contar só na sessão e o minuto não seguir a noite.
23. Como close da entrega, quero gravar o delta de turns e minutos do slug desde a entrega anterior, para a primeira linha levar o acumulado e as seguintes levarem o pedaço novo.
24. Como leitor do `/scorecard`, quero ver turns e minutos quando os dois inteiros existem, e “sem dado” na linha antiga, para o relatório não inventar custo.
25. Como evidence-gate, quero o `check` verde sem `custo_estimado`, para o aceite de comando continuar ortogonal.
26. Como instalador, quero o YAML e os hooks na foundation, sem seed do diretório de estado, para o filho receber o teto e o contador nascer vazio no primeiro `sessionStart`.
27. Como responsável de SI, quero ledger e evento sem identificador direto e sem texto de prompt, para o nível b não virar PII.
28. Como autor do ADR 009, quero o escopo de contador local e a lista WON'T, para o loop seguinte não herdar billing nem model routing.

---

## Implementation Decisions

- Um pacote novo, ao lado dos kernels existentes. `/validar`, o `collect` do evidence-gate, o `run` do eval-gate e o guard do agent-policies não ganham passo de budget.
- Duas operações públicas de CLI: `check` e `status`. As duas só leem. Não há verbo `reset`, `consume` nem `activate`.
- `check` sai 1 se a sessão já estourou ou se o slug ativo já estourou. Sai 0 quando os ledgers lidos estão abaixo do hard. Ledger ausente conta como zero e sai 0.
- `status` imprime os contadores da sessão e, se houver slug ativo, os do slug. Sai 0 sempre.
- Flag opcional `--slug` em `check` e `status` escolhe qual ledger de slug ler, sem criar o arquivo e sem torná-lo ativo. Sem a flag, a CLI usa o ponteiro `active-slug` quando ele existe.
- Quem soma é o hook, e só quando o prompt vai passar. A decisão cabe numa função do pacote. O teste chama essa função com relógio injetado e diretório temporário.
- Ordem, por ledger, em cada prompt:

```text
minutos_agora = relógio do ledger (sessão: agora - started_at; slug: fechado + trecho aberto)
se turns >= max_turns ou minutos_agora >= max_minutes:
    recusa; não soma; emite exhausted uma vez para cada métrica que estourou
senão:
    soma 1 turn
    permite
    se a métrica cruzou o piso de 80%: emite warning uma vez
```

- O prompt que faz `turns` ficar igual ao máximo é permitido. O próximo vê `turns >= max` e é recusado.
- Soft e hard são independentes por métrica (`turns` e `minutes`) e por ledger (`session` e `slug`). Cruzar os dois no mesmo prompt emite dois eventos, cada um uma vez.
- Estado gitignored:

```text
.harness/budget/session.json
.harness/budget/active-slug          # uma linha: o slug
.harness/budget/slugs/{slug}.json
```

- `session.json` guarda `started_at`, `turns` e as marcas do que já foi emitido. O minuto da sessão é calculado, não acumulado em campo próprio.
- O JSON do slug guarda `turns`, `minutes` já fechados, o início do trecho aberto, as marcas de emissão e a baseline `last_entrega_turns` / `last_entrega_minutes`.
- Troca de `active-slug` ou fim de sessão fecha o trecho: soma o decorrido em `minutes` e limpa o início. A noite não entra porque o fim da sessão fecha a conta.
- O ship apaga `active-slug` e chama a mesma função de fechar trecho. Essa função é pública no pacote e não é verbo de CLI, porque `status` não escreve.
- `sessionStart` substitui `session.json` por uma sessão zerada. Um segundo `sessionStart` zera de novo.
- Enter dos agents do `sdd_map` (fases 0–4) grava `active-slug` com o slug do fluxo. A lista é a do `fluxo-events.yaml`: brainstorm, grill-me, define, design, to-prd, architect, to-tasks, build, revisor, ship e scorecard. O Dev Loop não entra.
- O hook não lê o texto do prompt para achar slug.
- Eventos novos no contrato do fluxo-events: `budget_warning` e `budget_exhausted`. O emit usa a pasta do slug ativo. Sem ponteiro, a sessão ainda avisa ou recusa, e o emit fica de fora com warning no stderr. O payload não leva prompt.
- Sem slug ativo, o evento de sessão não tem pasta. Isso é consequência do fluxo-events, que grava em `projetos/{slug}/fluxo/`.
- Escrita do JSON é o arquivo inteiro, sem mutex. Corrida perde turn. O prompt não espera.
- Falha de parse, store ilegível, timeout ou exceção: o hook permite o prompt, escreve warning no stderr e não soma. No Cursor, `failClosed` fica falso. Exit diferente de 0, fora do exit de recusa, também é fail open.
- Recusa no Cursor: exit 2, que já bloqueia ação de command hook. No Claude: decisão de bloqueio do `UserPromptSubmit`. Outro contrato de deny que o runtime documentar no momento da implementação vence esta frase, desde que a falha do engine continue fail open.
- Close da entrega grava, quando o helper roda:

```text
"custo_estimado": { "turns": <int>, "minutes": <int> }
```

- O delta é o contador atual do slug menos `last_entrega_*`. A primeira entrega, com baseline 0, leva o acumulado. Depois o helper atualiza a baseline. Sem slug ativo e sem `--slug`, o helper omite o campo. Não grava moeda.
- Linha antiga sem o objeto permanece válida. O `/scorecard` mostra `turns` e `minutes` quando os dois são inteiros e declara sem dado caso contrário. O `check` do evidence-gate não exige o campo. O `collect` não executa o budget.
- Install foundation copia o YAML e os scripts de hook, nos dois runtimes, sem apagar o hook já existente do agent-policies. `config/budget_gate/` entra porque `config/` já é copy. Sem `seed: true` de contador. O primeiro `sessionStart` cria o diretório.
- `.gitignore` ganha `.harness/budget/`. Hoje o gitignore só cita `fluxo/stack.json`, não esse diretório. Memória versionada em `.harness/memory/` continua de fora dessa linha.
- ADR 009 registra contador local, ortogonalidade e WON'T. O número 009 é o próximo depois do 008. Este PRD não cria o arquivo.
- Este loop evolui o canônico. O architect não rebinda `CLAUDE.md` para um produto-filho. Não há agent budget officer.

Esboço que o grill já fixou:

```text
budget-gate.yaml
  session: max_turns 15, max_minutes 90, soft_ratio 0.8
  slug:    max_turns 80, max_minutes 480, soft_ratio 0.8

python -m config.budget_gate check     # exit 1 se já estourou; exit 0 abaixo
python -m config.budget_gate status    # imprime; exit 0
```

---

## Testing Decisions

Um bom teste olha o comportamento de fora: exit code, a linha impressa pelo `status`, o JSON do diretório temporário e o fato de `check` repetido não mudar esse JSON. Não afirma ordem interna de helpers de formatação.

Módulos cobertos: contrato carregável, `check`, `status`, a decisão do hook com relógio injetado, soft e hard por métrica, fail open, fechamento de trecho, delta da entrega, wiring de texto.

Prior art: `tests/eval_gate/` (CLI com exit diferente em `run` e `report`; aqui `check` e `status` separam gate e relatório) e `tests/evidence_gate/` (campo opcional na entrega; o `check` segue verde sem ele). O gitignore novo segue o teste que já protege `fluxo/stack.json`, apontando para `.harness/budget/`.

Casos mínimos:

- `check` sai 0 com ledger ausente e com contador abaixo do hard.
- `check` sai 1 com a sessão em 15 turns ou com 90 minutos já decorridos, e o mesmo para o slug em 80/480.
- `status` sai 0 nos dois casos e não altera o arquivo.
- A função do hook permite o turn que atinge o máximo e recusa o seguinte sem incrementar.
- Minuto já no teto recusa sem incrementar turn.
- Soft emite uma vez; o prompt seguinte na mesma faixa não emite de novo.
- Engine que recebe JSON ilegível devolve permitir e não grava turn.
- Duas escritas da mesma chave: o teste não exige as duas somas; exige que o arquivo final seja um JSON válido.
- Fim de sessão e a função de fechar trecho somam o decorrido e não incluem um intervalo depois do fechamento.
- O delta da primeira entrega é o acumulado; o da segunda é a diferença.
- O texto do `/scorecard` declara sem dado sem o par e mostra os inteiros com o par.
- O `check` do evidence-gate aceita uma linha sem `custo_estimado`.
- `fluxo-events.yaml` lista os dois event types novos.
- Install do budget-gate não declara `seed: true` para o diretório de estado.
- O texto dos agents do Dev Loop não grava `active-slug`. O texto dos agents do `sdd_map` grava.

Fora do CI obrigatório: abrir o Cursor ou o Claude para ver o hook ao vivo, billing de nuvem e model routing.

---

## Out of Scope

Model routing automático. Cálculo de dólar por token. Campo de moeda em `custo_estimado`. Slug para o Dev Loop. Verbo `reset`. Seed KEEP de `.harness/budget/`. Mutex. Fusão com `/validar`, evidence-gate, eval-gate ou agent-policies. Agent “budget officer”. Texto de prompt no evento ou no ledger. Reescrita do `.claude/` canônico como se este fosse um projeto-filho. `Makefile`.

---

## SI Considerations

Nível **b**. Métricas de sessão, sem identificador direto. Sem `[AVISO_LGPD]` (isso é nível c). Sem cofre de secrets. Contador não é secret e não é billing.

O ledger guarda inteiros, instante de início e o nome do slug. Não guarda prompt, nome de pessoa, email nem token. O evento leva ledger, métrica, valor e limite. §1.3: o JSON local e a linha de entregas são forjáveis; recusar o prompt não é branch protection. Exit 0 do `status` não prova ausência de PII em outro arquivo.

Permissões: leitura e escrita só em `.harness/budget/` e, no close, o append da linha de entrega. Sem DDL, sem produção, sem credencial, sem rede no `check` e no `status`.

---

## Further Notes

- Git: branch `feat/budget-gate` em `a76911e`, igual a `origin/master` no fetch deste turno. `origin/HEAD` continua ausente; o tronco comparado foi `origin/master`. Working tree suja só com o slug `budget-gate`. Este PRD não cria commit.
- Não há issue tracker declarado no `CLAUDE.md` deste framework. O PRD fica em `projetos/budget-gate/02-prd.md`, como o eval-gate. Não foi aberto issue no GitHub e não foi criado `PRD.md` na raiz do canônico.
- Judge adversarial deste PRD: **pulado** — o humano escolheu, em 2026-10-11, seguir direto para o `/harness-architect`. Sem `02b-judge.md`.
- O `/harness-architect` gravou o plano confirmado em `03-harness.md`. Não gerou kernel, YAML, hook nem ADR.
- ADR 009 continua por escrever. O kernel continua por implementar.

---

## Próximo passo

Harness Plan confirmado em `03-harness.md`. Próximo: `/to-tasks` e depois `harness-build`. O architect não gerou o kernel.
