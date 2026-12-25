---
formato: guia
titulo: Avaliação
descricao: Guia de leitura da master class do Agent Harness. Quatro provas lado a lado, um gabarito trancado e um fechamento que só aceita resultado deste código.
dia: Sessão 6 de 8
papel: Avaliação
rodape: Master class · Camada 6 · Avaliação
fechamento: Dois evals: entrega no filho, franquia no canônico. Os dois existem — perguntas e momentos diferentes.
fontes: Capítulo da master class em sketch/harness-master-class, quadro de 15 de outubro de 2026 e plano em sketch/harness-evolution, deck de 17 de setembro de 2026. As analogias e o pedido de exemplo são deste guia.
idioma: pt-BR
perfil: leitura-dark-factory
fonte: capitulo | estudo | sketch/harness-master-class/06-avaliacao.md
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: quadro | estudo | sketch/harness-evolution/README.md
fonte: passo | estudo | sketch/harness-evolution/passo-a-passo.md
fonte: deck | estudo | slide-deck/harness-evolution-completo/outline.md
fonte: avaliacao | estudo | docs/eval-gate-cheatsheet.md
fonte: evidencia | estudo | docs/evidence-gate-cheatsheet.md
fonte: confiabilidade | estudo | sketch/harness-master-class/roteiros/05-confiabilidade.md
fonte: orquestracao | estudo | sketch/harness-master-class/roteiros/01-orquestracao.md
fonte: adr008 | estudo | docs/adr/008-kernel-eval-gate.md
fonte: adr014 | estudo | docs/adr/014-eval-gate-hitl.md
fonte: adr018 | estudo | docs/adr/018-eval-ship-gate.md
---

:::hero
camada: 6
tag: Master class · Agent Harness
eyebrow: Guia de leitura · Camada 6 de 8
titulo: Verde não é a meta.
destaque: Verde pelo motivo certo é.
lede: Nos capítulos [1](../html/01-orquestracao.html)–[5](../html/05-confiabilidade.html), o **relatório mensal** ganhou ordem, recibo, pacote por fase, memória, ferramentas e retomada segura. Este capítulo tira uma dúvida comum: **“eval” aparece duas vezes** — **prova do seu pedido** (projeto filho) e **prova da franquia** (quem mantém o harness). **Os dois existem.** Não são a mesma coisa nem o mesmo momento.
citacao: O gabarito é o pino. Mudá-lo deixa rastro.
glosa: A camada está forte no quadro de 15 de outubro. A segunda opinião existe, e não trava a entrega.
papel: Avaliação
lentes: Quem fecha o fluxo e quem lê o resultado
limite: Sem um botão único de teste. Ele não existe.
leitura: Continua a história do pedido de exemplo. Leia na ordem. Cada capítulo usa o anterior.
ritmo: purple | O fio | o mesmo slug, hora de fechar
ritmo: gold | Imagine | a cena, em linguagem de todo dia
ritmo: accent | Por dentro | a ideia, sem jargão
ritmo: cyan | Na planta | o harness de verdade
ritmo: green | Leve daqui | uma frase

:::secao problema
num: 01
toc: O problema
kicker: Por que existe
cor: gold
titulo: Quem escreve a prova não pode corrigir a própria prova.
intro: O risco mais antigo de qualquer agente é declarar sucesso. **O modelo propõe. Alguém de fora precisa julgar.**

:::imagine
cor: gold
cena: Um aluno que escreve a prova, responde a prova e corrige a prova. Ele sempre tira dez. Ninguém aprende nada com essa nota. Agora imagine o mesmo aluno, com um gabarito que ele não pode mudar e um professor que corrige. A nota pode ser sete. Mas o sete diz alguma coisa.

:::chamada purple | Fio dos capítulos 1–5 | Avaliação **não** substitui recibo nem `/validar`. Ela pergunta se o **framework** regrediu.

:::tabela
cabecalho: Cap. | O que já estava resolvido | O que **esta** camada acrescenta
linha: [1](../html/01-orquestracao.html) | Recibo por task, fluxo SDD | Não compara harness com **gabarito** guardado
linha: [2](../html/02-contexto.html) | Pacote por fase | Não julga **regressão** do canônico
linha: [3](../html/03-memoria.html) | Lições entre sessões | Não usa LLM — **expect** fixo
linha: [4](../html/04-ferramentas.html) | Conferência de tool | Não prova comportamento **DE/infra**
linha: [5](../html/05-confiabilidade.html) | Bilhete na retomada | Não fecha fluxo — entra no **ship**

:::tabela
cabecalho: Peça | O que pergunta (em uma frase) | Não confundir com
linha: **`/validar`** | O **código** do projeto está ok? | Eval do **harness**
linha: **Evidence-gate** (cap. 1) | A **task** tem recibo no disco? | Casos golden do canônico
linha: **Revisor** | O **diff** faz sentido? (brande) | Prova mecânica no ship
linha: **Eval da entrega** (caps. 1–5, §05) | O **pedido** foi provado no filho? | Eval-gate (franquia)
linha: **Eval-gate** (§04–07, canônico) | O **manual** do harness ainda bate? | Testes do relatório sozinhos
linha: **Eval-judge** | Segunda opinião em sessão limpa | **Não trava** o fechamento
linha: **Adversarial-judge** | Contesta **plano/PRD** antes do build | Eval offline (sem rede)

