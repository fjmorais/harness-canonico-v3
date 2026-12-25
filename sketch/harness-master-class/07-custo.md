---
formato: guia
titulo: Custo
descricao: Guia de leitura da master class do Agent Harness. Taxímetro de turnos e minutos no disco — e uma camada que o quadro ainda chama ausente, de propósito.
dia: Sessão 7 de 8
papel: Custo
rodape: Master class · Camada 7 · Custo
fechamento: O relógio conta. O placar oficial ainda não promove a camada. As duas frases são verdade ao mesmo tempo.
fontes: Capítulo da master class em sketch/harness-master-class, quadro de 15 de outubro de 2026 e plano em sketch/harness-evolution, deck de 17 de setembro de 2026. As analogias e o pedido de exemplo são deste guia.
idioma: pt-BR
perfil: leitura-dark-factory
fonte: capitulo | estudo | sketch/harness-master-class/07-custo.md
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: quadro | estudo | sketch/harness-evolution/README.md
fonte: passo | estudo | sketch/harness-evolution/passo-a-passo.md
fonte: deck | estudo | slide-deck/harness-evolution-completo/outline.md
fonte: custo | estudo | docs/budget-gate-cheatsheet.md
fonte: avaliacao | estudo | sketch/harness-master-class/roteiros/06-avaliacao.md
fonte: confiabilidade | estudo | sketch/harness-master-class/roteiros/05-confiabilidade.md
fonte: adr009 | estudo | docs/adr/009-kernel-budget-gate.md
fonte: adr015 | estudo | docs/adr/015-budget-overrun-ask.md
---

:::hero
camada: 7
tag: Master class · Agent Harness
eyebrow: Guia de leitura · Camada 7 de 8
titulo: O relógio existe.
destaque: O placar ainda não o conta.
lede: Nos capítulos [1](../html/01-orquestracao.html)–[6](../html/06-avaliacao.html), o **relatório mensal** ganhou ordem, recibo, contexto, memória, ferramentas, retomada, provas de entrega e prova da franquia. Esta camada é diferente: **não julga se o trabalho está certo** — só mostra **quanto a conversa já cresceu** (mensagens e minutos). **Não é conta em reais.** E o quadro de 15 de outubro ainda rotula custo como **ausente**, mesmo com o taxímetro no disco.
citacao: Recusar o prompt não impede merge.
glosa: O contador avisa e pergunta. Parar não soma. Não há moeda nesta conta.
papel: Custo
lentes: Quem lê o quadro e quem sente o teto na sessão
limite: Sem promover a camada nesta aula. O quadro manda no status.
leitura: Continua a história do pedido de exemplo. Leia na ordem. Cada capítulo usa o anterior.
ritmo: purple | O fio | o mesmo slug, build longo
ritmo: gold | Imagine | a cena, em linguagem de todo dia
ritmo: accent | Por dentro | a ideia, sem jargão
ritmo: cyan | Na planta | o harness de verdade
ritmo: green | Leve daqui | uma frase

:::secao problema
num: 01
toc: O problema
kicker: Por que existe
cor: silver
titulo: Uma sessão sem relógio cresce até alguém perceber tarde demais.
intro: Agentes não se cansam. Uma conversa pode seguir por horas, centenas de mensagens, sem que ninguém note. **O primeiro passo é contar.**

:::imagine
cor: silver
cena: Um táxi sem taxímetro. A corrida vai ficando longa, o motorista pega um caminho, depois outro. Você só descobre quanto custou quando chega. Com taxímetro, você vê o número subir e pode dizer “pode me deixar aqui”.

:::chamada purple | Fio dos capítulos 1–6 | Custo **não** prova entrega (cap. 6), **não** trava shell (cap. 8), **não** substitui recibo (cap. 1). Só **mede esforço** da sessão e do projeto.

:::tabela
cabecalho: Cap. | O que já estava resolvido | O que **esta** camada acrescenta
linha: [1](../html/01-orquestracao.html) | Ordem e recibo por task | Não conta **turnos** da conversa
linha: [2](../html/02-contexto.html) | Pacote por fase | Não avisa “sessão longa”
linha: [3](../html/03-memoria.html) | Lição entre meses | Não é **teto** de hoje
linha: [4](../html/04-ferramentas.html) | Conferência de tool | Não mede **tempo** no chat
linha: [5](../html/05-confiabilidade.html) | Bilhete na retomada | Fail **closed** — custo fail **open**
linha: [6](../html/06-avaliacao.html) | Provas de entrega e franquia | Não julga **qualidade** do CSV