:::conceito
fonte: capitulo
p: Avaliação, no harness, é **medir comportamento contra casos e critérios guardados**. O ponto central é a separação. Quem gera o trabalho não é quem julga. Se o mesmo agente escreve o código, escreve o teste e decide se o teste está certo, ele sempre vai dizer que está tudo bem. Não por maldade. Porque é o caminho mais curto até o verde.
p: Por isso o harness tem um conjunto de casos guardados, cada um com a resposta esperada escrita de antemão. Essa resposta esperada se chama **expect**, e funciona como um gabarito trancado. O trabalho do agente é fazer o comportamento bater com o gabarito, não mudar o gabarito para bater com o comportamento.

:::caso
fonte: plano
p: No pedido de exemplo, o relatório mensal, os testes do projeto passam. A prova da tarefa está no disco. O revisor achou o diff razoável. Mas suponha que, no caminho, alguém mexeu num agente do harness e, sem querer, ele passou a pular a checagem de dados em certos projetos. Os testes do relatório não pegam isso. Quem pega são os casos guardados do harness.

:::prosa
p: Aqui vale guardar uma ideia simples. **A pessoa não sai do processo porque o modelo ficou mais inteligente. Sai porque o sistema ficou mais explícito.** Cada critério que vira caso guardado, com resposta esperada escrita, é um julgamento que deixa de depender de alguém estar olhando naquele momento. A camada de avaliação é onde esse tipo de julgamento é guardado.

:::leve
cor: gold
frase: O gabarito vem antes da prova, e o aluno não pode reescrevê-lo.

:::secao dois-evals
num: 02
toc: Dois evals
kicker: Leia isto primeiro
cor: purple
titulo: Sim — os dois acontecem. Cada um responde a uma pergunta diferente.
intro: Se você chegou agora: **não falta** prova de que o relatório veio certo. **Não confunda** o nome técnico **eval-gate** (franquia) com a **prova do pedido** (filho). Esta seção é o mapa em linguagem de todo dia.

:::imagine
cor: purple
cena: Você encomenda um **bolo** numa padaria que usa **manual da rede**. Duas conferências: **(1)** alguém corta e **conta as fatias** do **seu** bolo — isso é **eval da entrega**. **(2)** a **central da rede** testa se a **régua de qualidade** da padaria ainda reprova receita errada — isso é **eval da franquia**. A central **não** prova se **seu** bolo ficou bonito. A padaria **não** substitui a central.

:::tabela
cabecalho: Nome (simples) | Pergunta | Onde vive | Quem sente no dia a dia
linha: **Eval da entrega** | O **pedido** saiu certo? (CSV, números, prazo) | **Projeto filho** (ex.: pipeline do relatório mensal) | Quem constrói o relatório após o install
linha: **Eval da franquia** | O **manual do harness** ainda barra o erro certo? | **Repositório canônico** (framework) | Quem **evolui** agents, install, regras DE

:::chamada green | Acontecem os dois? | **No filho**, quase sempre só o **eval da entrega** (critérios + testes + recibo — caps. 1–5). **Eval da franquia** entra quando alguém **mexe no harness** e fecha o fluxo **no canônico**. Na master class, a **história** do relatório é no filho; a **evolução** do método é no canônico — por isso o cap. 6 fala dos **dois**.

:::tabela
cabecalho: Você está… | O eval que importa agora | Em uma frase
linha: Instalou harness e faz SDD do **relatório mensal** | **Entrega** | Escreve o que é “certo” cedo; teste compara resultado; **recibo** guarda prova (cap. 1)
linha: Mantém o **Agent Harness Canônico** | **Entrega** das tasks **e** **franquia** no ship | Tasks do slug + prova de que o **motor** do harness não regrediu
linha: Só consome o relatório (BI, negócio) | Fora do harness | Confia nos testes e critérios que o time fixou no SDD

:::conceito
fonte: capitulo
p: **Eval da entrega** pergunta se **o seu trabalho** cumpriu o combinado — arquivo, número, prazo. **Eval da franquia** pergunta se **as regras do harness** ainda funcionam depois que alguém muda agente, install ou norma. Mesma palavra “eval” na conversa; **dois juízes**, **duas salas**.

:::caso
fonte: capitulo
p: **Pipeline do relatório mensal no filho:** você passa o SDD, cada task ganha critérios e testes, cada conclusão deixa **recibo**. Isso **é** avaliar a entrega — sem usar o nome eval-gate no dia a dia. **Só quem mantém o canônico** roda a prova da franquia ao fechar evolução do framework.

:::cards
item: cyan | Eval da entrega | Seu bolo | Critério escrito → teste → recibo
item: purple | Eval da franquia | Manual da rede | Amostras congeladas no canônico
item: gold | Os dois | Rede + loja | Mesmo método, **perguntas diferentes**

:::leve
cor: purple
frase: Filho = o pedido ficou certo. Canônico = a ferramenta de pedidos ainda é confiável.

:::secao provas
num: 03
toc: Quatro provas
kicker: O modelo mental
cor: accent
titulo: Quatro provas, quatro perguntas, nenhuma no lugar da outra.
intro: O erro mais comum é achar que verde no teste é a avaliação inteira. O harness tem **quatro provas**, e cada uma olha uma coisa diferente.

:::imagine
cor: accent
cena: A inspeção de um carro usado. O mecânico olha o motor. O despachante olha os documentos. O vizinho que entende de carro dá uma volta e diz o que achou. E um aparelho compara o consumo com o que o fabricante prometeu. Motor bom não garante documento em dia. Opinião do vizinho não é medição.

:::conceito
fonte: capitulo
p: A primeira prova é a **validação do código**. Roda as verificações de estilo, de tipos e os testes automáticos, e a checagem de dados quando o projeto é de dados. Pergunta se o código está correto. A segunda é a **prova por tarefa**, da sessão 1. Pergunta se a tarefa tem recibo no disco. A terceira é o **revisor**, que lê o diff e dá um parecer. Pergunta se a mudança faz sentido. A quarta é a **avaliação do harness**, com os casos guardados. Pergunta se o harness continua se comportando como deveria.
p: Nenhuma substitui a outra. Testes verdes não dizem que a tarefa tem recibo. Recibo não diz que o harness não regrediu. O parecer do revisor é brando, ajuda, mas não segura a entrega no lugar das provas mecânicas.

:::caso
fonte: quadro
p: No pedido de exemplo, as quatro provas aparecem em momentos diferentes. A validação roda a cada tarefa. A prova por tarefa é gerada ao terminar cada uma. O revisor lê o diff antes do fechamento. E a avaliação do harness roda no ship, antes de declarar o fluxo fechado.

:::prosa
p: Existe ainda uma quinta coisa que costuma ser confundida com estas, chamada **adversarial-judge**. Ela usa outro modelo, por um serviço externo, para contestar um plano ou uma especificação antes de construir. É útil e opcional. Mas não é a avaliação do harness. Uma contesta um plano com outra cabeça. A outra compara comportamento com casos guardados, sem rede e sem modelo. Juntar as duas no mesmo slide é o erro mais comum de quem leu o deck de setembro e parou nele.

:::cards
item: gold | Validação | O código | Estilo, tipos, testes. Correto?
item: cyan | Recibo | A tarefa | Tem prova no disco?
item: green | Revisor | O diff | Faz sentido? Parecer brando.
item: purple | Casos guardados | O harness | Continua se comportando?

:::leve
cor: accent
frase: Quatro juízes, quatro perguntas. Verde em um não fala pelos outros.

:::secao o-que-e
num: 04
toc: Nome eval-gate
kicker: Só o rótulo técnico
cor: gold
titulo: “Eval-gate” é o nome da prova da franquia — não do seu relatório.
intro: Muita gente espera um botão **eval** que leia o que o agente entregou. No harness, esse botão **não** se chama eval-gate. A prova do **relatório** já está nos caps. 1–5. **Eval-gate** é outra peça, com nome feio de propósito — para não misturar.

:::imagine
cor: gold
cena: Duas salas. Na **Sala A**, o aluno entrega o **relatório mensal** (PDF, CSV, gráfico). O professor corrige **conteúdo**: números batem? prazo certo? Na **Sala B**, o **fabricante do caderno** testa se a **régua de correção** ainda marca vermelho quando alguém cola resposta errada. A Sala B **não lê** o relatório do aluno. Ela garante que a **ferramenta de ensino** não ficou frouxa depois de uma reforma.

:::chamada purple | Resposta curta | **Eval-gate** = prova da **franquia**. **Eval da entrega** = critérios + testes + **recibo** (cap. 1).

:::conceito
fonte: capitulo
p: **Casos golden** (só no canônico) são **mini cenários de brinquedo** com resposta esperada já escrita. Servem para ver se, depois de uma mudança no harness, a **regra** ainda reprova o que deveria reprovar — **sem** usar IA na correção. O install **não** copia essas pastas para o filho.

:::caso
fonte: capitulo
p: **Relatório mensal:** fechar o SDD no **filho** usa **eval da entrega** (cada task provada). **Eval-gate** entra quando alguém **altera o harness** e fecha fluxo no **canônico** — pergunta se o **manual** ainda está íntegro.

:::leve
cor: gold
frase: Seção **06** (na planta) lista nomes de pasta e comando — só depois da leitura leiga.

:::secao filho
num: 05
toc: Eval no filho
kicker: O que você imaginou
cor: accent
titulo: No projeto com install, “eval” é: pedido escrito → teste → recibo.
intro: Você pensou: *o harness vai olhar o relatório e dizer se veio certo*. **É isso** — mas o nome disso aqui é **eval da entrega**, não eval-gate. O install traz **recibo e regras de pronto**; **você** escreve cedo **o que significa “certo”** (números, arquivo, prazo).

:::imagine
cor: accent
cena: Encomenda de bolo. Na **conversa inicial** você diz: “2 andares, chocolate, **12 fatias iguais**, entrega sexta”. Isso vira **ficha escrita**. O confeiteiro cozinha. Antes de embalar, alguém **conta as fatias** e **tira foto do corte** (recibo). **Não** é a fábrica das formas que prova se o bolo ficou bonito — mas a fábrica **ensina** a usar ficha, contagem e foto em **todo** pedido.