:::tabela
cabecalho: Peça | O que pergunta (em uma frase) | Não confundir com
linha: **Budget-gate** (este cap.) | Quanto **já gastou** de turnos/minutos? | Fatura ou preço por token
linha: **Entregas / scorecard** | Tentativas até verde, autonomia | Teto da sessão IDE
linha: **Evidence-gate** (cap. 1) | Task tem **recibo**? | Taxímetro local
linha: **Eval** (cap. 6) | Pedido ou franquia **provados**? | Esforço da conversa
linha: **Reliability** (cap. 5) | Passo arriscado **terminou**? | Contador de mensagens

:::conceito
fonte: capitulo
p: Custo, neste harness, não é dinheiro. É **capacidade**. O contador mede duas coisas: quantas **mensagens** você mandou (turnos) e quantos **minutos** passaram. Não há moeda, não há preço por palavra, não há fatura. A ideia é dar à pessoa um **taxímetro** da sessão, não uma conta de cartão.
p: Existem **dois relógios**. Um da **sessão** (zera quando você abre sessão nova no IDE). Outro do **projeto** (slug — acumula enquanto aquele trabalho está ativo). Aos **80%** do teto, aviso. No **100%**, pergunta antes da próxima mensagem passar.

:::caso
fonte: plano
p: No **relatório mensal**, a fase de build se estende. O agente tenta, ajusta, tenta de novo. O contador da sessão passa de 80% — luz amarela no painel. Depois chega ao teto: *“Seguir uma vez ou parar?”* Parar **não apaga** o trabalho; só recusa **esta** mensagem.

:::prosa
p: Por que turnos e minutos, e não reais? Porque o preço depende de modelo, plano e contrato — o harness **não sabe** isso. Turnos e minutos são iguais para todo mundo. **Medida de esforço, não de fatura.** Quem quiser converter em dinheiro faz **fora** do harness.

:::leve
cor: silver
frase: O taxímetro mostra a corrida subir. Não manda a conta para o cartão.

:::secao teto
num: 02
toc: O teto
kicker: Como funciona
cor: gold
titulo: No teto, o harness não recusa em silêncio. Pergunta.
intro: A decisão continua com a pessoa, e **parar não custa nada** no contador.

:::imagine
cor: gold
cena: O plano de dados do celular. Aos 80%, mensagem. No limite, a operadora pergunta se libera mais um pouco hoje ou espera. Ela não corta a ligação no meio sem avisar.

:::conceito
fonte: capitulo
p: Abaixo do teto, cada mensagem **soma**. No teto, **não soma** até você responder. **Seguir uma vez** grava um carimbo curto; a próxima mensagem passa e conta de novo. No próximo estouro, pergunta outra vez. **Parar** recusa só este prompt — contador **não zera**, trabalho **não se perde**.
p: Se o contador **quebrar** (arquivo ilegível), a sessão **segue** — fail **open**. Diferente da confiabilidade (cap. 5), que para quando não consegue gravar bilhete. Aqui, seguir sem taxímetro é incômodo leve, não risco de repetir estrago.

:::caso
fonte: passo
p: Números que o **código** usa (contrato): sessão **320 turnos** e **480 minutos**; projeto **560 turnos** e **960 minutos**. Aviso soft em **80%** de cada medida.

:::cards
item: silver | Sessão | 320 turnos · 480 min | Zera no início da sessão IDE
item: gold | Projeto | 560 turnos · 960 min | Acumula no slug ativo
item: cyan | Aviso | 80% | Uma vez por relógio e por medida
item: green | Teto | Pergunta | Seguir uma vez ou parar

:::leve
cor: gold
frase: No teto, uma pergunta. Parar é pausa, não punição.

:::secao numeros
num: 03
toc: Dois números
kicker: Um descompasso
cor: red
titulo: O contrato diz um número. O guia principal ainda pode dizer outro.
intro: **Pegadinha de documentação:** dois textos do repo listam tetos de **turnos** diferentes. Só um é lido pelo código.