:::chamada purple | Tradução honesta | **Eval da entrega (filho)** = *“o que foi pedido, medido de forma que não depende de ‘confia em mim’”*. **Eval-gate (canônico)** = *“a régua da franquia ainda funciona”*. Os dois são **avaliação**; **não** são o **mesmo** comando.

:::tabela
cabecalho: Fase SDD (filho) | O que fica definido | Em português claro
linha: **Ideia** | Tipo de projeto (ex.: pipeline + relatório mensal) | “O que estamos construindo?”
linha: **Grill** | **Critérios de sucesso** mensuráveis | “CSV até sexta; totais batem com o BI”
linha: **PRD** | Comportamento + **como provar** | “Qual teste ou checagem prova?”
linha: **Tasks** | Cada entrega com **critérios de aceite** | “Esta fatia está pronta quando…”
linha: **Build** | Teste **antes** do código; validação; **recibo** por critério | “Rodou e ficou registrado”
linha: **Ship** | Conferir **todas** as entregas | “Nada ficou ‘done’ sem prova”

:::conceito
fonte: evidencia
p: **Quando nasce o DONE?** Na **conversa inicial e nas tasks** — **antes** de codar. Exemplo ruim: *“melhorar relatório”*. Exemplo bom: *“arquivo de março com 12 linhas; soma de receita igual ao exemplo guardado em testes”*. A regra **Definição de Pronto** (vem no install) exige critério **testável** e prova no disco.
p: **Recibo da task** (cap. 1) é o eval da entrega na prática: para cada critério, roda o teste (ou checagem), guarda **log** e **manifesto**. Pergunta simples: *“provou **agora**, ou só disse que provou?”*

:::caso
fonte: capitulo
p: **`relatorio-mensal` (pipeline no filho)** — task fictícia **03-publicar-csv**:

:::prosa
p: **Critérios (como na task):** o job gera o CSV de março com três colunas; **12 linhas**; soma de receita **igual ao exemplo** que o time guardou nos testes. **No build:** teste falha → corrige → validação geral verde → **registra recibo** do critério → task concluída. Isso responde: *“foi pedido e o resultado bate?”*

:::fluxo
item: | gold | 1 | Grill/PRD | “O que é **certo**?” (números, prazo, formato)
item: | accent | 2 | Task | Cada critério → **nome do teste**
item: | cyan | 3 | Build | Teste primeiro → código → `/validar`
item: hot | green | 4 | Recibo | **collect/check** por critério
item: | purple | 5 | Ship | Revalida **todas** as tasks do slug

:::tabela
cabecalho: O install traz | O install **não** traz
linha: Fluxo SDD, regra de **pronto**, **recibo** por task, validação de código | Gabarito pronto do **seu** CSV — **você** define nos testes
linha: Revisor (opinião) e peças da **franquia** (nome eval-gate) | Robô que lê o relatório e dá nota sem teste escrito
linha: Checagem de pipeline de dados (se for o caso) | Amostras congeladas do **canônico** (eval da franquia)

:::chamada cyan | Master class caps. 1–5 + este | Ordem, recibo, contexto, memória, tools e retomada **preparam** o build. **Eval da entrega** = critérios na task + pytest + evidence. Cap. 6 **nomeia** também a prova da **franquia** (eval-gate no repo canônico).

:::chamada gold | Um repo ou dois? | Se **filho** = só pipeline, o fechamento SDD usa **evidence + validar**. Comando **`eval_gate run`** no ship só faz sentido forte no **canônico** (tem suíte golden). Misturar os dois repos na cabeça é a maior fonte de confusão.

:::leve
cor: accent
frase: Install dá a régua do **processo**. O SDD grava a régua do **produto**. Evidence prova que usou a régua do produto.

:::secao gabarito
num: 06
toc: O gabarito
kicker: Os casos guardados
cor: cyan
titulo: O gabarito fica trancado, e a chave deixa rastro.
intro: A avaliação do harness funciona com **casos guardados** e uma resposta esperada para cada um. O detalhe importante é o que acontece quando alguém quer mudar essa resposta.

:::imagine
cor: cyan
cena: O gabarito de um concurso fica num envelope lacrado. Se a banca precisar corrigir uma questão, ela pode. Mas a correção é publicada, com data, motivo e assinatura. Ninguém troca a resposta em silêncio na véspera da correção.

:::conceito
fonte: capitulo
p: Os casos são divididos em três critérios, chamados rubricas. Um para engenharia de dados, um para infraestrutura e um para refatoração. Cada caso tem uma entrada e uma resposta esperada, que pode ser passar ou falhar. A avaliação roda todos e compara.
p: Duas regras fazem o gabarito valer. Se algum caso diverge da resposta esperada, a avaliação **falha**. Se não há nenhum caso, ela também **falha**, porque uma suíte vazia não prova nada. E se alguém quiser mudar uma resposta esperada, precisa registrar a aprovação num arquivo próprio. Sem esse registro, a mudança não passa.

:::caso
fonte: passo
p: A avaliação tem dois comandos que parecem iguais e não são. Um **roda** os casos e sai com falha se algo diverge. Esse é o juiz. O outro só **conta** quantos casos bateram e quantos existem, e sempre sai com sucesso. Esse é o placar. Quem confundir os dois vai achar que o harness está aprovado só porque o placar foi impresso.
p: Os casos guardados ficam só no repositório canônico do harness. Um projeto que instala o harness **não recebe** esses casos. A avaliação forte do quadro é a do próprio harness, não a de cada projeto.

:::prosa
p: Por que nada disso usa modelo de linguagem? Pela mesma razão da memória. Um juiz que é outro modelo pode mudar de opinião entre uma rodada e outra. Um juiz que compara uma saída com uma resposta escrita dá sempre o mesmo resultado para a mesma entrada. **Determinismo no juiz** é o que permite confiar no verde. O modelo pode ser criativo no trabalho. O gabarito não pode.

:::chamada cyan | A regra desta camada | O gabarito é o pino. **Mudar a resposta esperada exige aprovação registrada.** Sem isso, o comportamento é que precisa mudar.

:::leve
cor: cyan
frase: Gabarito lacrado, correção publicada. Nunca troca em silêncio.

:::secao disco
num: 07
toc: Na planta
kicker: Gabarito e caixa
cor: cyan
titulo: Quatro gavetas — e um caixa que só aceita nota de hoje.
intro: **Opcional na primeira leitura.** Aqui entram nomes de pasta e comando — depois das seções **02** (dois evals) e **05** (filho). Resumo: validação cuida do **projeto**; eval-gate cuida da **franquia** no fechamento do **canônico**.

:::imagine
cor: cyan
cena: Quatro gavetas na sala de provas: caderno de redação do aluno, envelope **lacrado** do gabarito, pasta do fiscal por questão, e o carimbo da inspeção do prédio. No corredor, um **caixa** que só aceita nota fiscal **deste dia** e **desta loja**.

:::conceito
fonte: avaliacao
p: **Casos golden** — mini provas com resposta esperada (`expect: pass|fail`) — ficam em `tests/eval_golden/` **só no repositório canônico**. Projeto que instala o harness **não copia** esses casos (não descrevem o trabalho do filho).
p: Comando **`run`** compara comportamento com o gabarito, grava `.harness/eval-gate/last-run.json` (gitignored) com **matched/total** e **três hashes** (código, contrato, expect). Comando **`ship-gate`** no fechamento: prova **ausente**, **velha** (código mudou) ou **vermelha** → **para**.

:::caso
fonte: capitulo
p: Fechar o **`relatorio-mensal`**: tasks com recibo em `evidencias/`. No **ship**, `eval_gate run` → se `matched < total`, para. Depois `ship-gate` confere hashes. Por fim `evidence_gate check` nas tasks do slug — **ordem complementar**, não substituta.

:::prosa
p: **Na planta:** `python -m config.eval_gate run|report|ship-gate`. **`report`** só imprime placar e **sempre** sai 0 — **não** é aprovação. **`run`** é o juiz (sai 1 se divergir ou suíte vazia). **`waiver`** só cobre **falha real** com motivo, responsável e referência — **nunca** “não rodei”.

:::tabela
cabecalho: O quê | Para que serve (leigo) | Onde fica
linha: Casos golden | Gabarito do harness (3 rubricas) | `tests/eval_golden/` (só canônico)
linha: Aprovar mudança de expect | Envelope de correção publicada | `tests/eval_golden/expect-approvals.json`
linha: Última prova rodada | Nota + impressão digital do momento | `.harness/eval-gate/last-run.json`
linha: Recibo da task | Prova da entrega (cap. 1) | `evidencias/tasks/NN.yaml` + `entregas.jsonl`
linha: Validação do projeto | Ruff, mypy, pytest | `/validar` (terminal)

:::tabela
cabecalho: Comando | Papel | Cuidado
linha: **`run`** | Roda casos; grava last-run | Exit 1 = reprovado ou suíte vazia
linha: **`report`** | Placar `matched/total` | Exit 0 **não** significa aprovado
linha: **`ship-gate`** | Caixa do fechamento | Bloqueia ausente / stale / divergente
linha: **`waiver`** | Dispensa falha assinada | Não cobre ausente, velho nem mudar expect

:::fluxo
item: | purple | 1 | Tasks | Recibos `evidencias/` do slug
item: | accent | 2 | Build | `/validar` verde no projeto (rotina)
item: | gold | 3 | Juiz | `eval_gate run` no canônico
item: hot | green | 4 | Caixa | `ship-gate` — hashes batem?
item: | silver | 5 | Fecho | `evidence_gate check` + entrega

:::trilho
item: A | Juiz | `run` — gabarito trancado
item: B | Caixa | `ship-gate` — nota de **hoje**
item: C | Consultor | eval-judge — opina, **não trava**

:::prosa
p: Bloco **opcional** — campos principais do last-run:

:::codigo
titulo: Trecho · `.harness/eval-gate/last-run.json` (ilustrativo)
lang: json
codigo: |
  {"exit":0,"matched":12,"total":12,
   "code_hash":"…","contract_hash":"…","expect_hash":"…"}

:::chamada cyan | Dois juízes | **`run`** decide pass/fail. **`report`** só mostra placar — imprimir placar **não** fecha fluxo.