:::imagine
cor: red
cena: Placa na rua: 60 km/h. Guia turístico velho: 40. O radar segue a **placa**. Quem ensinar precisa saber qual vale.

:::conceito
fonte: capitulo
p: **Contrato** (`budget-gate.yaml`) e ADR **009**: 320/480 sessão, 560/960 projeto. **Guia principal** (`CLAUDE.md` / `AGENTS.md`) ainda pode citar **120/160** turnos — minutos batem; turnos, não. **Esta master class segue o contrato.** Corrigir o guia é tarefa de alinhamento, fora desta aula.

:::caso
fonte: quadro
p: ADR **015** (pergunta no teto) existe na pasta de decisões, mas pode **faltar no índice** — ache pelo **nome do arquivo**, não só pelo sumário.

:::tabela
cabecalho: Fonte | Sessão (turnos · min) | Projeto (turnos · min)
linha: **Contrato — o código usa** | 320 · 480 | 560 · 960
linha: Guia principal (pode estar velho) | 120 · 480 | 160 · 960

:::leve
cor: red
frase: O radar segue a placa. O folheto turístico pode estar desatualizado.

:::secao disco
num: 04
toc: Na planta
kicker: Taxímetro local
cor: cyan
titulo: Dois gavetas na mesa — sessão e projeto.
intro: **Ausente** no quadro **não** significa “sem código”. Significa: a camada **não entrou na fila forte** do plano. O taxímetro **pode** existir após o install. Linguagem simples primeiro; nomes técnicos na tabela.

:::imagine
cor: cyan
cena: Taxímetro no painel: **corrida** (sessão) e **total do dia naquele cliente** (projeto). Não liga para o banco — só ajuda decidir “mais uma volta ou desço aqui”.

:::conceito
fonte: custo
p: Estado fica numa pasta **local**, fora do Git: turnos e minutos da sessão, turnos e minutos do **slug** ativo, e um carimbo **seguir uma vez** quando você autorizou passar no teto. Hook soma **antes** da mensagem ir ao modelo; comandos **check** e **status** só **leem**.
p: **Não entra** em validar, recibo, eval nem freio de shell. Entrega pode registrar **esforço** (par de inteiros) — **sem moeda**. Scorecard mostra o par ou diz “sem dado”.

:::caso
fonte: capitulo
p: Build longo do **relatório mensal**: 80% → evento de aviso no painel ao vivo (cap. 1). Teto → pergunta. Você para, respira, retoma depois — slug **não zera**.

:::tabela
cabecalho: O quê | Para que serve (leigo) | Onde fica
linha: Regras do taxímetro | Tetos, 80%, eventos | `config/contracts/budget-gate.yaml`
linha: Contador da sessão | Turnos/minutos **desta** conversa IDE | `.harness/budget/session.json`
linha: Contador do projeto | Acumulado do **slug** | `.harness/budget/slugs/{slug}.json`
linha: Carimbo “seguir uma vez” | Autorizou passar no teto | `.harness/budget/allow-once`
linha: Linha de entrega (opcional) | Esforço na métrica | `metrics/entregas.jsonl`

:::tabela
cabecalho: Comando (leitura) | O que faz | Cuidado
linha: **check** | Já estourou? | Exit 1 = no teto (hook pergunta)
linha: **status** | Mostra contadores | Só leitura
linha: **allow-once** | Grava carimbo manual | Próximo estouro pergunta de novo

:::fluxo
item: | purple | 1 | Mensagem | Você manda prompt no IDE
item: | accent | 2 | Hook | Soma turno + minuto (se abaixo do teto)
item: | gold | 3 | 80% | Aviso **uma vez** por medida
item: hot | green | 4 | 100% | Pergunta: seguir uma vez ou parar
item: | silver | ↺ | Parar | Prompt recusado; contador **não** zera

:::trilho
item: A | Sessão | Relógio que zera ao reabrir IDE
item: B | Projeto | Relógio do slug (relatório mensal)
item: C | Fail open | Contador quebrado ≠ sessão travada

:::prosa
p: Trecho **opcional** — formato do contador da sessão:

:::codigo
titulo: Ilustração · session.json (didático)
lang: json
codigo: |
  {"started_at":"2026-10-16T18:00:00Z","turns":42,"minutes":55}

:::chamada cyan | Com o cap. 5 | **Confiabilidade** pergunta “passo arriscado terminou?”. **Custo** pergunta “a conversa já está grande demais?”. Orthogonal.