:::chamada green | Com o cap. 1 | **Recibo** prova a task. **Eval** prova que o **harness** não regrediu. Ship pede **os dois**, cada um com sua regra.

:::leve
cor: cyan
frase: Verde no pytest não substitui gabarito lacrado nem recibo da task.

:::secao fechamento
num: 08
toc: O fechamento
kicker: A regra de hoje
cor: green
titulo: O fechamento só aceita a prova deste código.
intro: Ter casos guardados não basta. O que tornou a camada forte foi o **fechamento passar a exigir** que a avaliação tenha rodado, e rodado sobre o código atual.

:::imagine
cor: green
cena: O caixa de uma loja só aceita a nota fiscal daquela loja, daquele dia, com os itens batendo com a sacola. Nota de ontem não serve. Nota de outra loja não serve. Nota em branco não serve. E se a nota tiver um erro, só o gerente pode autorizar, assinando o motivo.

:::conceito
fonte: capitulo
p: No ship, o harness roda a avaliação e depois confere o resultado. A avaliação guarda uma impressão digital do código, do contrato e dos casos no momento em que rodou. Se o resultado não existe, o fechamento **para**. Se o código mudou depois da avaliação, o resultado é considerado velho e o fechamento **para**. Se a suíte está vazia ou algum caso divergiu, o fechamento **para**.
p: Existe uma saída para falhas reais, chamada dispensa. Ela exige três coisas escritas. O motivo, o responsável e uma referência. Mas a dispensa **não cobre** resultado ausente, resultado velho nem mudança de gabarito. Não dá para dispensar uma prova que não foi feita.

:::caso
fonte: quadro
p: No pedido de exemplo, o ship roda a avaliação do harness. Todos os casos batem. A impressão digital confere com o código atual. O fechamento segue. Se alguém tivesse alterado um agente depois da avaliação e tentado fechar, o ship pararia e diria que a prova está velha.

:::prosa
p: Repare na diferença entre falha e ausência. Uma falha pode ter um bom motivo. Um caso pode estar desatualizado, uma mudança pode ser intencional, e alguém responsável pode assumir o risco por escrito. A ausência não tem motivo bom. **Ou a prova foi feita sobre este código, ou não foi.** Por isso a dispensa existe para a primeira e nunca para a segunda.

:::tabela
cabecalho: Situação | O fechamento | Dispensa vale?
linha: Prova verde e atual | Segue | Não precisa
linha: Caso divergiu | Para | Sim, com motivo, responsável e referência
linha: Prova ausente | Para | Não
linha: Código mudou depois | Para | Não

:::leve
cor: green
frase: Nota de ontem não serve. Nota em branco não se dispensa.

:::secao antes
num: 09
toc: Setembro
kicker: Como era antes
cor: purple
titulo: Em setembro havia recibo, e quem construía ainda pesava no veredito.
intro: O harness não partiu do zero. Já coletava evidência. Faltava separar quem constrói de quem julga.

:::imagine
cor: purple
cena: Um cozinheiro que prova o próprio prato e anota no caderno que está bom. O caderno existe, e isso já é melhor do que nada. Mas ainda não há um cliente com a ficha de avaliação na mão.

:::conceito
fonte: deck
p: O deck de 17 de setembro de 2026 dizia que o harness já coletava evidência e que o construtor ainda influenciava o veredito. Existiam a validação, o revisor, a prova por tarefa, o placar de entregas e a contestação opcional por outro modelo. Não havia casos guardados com resposta esperada. O status era parcial.
p: O alvo do deck era separar geração de avaliação. Ele previa também uma segunda opinião em sessão limpa, um agente que lê o diff e o critério sem ter participado da construção, e já dizia que essa opinião ficaria fora do fechamento. Isso foi mantido.

:::caso
fonte: plano
p: No plano de evolução, avaliação foi o terceiro ciclo de construção, cedo na fila. Mas o status forte só veio em 15 de outubro, quando o fechamento passou a exigir a prova. Construir cedo e ficar forte tarde não é contradição. É a distância entre **ter os casos** e **obrigar o fechamento a usá-los**.

:::prosa
p: A segunda opinião existe hoje e se chama eval-judge. Ela roda numa sessão limpa, lê o diff e o critério e escreve um parecer. É chamada pelo build depois da avaliação, de forma branda. Se falhar, nada para. O parecer **não entra** nos testes, **não trava** o fechamento e não impede o merge. Uma opinião ajuda a pessoa a pensar. Ela não é o cadeado. Ensinar o contrário transforma um consultor em porteiro.

:::leve
cor: purple
frase: Em setembro havia caderno. Faltava o gabarito trancado e o caixa que confere a nota.

:::secao hoje
num: 10
toc: Hoje
kicker: Quadro de 15 de outubro
cor: red
titulo: Forte, sem um botão único de teste.
intro: O quadro marca avaliação como **forte**. Uma conveniência que muita gente espera encontrar não existe.

:::imagine
cor: red
cena: Uma cozinha profissional com termômetro, balança e cronômetro, cada um no seu lugar. Não existe um único aparelho que mede tudo de uma vez. Quem procura o botão mágico sai frustrado. Quem usa cada instrumento para o que serve cozinha bem.

:::conceito
fonte: quadro
p: Forte significa que o fechamento roda a avaliação e só aceita resultado deste código. Não significa que existe um comando único que roda as quatro provas de uma vez. O plano antigo desejava esse comando. O quadro registra que ele não existe. A validação continua sendo o comando do dia a dia. A avaliação do harness é o comando do fechamento.
p: Também é bom lembrar a separação com a prova por tarefa. A prova por tarefa **não exige** o resultado da avaliação do harness. As duas aparecem em sequência no fechamento, cada uma com sua regra. Uma tarefa pode ter recibo perfeito e o harness estar com a avaliação velha. O ship confere as duas.

:::caso
fonte: capitulo
p: A história das decisões tem três passos, e é fácil contar o do meio como se fosse o atual. A decisão 008, de 11 de outubro de 2026, criou os casos, as três rubricas e a segunda opinião. A decisão 014, de 14 de outubro, pedia uma pessoa quando a avaliação falhava, mas ainda não fazia o fechamento rodar a prova. A decisão 018, de 15 de outubro, é a regra de hoje. As três continuam aceitas. A nova não apaga a antiga.

:::par
esquerda: green | Como contar | Quatro provas e um caixa. | O fechamento roda a prova. | Ausente ou velha, para. | O gabarito tem rastro. | A segunda opinião não trava.
direita: red | Como não contar | Um botão e uma opinião. | Teste verde é a avaliação. | Placar impresso é aprovação. | Dá para dispensar o que não rodou. | O parecer do modelo bloqueia.

:::leve
cor: red
frase: Cada instrumento mede uma coisa. O caixa confere a nota deste código.

:::secao construcao
num: 11
toc: Como foi feito
kicker: A construção
cor: silver
titulo: Os casos vieram primeiro. O caixa veio por último.
intro: Três decisões em cinco dias. Só a última descreve o fechamento de hoje.

:::imagine
cor: silver
cena: Uma escola que primeiro escreve as provas. Dias depois decide que um aluno reprovado precisa conversar com a coordenação. Por fim, obriga a secretaria a conferir a prova antes de emitir o diploma. A prova já existia. O diploma é que passou a depender dela.

:::conceito
fonte: plano
p: A decisão 008 separou geração de avaliação. Criou as três rubricas, os casos guardados e a segunda opinião em sessão limpa. Os casos ficaram só no harness canônico, sem viajar para os projetos, para que cada projeto não receba casos que não descrevem o trabalho dele.
p: A decisão 014 foi o meio do caminho. A falha passava a chamar uma pessoa, mas o fechamento ainda não era quem rodava a prova. A decisão 018 completou o desenho. O ship roda a avaliação, confere a impressão digital, aceita a dispensa só nas falhas reais e exige o registro para mudar o gabarito.

:::caso
fonte: capitulo
p: Na instalação, o projeto recebe **contrato** e agente **eval-judge**. **Não** copia casos golden nem cria `last-run.json` — a pasta `.harness/eval-gate/` **surge** na primeira `run`, como o caderno LEDGER na confiabilidade. Sem agente “evaluation officer”: o juiz é o **comando**.

:::prosa
p: Uma última frase de honestidade. O parecer da segunda opinião e a linha de entregas são arquivos locais. Eles ajudam a pessoa a decidir, mas não impedem um merge no servidor. O que o harness garante é que o seu próprio fechamento não aceita prova ausente ou velha. **O que acontece depois, no servidor, é outra camada**, assunto da última sessão.

:::chamada silver | E se eu quiser abrir no disco? | Três tabelas **depois** da primeira leitura. Seções **03–04** (conceito + filho) e **06** (na planta).

:::tabela
cabecalho: Ordem | Onde abrir | Em português claro
linha: 1 | Seções **02–05** e **07** deste guia | Dois evals + filho + comandos (§07 técnico)
linha: 2 | `docs/eval-gate-cheatsheet.md` | Uma página — juiz, caixa, waiver
linha: 3 | `config/contracts/eval-gate.yaml` | Rubricas e regras do kernel
linha: 4 | `tests/eval_golden/` | Casos + `expect-approvals.json`
linha: 5 | ADR **018** | Fechamento exige prova **deste** código
linha: 6 | ADR **008** | Casos, expect, eval-judge fail-soft
linha: 7 | ADR **014** | Falha chama pessoa (meio do caminho)

:::tabela
cabecalho: Momento | O que acontece
linha: Durante build | `run` após mudança no canônico (fail-soft judge depois)
linha: Ship | `run` + `ship-gate` — hashes conferem
linha: Divergência real | `waiver` com motivo, responsável, referência
linha: Mudar expect | Entrada em `expect-approvals.json`

:::tabela
cabecalho: Não é eval-gate | Onde ir
linha: Task com recibo? | Evidence-gate (cap. 1)
linha: Código do filho verde? | `/validar`
linha: Diff legível? | Revisor (brande)
linha: Plano contestado antes do build | Adversarial-judge
linha: Retomada Dev Loop | Reliability-gate (cap. 5)

:::trilho
item: 01 | Casos | Rubricas, gabarito e segunda opinião. Decisão 008.
item: 02 | Meio do caminho | A falha chama uma pessoa. Decisão 014.
item: 03 | O caixa | O fechamento roda e confere a prova. Decisão 018.