:::leve
cor: cyan
frase: Esforço no disco local; fatura continua fora do harness.

:::secao ausente
num: 05
toc: Ausente
kicker: A pergunta da sessão
cor: purple
titulo: Se o contador funciona, por que a camada continua ausente?
intro: A resposta está em **como o quadro classifica**, não em “falta de código”.

:::imagine
cor: purple
cena: Relógio de cozinha que funciona. O quadro de reformas da casa **não tem linha** para relógio ainda. Ninguém esqueceu — **decidiram** não promover agora.

:::conceito
fonte: quadro
p: **Ausente** no quadro = fora da **fila de evolução forte**, não “não existe”. O contador foi construído, copiado no install, avisa e pergunta. O quadro de 15/out **manteve** o rótulo **de propósito**. Promover aqui seria mudar o quadro sem ADR nova.
p: Camadas **fortes** muitas vezes **travam** fechamento (recibo, eval ship, bilhete). Custo **informa** — recusar mensagem **não impede merge**; contador forjável localmente (§1.3). Coerente com “ainda ausente” no plano.

:::caso
fonte: capitulo
p: No **relatório mensal**, o taxímetro ajudou a pausar um build longo. A camada **funcionou**. Continua **ausente** no quadro. **As duas frases** são verdade no mesmo dia.

:::chamada purple | A regra desta camada | O contador **existe**. O quadro **ainda diz ausente**. Ensinar só uma metade é ensinar errado.

:::leve
cor: purple
frase: O relógio funciona. A lista de obras ainda não tem linha para ele.

:::secao antes
num: 06
toc: Setembro
kicker: Como era antes
cor: cyan
titulo: Em setembro, ausente — e sem contador.
intro: A **palavra** é a mesma. O **disco** mudou em outubro.

:::imagine
cor: cyan
cena: Parede sem relógio. Havia termômetro e balança — nada contava **tempo de conversa**.

:::conceito
fonte: deck
p: Deck 17/set/2026: custo **ausente**. Havia medidas **indiretas** (tentativas até verde, duração de fase) — **não** é este taxímetro. ADR **009** (11/out): contador, aviso, fail open.

:::caso
fonte: plano
p: Custo foi **construído** e instalado. Quadro 15/out **releu** a camada e manteve **ausente** — prova de **escolha**, não de esquecimento.

:::leve
cor: cyan
frase: Setembro: ausente sem relógio. Outubro: ausente **com** relógio.

:::secao construcao
num: 07
toc: Como foi feito
kicker: A construção
cor: silver
titulo: Contador pequeno: soma, avisa, pergunta.
intro: Duas decisões. A segunda trocou **bloqueio mudo** por **pergunta**.

:::imagine
cor: silver
cena: Relógio de ponto marca horas. Passou do combinado? O gerente **conversa** — a porta **não** tranca sozinha.

:::conceito
fonte: plano
p: **009:** dois ledgers, soft 0.8, hook, CLI só leitura, sem rede, sem moeda. **015:** no teto, **ask** — seguir uma vez ou parar. Install copia contrato e hooks; **não** seeda números — pasta budget **nasce** no uso, gitignored.

:::caso
fonte: capitulo
p: Sem agente “budget officer”. Não troca modelo barato no teto. Não entra em validar, evidence, eval, policies.

:::chamada silver | E se eu quiser abrir no disco? | Três tabelas **depois** da leitura leiga. A seção **04** já conta o dia a dia.

:::tabela
cabecalho: Ordem | Onde abrir | Em português claro
linha: 1 | Seção **04** deste guia | Sessão vs projeto, teto, fail open
linha: 2 | `docs/budget-gate-cheatsheet.md` | Uma página — check, status, allow-once
linha: 3 | `config/contracts/budget-gate.yaml` | Tetos oficiais (320/480 · 560/960)
linha: 4 | `config/budget_gate/` | Engine local
linha: 5 | ADR **009** | Kernel contador
linha: 6 | ADR **015** | Pergunta no teto (índice pode falhar)

:::tabela
cabecalho: Momento | O que acontece
linha: Cada prompt (abaixo do teto) | Hook soma turno + minutos
linha: 80% | Evento `budget_warning` (painel live)
linha: 100% sem carimbo | Pergunta — não soma este prompt
linha: Seguir uma vez | Carimbo; próximo estouro pergunta de novo
linha: Engine quebrado | Sessão segue (fail open)