:::leve
cor: silver
frase: A prova existia antes. O diploma é que passou a depender dela.

:::secao revisao
ritmo: fecho
num: 12
toc: Revisão
kicker: Três frases
cor: green
titulo: Se você explica cada uma com o pedido de exemplo, a sessão valeu.
intro: Não decore comandos. Guarde as **três verdades**, use o **+** na checagem se quiser cola, e feche o fluxo abaixo.

:::cards
item: accent | Verdade 01 | Quatro provas. | Código, recibo, diff e harness. Nenhuma fala pelas outras.
item: cyan | Verdade 02 | Gabarito trancado. | Mudar a resposta esperada exige aprovação registrada.
item: green | Verdade 03 | O caixa confere. | O fechamento só aceita prova deste código. A segunda opinião não trava.

:::prosa
p: **Desenhe de avaliação** — fechamento do **`relatorio-mensal`**:

:::fluxo
item: | accent | 1 | Recibos | Tasks com `evidencias/` ok
item: | purple | 2 | Projeto | `/validar` verde (rotina)
item: | gold | 3 | Juiz | `eval_gate run` — matched = total?
item: hot | green | 4 | Caixa | `ship-gate` — hashes de **hoje**
item: | silver | ↺ | Entrega | `evidence_gate check` + linha em entregas

:::chamada cyan | Erro comum no desenho | Se **`report`** (placar) substitui **`run`** (juiz), o desenho está errado. Se **eval-judge** trava o ship, confundiu **consultor** com **caixa**.

:::checagem
item: Responder: **acontecem os dois evals?** Em que situação cada um?
resp: **Sim.** **Entrega** no filho (SDD do relatório): critérios + teste + recibo. **Franquia** quando **mexe no canônico** e fecha ship lá — amostras golden do harness.
item: Explicar **eval no filho** sem falar de golden do canônico.
resp: **Grill/PRD** fixam o que é certo → **tasks** ligam critério a **teste** → **build** prova → **recibo** (cap. 1) → **ship** revalida.
item: Dizer em uma frase **o que eval-gate mede** e **o que não mede** no v2.
resp: Mede **regressão do harness** (casos golden mecânicos). **Não** julga sozinho se o **relatório mensal** ou o CSV “ficou certo” — isso é **pytest + critérios da task + recibo**.
item: Explicar **golden dataset** sem jargão.
resp: **Mini provas congeladas** em `tests/eval_golden/` só no **canônico**, cada uma com **`expect: pass|fail`** — gabarito trancado comparado por **`run`**, sem LLM.
item: Explicar, com o aluno que corrige a própria prova, **por que separar quem constrói de quem julga**.
resp: Quem **escreve** tende a marcar **10** sempre — caminho mais curto ao verde. **Gabarito** (`expect`) vem **antes**; juiz **não** é o mesmo agente que entregou.
item: Nomear as **quatro provas** e a pergunta de cada uma.
resp: **`/validar`** — código ok? **Evidence** — task tem recibo? **Revisor** — diff faz sentido? **Eval-gate** — harness bate casos golden?
item: Dar exemplo **pipeline DE**: golden no canônico vs data-check no filho.
resp: Golden **`fail-live-sdk`** garante que o **motor** ainda reprova `import databricks`. No **projeto** pipeline, **`canonical_data_check validate`** aplica normas **DE-*** no código **real** — papéis parecidos, repositórios diferentes.
item: Dizer o que é o **expect** e o que acontece quando alguém quer mudá-lo.
resp: Resposta esperada **pass/fail** por caso. Mudar expect exige registro em **`expect-approvals.json`** — correção **publicada**, não silenciosa.
item: Explicar por que a dispensa vale para **falha** e nunca para **ausência**.
resp: **Falha** pode ter motivo assinado (`waiver`). **Ausente** ou **stale** (código mudou depois) = não rodou prova **deste** código — **não** dispensa.
item: Separar **`run`**, **`report`** e **`ship-gate`**.
resp: **`run`** julga e grava last-run. **`report`** só conta — exit 0 **não** aprova. **`ship-gate`** no ship bloqueia nota velha/ausente.
item: Separar **eval-judge** do **caixa** do fechamento.
resp: Judge = sessão limpa, diff + rubrica, **fail-soft** — não trava ship/merge. **Ship-gate** = mecânico, hashes — **trava** fechamento local se inválido.
item: Dar um exemplo no **`relatorio-mensal`** em que pytest verde **não** pega regressão do harness.
resp: Testes do **relatório** passam, mas agente DE passou a **pular** data-check — só **caso golden** DE no canônico pega; por isso eval no **ship** do harness.

:::linha
item: purple | 17 de setembro | O deck | Recibo existe. Construtor ainda pesa.
item: cyan | 11 de outubro | Os casos | Rubricas e segunda opinião. Decisão 008.
item: gold | 14 de outubro | Meio do caminho | Falha chama uma pessoa. Decisão 014.
item: green | 15 de outubro | O caixa | Fechamento roda a prova. Quadro marca forte.

:::leve
cor: green
frase: Na próxima sessão, a camada que existe no disco e continua ausente no quadro.