:::tabela
cabecalho: Não é budget-gate | Onde ir
linha: Task provada? | Evidence-gate (cap. 1)
linha: Passo arriscado no meio? | Reliability-gate (cap. 5)
linha: Entrega / franquia ok? | Avaliação (cap. 6)
linha: Comando destrutivo? | Agent-policies (cap. 8)
linha: Fatura em R$ | Fora do harness

:::trilho
item: 01 | Contar | Turnos e minutos. ADR 009.
item: 02 | Avisar | 80%, uma vez por medida.
item: 03 | Perguntar | Seguir uma vez ou parar. ADR 015.

:::leve
cor: silver
frase: O relógio marca. Quem decide continuar é a pessoa.

:::secao revisao
ritmo: fecho
num: 09
toc: Revisão
kicker: Três frases
cor: green
titulo: Se você explica cada uma com o pedido de exemplo, a sessão valeu.
intro: Não decore tetos. Guarde as **três verdades**, use o **+** na checagem se quiser cola, e feche o fluxo abaixo.

:::cards
item: silver | Verdade 01 | Esforço, não dinheiro. | Turnos e minutos. Sem moeda, sem fatura.
item: gold | Verdade 02 | No teto, pergunta. | Seguir uma vez ou parar. Parar não soma.
item: purple | Verdade 03 | Existe e é ausente. | Taxímetro ok; quadro mantém rótulo de propósito.

:::prosa
p: **Desenhe de custo** — build longo do **relatório mensal**:

:::fluxo
item: | accent | 1 | Build | Agente itera testes e código
item: | gold | 2 | 80% | Aviso no painel — “sessão grande”
item: | purple | 3 | 100% | Pergunta antes do próximo prompt
item: hot | green | 4 | Você | Pausa ou **seguir uma vez**
item: | silver | ↺ | Depois | Retoma — slug **não** zerou; trabalho no disco

:::chamada cyan | Erro comum no desenho | Se **budget** **bloqueia merge** ou **prova task**, confundiu com evidence/eval. Se **trava** sessão quando arquivo sumiu, confundiu com confiabilidade (custo é fail **open**).

:::checagem
item: Explicar, com o táxi, **por que contar turnos e minutos**.
resp: Conversa longa **sem relógio** — você só vê o “preço” tarde. Taxímetro = **decidir parar** antes de ir longe demais. **Não** é reais — modelo/plano variam.
item: Dizer o que acontece **no teto** e por que **parar não soma**.
resp: No teto o hook **pergunta**. **Parar** recusa **este** prompt e **não** incrementa contador. Trabalho e slug **permanecem**.
item: Separar números do **contrato** vs **guia principal**.
resp: Código usa **320/480** sessão e **560/960** projeto. Guia pode citar **120/160** turnos — **desatualizado**; minutos alinham.
item: Explicar **ausente no quadro** com contador funcionando.
resp: Quadro = **fila de evolução**, não inventário de arquivos. Custo **não trava** ship como eval/evidence; por isso **não promovido** a forte em 15/out.
item: Separar **budget**, **evidence**, **eval** e **reliability**.
resp: **Budget** = esforço chat. **Evidence** = recibo task. **Eval** = prova entrega/franquia. **Reliability** = bilhete passo arriscado — fail closed.
item: O que é **fail open** aqui?
resp: Engine/leitura quebrada → sessão **continua** sem taxímetro temporário. Confiança **menor** que bilhete de publicação (cap. 5).
item: Onde achar ADR **015** se o índice falhar?
resp: Arquivo **`docs/adr/015-budget-overrun-ask.md`** pelo nome — pergunta no teto substitui bloqueio mudo.

:::linha
item: cyan | 17 de setembro | O deck | Ausente, sem contador.
item: silver | 11 de outubro | O contador | Turnos, minutos, aviso. ADR 009.
item: gold | 14 de outubro | A pergunta | Seguir uma vez ou parar. ADR 015.
item: purple | 15 de outubro | O quadro | Continua ausente, de propósito.

:::leve
cor: green
frase: Na última sessão, o freio que a sessão sente — e o portão que ainda não foi conferido no portal.
