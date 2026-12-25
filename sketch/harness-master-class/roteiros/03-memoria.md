---
formato: guia
titulo: Memória
descricao: Guia de leitura da master class do Agent Harness. O que a próxima sessão ainda consegue ler, quem aprova uma lição e por que nada disso usa modelo de linguagem.
dia: Sessão 3 de 8
papel: Memória
rodape: Master class · Camada 3 · Memória
fechamento: Uma lição só vale quando alguém a aprovou e a próxima sessão consegue lê-la.
fontes: Capítulo da master class em sketch/harness-master-class, quadro de 15 de outubro de 2026 e plano em sketch/harness-evolution, deck de 17 de setembro de 2026. As analogias e o pedido de exemplo são deste guia.
idioma: pt-BR
perfil: leitura-dark-factory
fonte: capitulo | estudo | sketch/harness-master-class/03-memoria.md
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: quadro | estudo | sketch/harness-evolution/README.md
fonte: passo | estudo | sketch/harness-evolution/passo-a-passo.md
fonte: deck | estudo | slide-deck/harness-evolution-completo/outline.md
fonte: memoria | estudo | docs/memory-gate-cheatsheet.md
fonte: contexto | estudo | sketch/harness-master-class/roteiros/02-contexto.md
fonte: orquestracao | estudo | sketch/harness-master-class/roteiros/01-orquestracao.md
fonte: adr006 | estudo | docs/adr/006-kernel-memory-gate.md
fonte: adr013 | estudo | docs/adr/013-hooks-ide-memory-context.md
fonte: adr017 | estudo | docs/adr/017-memory-aprovacao.md
---

:::hero
camada: 3
tag: Master class · Agent Harness
eyebrow: Guia de leitura · Camada 3 de 8
titulo: A conversa acaba.
destaque: A lição precisa ficar.
lede: No [capítulo 2](../html/02-contexto.html), o pedido de exemplo **`relatorio-mensal`** já sabia **o que levar** em cada fase. Toda conversa com agente **termina** e a tela esvazia. Aqui a pergunta é mais simples: **o que anotar para a próxima vez**, e **quem carimba** essa anotação?
citacao: Contexto escolhe o que carregar agora. Memória escolhe o que não esquecer.
glosa: A camada está forte no quadro de 15 de outubro. Dois documentos antigos ainda descrevem uma regra que mudou.
papel: Memória
lentes: Quem fecha a sessão e quem aprova a lição
limite: Sem busca “inteligente” por similaridade, sem IA escolhendo a lição, sem virar regra do projeto sozinha.
leitura: Continua a história do pedido de exemplo. Leia na ordem. Cada capítulo usa o anterior.
ritmo: purple | O fio | o mesmo slug, mês seguinte
ritmo: gold | Imagine | a cena, em linguagem de todo dia
ritmo: accent | Por dentro | a ideia, sem jargão
ritmo: cyan | Na planta | o harness de verdade
ritmo: green | Leve daqui | uma frase

:::secao problema
num: 01
toc: O esquecimento
kicker: Por que existe
cor: purple
titulo: Um agente sem memória repete o mesmo erro com a mesma confiança.
intro: A janela de contexto é a lembrança da reunião. Quando a reunião acaba, ninguém mais lembra. O harness precisa de um **caderno**.

:::imagine
cor: purple
cena: Uma cozinheira experiente que descobriu, depois de muitas tentativas, que aquele forno esquenta mais do lado esquerdo. Ela não conta para ninguém e não anota. Quando ela tira férias, o substituto queima três fornadas seguidas, do mesmo jeito, até descobrir sozinho a mesma coisa.

:::conceito
fonte: capitulo
p: Um modelo de linguagem não lembra de uma conversa para a outra. Cada sessão começa do zero. Se na terça o agente descobriu que um teste falha por causa do fuso horário, na quarta ele vai tropeçar no mesmo fuso, com a mesma surpresa. Nada estava errado com o modelo. Faltava um lugar onde aquela descoberta ficasse escrita.
p: Memória, no harness, é esse lugar. É o que a próxima sessão ainda consegue ler. Ela não tenta guardar tudo. Guarda **lições**. Um erro que custou caro, uma decisão que não é óbvia, um atalho que funcionou. E guarda de um jeito que qualquer pessoa consegue abrir, ler e corrigir.

:::caso
fonte: plano
p: No pedido de exemplo, o relatório mensal, o build descobriu que a tabela de clientes tem registros duplicados de um sistema antigo. Resolveu filtrando. Se essa descoberta não for guardada, o próximo relatório, feito por outra pessoa em outro mês, vai cair no mesmo buraco. O agente daquela sessão vai investigar, vai achar os duplicados, vai filtrar, e vai gastar a mesma tarde que o primeiro gastou. Nenhum dos dois errou. O harness é que não tinha onde guardar a resposta.

:::prosa
p: Existe uma diferença importante entre **rastro** e **memória**. Rastro é tudo o que fica no disco depois do trabalho. Commits, tarefas, registros de execução. Ele existe, mas ninguém o lê no começo da próxima sessão. Memória é o pedaço do rastro que alguém escolheu, resumiu e colocou no caminho de quem vem depois. O harness já tinha muito rastro. O que ele ganhou nesta camada foi o hábito de transformar parte desse rastro em lição.

:::tabela
cabecalho: Peça | O que é (em uma frase) | Não confundir com
linha: **Passagem entre fases** (cap. 2) | O combinado **dentro** do mesmo relatório, fase a fase | Lembrança **de um mês para outro**
linha: **Recibo da tarefa** (cap. 1) | Prova de que o trabalho passou no teste | “Anote para não repetir este erro”
linha: **Painel ao vivo** (cap. 1) | Desenho do que **já aconteceu** na sessão | Lição que o build **lê** no mês seguinte
linha: **Memória** (este cap.) | Lição **carimbada** para o projeto | Skill ou KB (vira regra só com pessoa)

:::leve
cor: purple
frase: Rastro fica no disco. Memória fica no caminho de quem vem depois.

:::secao tipos
num: 02
toc: Quatro tipos
kicker: O modelo mental
cor: accent
titulo: Quatro memórias, só duas moram nesta camada.
intro: A literatura separa memória em quatro tipos. Vale conhecer todos, para saber **quais o harness guarda** e quais ficam com as pessoas.

:::imagine
cor: accent
cena: Um estudante de medicina. O que ele está pensando agora, no meio da prova, é uma coisa. O diário em que anota cada plantão é outra. O resumo que ele revisa antes da prova é outra. E o jeito de suturar, que ele já faz sem pensar, é outra ainda. Só que esse último ele aprendeu com um professor, não sozinho.

:::conceito
fonte: capitulo
p: **Working** é o que está na cabeça **agora**, no meio da conversa. **Episódica** é o diário: o que aconteceu em cada sessão, em ordem. **Semântica** é o resumo que você relê antes de voltar ao trabalho. **Procedural** é o “saber fazer” fixo — no harness vira skill, KB ou instrução de agente.
p: Este capítulo cuida das **duas do meio** (diário + resumo). Transformar anotação em **regra da casa** continua sendo decisão **humana** — o harness não promove lição sozinha.

:::prosa
p: A tabela abaixo é **cola de referência**. Na primeira leitura, foque em **Tipo** e **O que guarda**; os caminhos de arquivo servem quando você for abrir o repositório.

:::tabela
cabecalho: Tipo | O que guarda | Este capítulo? | Onde fica (no repo) | Já existe?
linha: **Working** | A conversa **aberta** e o que a IDE ainda “vê” | **Não** | Chat da sessão; regras do projeto (`CLAUDE.md`, rules); passagem de fase (cap. 2) | Sim — **IDE + contexto**, não há “arquivo da janela”
linha: **Episódica** | Diário: cada proposta, em ordem | **Sim** | `.harness/memory/sessions.jsonl` | Sim — módulo **memory-gate**
linha: **Semântica** | Resumo **só com lições aprovadas** | **Sim** | `.harness/memory/MEMORY.md` | Sim — reescrito quando você **aprova**
linha: **Procedural** | Padrão estável do time (como fazer X) | **Não** | Pastas `skills/`, `kb/`, `agents/` | Sim no catálogo — **promoção manual**, não automática

:::chamada cyan | Fixe na cabeça | Só **diário + resumo aprovado** passam pelo módulo de memória. **Conversa ao vivo** e **regra permanente** têm outros endereços — capítulos 2 e skills/KB.

:::chamada red | Working — o que fazer na prática | Não dá para versionar a janela inteira do chat. Enquanto a sessão está aberta, use a conversa. **Entre fases**, use a passagem do cap. 2. **Para o projeto todo**, use `CLAUDE.md` e as rules. Isso é **contexto**, não este capítulo.

:::chamada gold | Procedural — quando a lição vira regra | Se a anotação precisa valer **sempre**: escreva ou atualize uma **skill** ou **KB**, peça revisão de código e commite — como qualquer artefato do harness. Comandos úteis: **`/write-a-skill`**, **`kb-architect`**. O caderno de memória **não** faz essa promoção sozinho.

:::caso
fonte: passo
p: No disco, o diário fica em `.harness/memory/sessions.jsonl` e o resumo em `.harness/memory/MEMORY.md`. Os dois são versionados no Git. Isso é uma escolha. Lição boa deve ser revisada como código, aparecer no histórico e poder ser corrigida.

:::prosa
p: Por que a promoção a habilidade precisa de uma pessoa? Porque uma habilidade muda o comportamento de todo agente, em todo projeto que instalar o harness. Uma lição de memória vale para um projeto e pode estar errada sem grande estrago. Uma habilidade errada se espalha. O harness trata a diferença como a diferença entre **anotar no caderno** e **mudar o livro de receitas da casa**. A anotação é barata. A mudança no livro passa por revisão.

:::cards
item: silver | Working | O momento | A janela atual. Não é desta camada.
item: accent | Episódica | O diário | Uma linha por lição, em ordem.
item: purple | Semântica | O resumo | Um texto curto que qualquer um lê.
item: gold | Procedural | O saber fazer | Vira habilidade só com aprovação humana.

:::leve
cor: accent
frase: O harness guarda o diário e o resumo. O saber fazer passa por uma pessoa.

:::secao aprovacao
num: 03
toc: Quem aprova
kicker: A regra de hoje
cor: gold
titulo: Uma lição nasce como proposta e só vira memória com carimbo.
intro: Este é o coração da camada. **Nem toda lição proposta merece ficar.** Alguém decide.

:::imagine
cor: gold
cena: A redação de um jornal. O repórter escreve a matéria e manda para o editor. O editor lê, aprova ou devolve. Só a matéria aprovada vai para a página. A devolvida não some, fica na gaveta com o motivo. Mas não sai no jornal de amanhã.

:::conceito
fonte: capitulo
p: No fechamento de cada fluxo, o harness propõe uma lição. Ela entra no diário com o status **pendente**. Uma pessoa então decide. Pode **aprovar**, e a lição passa a valer. Pode **dispensar**, e a lição fica registrada como dispensada. Lição pendente e lição dispensada **não entram** no resumo. O resumo é reescrito só com as aprovadas.
p: Quando a próxima sessão começa, o harness busca as lições daquele projeto e entrega até vinte linhas para o agente ler. Só as aprovadas entram. Existe uma exceção pensada para não perder o passado. Linhas antigas, gravadas antes de existir aprovação, não têm status. Essas também são entregues.

:::caso
fonte: quadro
p: No pedido de exemplo, o ship propõe a lição “a tabela de clientes tem duplicados do sistema antigo, filtrar pela data de migração”. A pessoa que fechou o fluxo lê e aprova. No mês seguinte, quem abrir o build do próximo relatório recebe essa linha antes de começar.
p: Há duas travas na gravação. Na **mesma sessão**, o harness não aceita a mesma proposta duas vezes — cada fechamento traz um **identificador** único. E se a lição tiver **CPF** ou **e-mail** no texto, a gravação é recusada (proteção básica de dados).

:::prosa
p: Aqui mora um descompasso que precisa ser dito em voz alta. Dois documentos antigos do projeto, o passo a passo da evolução e uma seção do inventário, ainda dizem que **gravar duas vezes duplica a lição**. Isso era verdade antes. A decisão 017, de 14 de outubro de 2026, mudou a regra. Hoje, a mesma sessão não grava outra linha. Esta sessão segue a decisão. Os documentos antigos ficam registrados como desatualizados, à espera de alguém que os alinhe.

:::chamada gold | A regra desta camada | Propor é automático. **Aprovar é humano.** Uma lição que ninguém aprovou não chega à próxima sessão.

:::leve
cor: gold
frase: Proposta vai para a gaveta. Só a aprovada vai para a página.

:::secao disco
num: 04
toc: No disco
kicker: Diário e resumo
cor: gold
titulo: Rascunho no diário, lição no resumo.
intro: Tudo fica numa pasta do projeto (`.harness/memory/`). Isso **não** substitui a passagem entre fases (cap. 2) nem o recibo de tarefa (cap. 1).

:::imagine
cor: gold
cena: O caderno de receitas da cozinha e a gaveta de fichas de plantão. A ficha diz o que aconteceu hoje. O caderno só guarda o que o chef **carimbou** como regra da casa.

:::conceito
fonte: memoria
p: Dois arquivos bastam para entender. O **diário** guarda cada proposta — inclusive as que ainda esperam seu “sim” ou “não”. O **resumo** (`MEMORY.md`) é a versão limpa: **só** lições aprovadas, em texto que qualquer pessoa lê.
p: Cada lição proposta traz três perguntas: **o que funcionou**, **o que falhou**, **o que não repetir**. Pendente e dispensada **não** entram no resumo.

:::caso
fonte: capitulo
p: Depois de fechar o relatório mensal, o harness **sugere** anotar: filtrar duplicados na tabela de clientes. Você lê e **aprova**. No mês seguinte, quem abrir o build **já vê** essa linha — sem reabrir o chat antigo.

:::prosa
p: **Na planta**, os nomes técnicos são estes. **Buscar** (`prefetch`) = ler lições antes de construir. **Extrair** (`extract`) = propor lição ao fechar o fluxo. **Aprovar** / **dispensar** = seu carimbo. Tudo roda com `python -m config.memory_gate` — sem outra IA no meio.

:::tabela
cabecalho: O quê | Para que serve (leigo) | Nome no repo / comando
linha: Diário | Histórico de propostas, inclusive pendentes | `.harness/memory/sessions.jsonl`
linha: Resumo | Só lições que você **aprovou** | `.harness/memory/MEMORY.md`
linha: Buscar antes do build | Até 20 linhas daquele projeto | `prefetch --slug …`
linha: Propor ao fechar | Vai para o diário como **pendente** | `extract` + id da sessão (`run-id`)
linha: Carimbar | Atualiza o resumo | `aprovar` ou `dispensar`
linha: Fila de espera | O que ainda precisa de decisão | `pendencias`

:::tabela
cabecalho: Quando | Quem | O que acontece | Se der errado
linha: Ao **começar** a construir (fase 3) | Agente de build | Busca lições do projeto | Não trava — segue sem memória
linha: Ao **fechar** o fluxo (fase 4) | Agente de ship | Propõe lição no diário | Não trava — mas vale anotar
linha: Depois da proposta | **Você** | Aprova ou dispensa | Sem carimbo → não entra no resumo
linha: Ao **parar** o Cursor | Lembrete do editor | Pede para extrair **uma vez** | Não escreve a lição sozinho
linha: Ao **encerrar** a sessão | Auditoria do editor | Confere se houve carimbo | Só registra; não bloqueia

:::fluxo
item: | purple | 1 | Fechar o mês 1 | Ship **propõe** a lição (fica **pendente** no diário)
item: | gold | 2 | Você carimba | **Aprovar** grava no resumo; **dispensar** arquiva com motivo
item: hot | green | 3 | Build do mês 2 | Antes de codar, o agente **lê** lições aprovadas
item: | cyan | 4 | Quem entra na leitura | Só **aprovadas** (+ anotações antigas sem carimbo)

:::trilho
item: A | Diário | Rascunhos, pendentes e histórico — o arquivo de linhas.
item: B | Resumo | A “página publicada” — só o que você aprovou.
item: C | Com o cap. 2 | A busca entra no pacote da fase 3 como **texto**; não mistura com a passagem entre fases.

:::prosa
p: Os blocos abaixo são **opcionais** — mostram o mesmo ciclo com nomes de comando, para quem já mexe no terminal ou no agente.

:::codigo
titulo: Simulação · janela do chat (ship → mês seguinte)
lang: transcript
codigo: |
  ┌─ Você ─────────────────────────────────────────────────────────────
  │ harness-ship
  └────────────────────────────────────────────────────────────────────
  ┌─ Agente · harness-ship ─────────────────────────────────────────────
  │ evidence_gate check (todas) · sync-context · retro …
  │ (exit) python -m config.memory_gate extract --slug relatorio-mensal \
  │   --run-id ship-2026-10-16 --funcionou "…" --falhou "…" --nao-repetir "…"
  └────────────────────────────────────────────────────────────────────

  ┌─ Você (terminal ou outra sessão) ───────────────────────────────────
  │ python -m config.memory_gate aprovar --run-id ship-2026-10-16
  └────────────────────────────────────────────────────────────────────

  ┌─ Você · mês seguinte ───────────────────────────────────────────────
  │ harness-build — task 01-export
  └────────────────────────────────────────────────────────────────────
  ┌─ Agente · harness-build ────────────────────────────────────────────
  │ python -m config.memory_gate prefetch --slug relatorio-mensal || true
  │ python -m config.context_builder render --phase 3 --task tasks/…/01-export.md
  │ (lê lição: filtrar duplicados pela data de migração)
  └────────────────────────────────────────────────────────────────────

:::codigo
titulo: Simulação · terminal (ciclo completo fictício)
lang: bash
codigo: |
  SLUG=relatorio-mensal
  RUN=ship-2026-10-16

  python -m config.memory_gate extract --slug "$SLUG" --run-id "$RUN" \
    --funcionou "Filtro de duplicados na staging." \
    --falhou "Primeira export sem timezone." \
    --nao-repetir "Não assumir UTC no CSV."

  python -m config.memory_gate pendencias
  python -m config.memory_gate aprovar --run-id "$RUN"

  # mês seguinte — enter build
  python -m config.memory_gate prefetch --slug "$SLUG" || true

:::codigo
titulo: Trecho · linha do diário (fictícia, pós-extract)
lang: json
codigo: |
  {"ts":"2026-10-16T12:00:00+00:00","slug":"relatorio-mensal",
   "run_id":"ship-2026-10-16",
   "funcionou":"Filtro de duplicados na staging.",
   "falhou":"Primeira tentativa sem timezone.",
   "nao_repetir":"Não assumir UTC no CSV.",
   "status":"pending"}

:::codigo
titulo: Trecho · bloco no MEMORY.md após aprovar
lang: markdown
codigo: |
  ## relatorio-mensal — 2026-10-16
  - Duplicados: filtrar pela data de migração.

:::chamada cyan | Dois lugares | Na **conversa**, o agente **propõe** ao fechar. No **terminal**, você **carimba**. Perdido? Abra o **resumo** (`MEMORY.md`) — é a versão que importa para quem chega depois.

:::chamada green | Com o capítulo 2 | **Passagem entre fases** = o que a **próxima etapa** precisa **agora**. **Memória** = o que o **próximo mês** não deve **repetir**. Se a busca de lições falhar, o build **continua**; se faltar passagem de fase, o contexto **para** — são regras diferentes.

:::leve
cor: gold
frase: Rastro é commit; memória é lição carimbada no caminho de quem vem depois.

:::secao sem-modelo
num: 05
toc: Sem modelo
kicker: Uma escolha deliberada
cor: green
titulo: Nada nesta camada usa modelo de linguagem.
intro: Seria fácil pedir a outro modelo para escolher as lições. O harness recusou essa facilidade, e por um bom motivo.

:::imagine
cor: green
cena: Um cartório. O escrevente não interpreta, não resume com as próprias palavras, não decide o que é importante. Ele registra o que foi apresentado, do jeito que foi apresentado, com data. Por isso o registro vale anos depois.

:::conceito
fonte: capitulo
p: Todos os comandos desta camada são simples e repetíveis. Buscar as lições, gravar uma linha, extrair a lição do fechamento, aprovar, dispensar e listar pendências. Nenhum deles chama modelo de linguagem, e não há busca por semelhança, os chamados embeddings. A busca é por projeto, e a entrega é limitada a vinte linhas.
p: A vantagem é que tudo pode ser conferido. Se uma lição apareceu na sessão, dá para saber exatamente por quê. Ela é daquele projeto, foi aprovada e está entre as vinte mais recentes. Não existe “o modelo achou relevante”.

:::caso
fonte: passo
p: Quando o diário passa de 2 MiB, o harness descarta as linhas mais antigas, guarda as recentes e avisa, sem travar o trabalho. O resumo não tem esse corte. Se o diário não existe ainda, buscar devolve vazio e segue em frente. Isso é proposital. Memória ajuda, mas sua ausência não pode impedir uma sessão de começar.

:::prosa
p: Um cuidado que se repete em vários camadas. O fato de a gravação dar certo **não prova** que o texto não tem dado pessoal. A trava pega CPF formatado e e-mail. Não pega um nome completo, um endereço ou um telefone escrito de outro jeito. Não existe um varredor completo de dados pessoais nesta camada. A regra de segurança do projeto continua valendo, e quem aprova a lição é a última barreira.

:::leve
cor: green
frase: Sem modelo no meio, toda lição tem um motivo que dá para conferir.

:::secao antes
num: 06
toc: Setembro
kicker: Como era antes
cor: purple
titulo: Em setembro, havia muito rastro e nenhuma memória consultável.
intro: O harness já anotava bastante coisa. Só que ninguém lia essas anotações no começo da sessão seguinte.

:::imagine
cor: purple
cena: Uma casa com gavetas cheias de papéis importantes. Contas pagas, garantias, receitas médicas. Tudo guardado. Mas quando alguém precisa saber se a geladeira ainda está na garantia, abre gaveta por gaveta, porque não existe um índice.

:::conceito
fonte: deck
p: O deck de 17 de setembro de 2026 dizia que havia rastros e não havia memória consultável. O conhecimento estava espalhado em tarefas, pastas de projeto, a linha de entregas e o arquivo de progresso do Dev Loop. Erros e decisões não entravam sozinhos na sessão seguinte. O status era parcial, para alguns até fraco.
p: O alvo descrito no deck era modesto. Um armazenamento local, sem embeddings. Esse alvo foi cumprido. Não há vetor, não há busca semântica, não há modelo escolhendo. O que outubro acrescentou e setembro não imaginava em detalhe foi a **aprovação humana** entre propor e lembrar.

:::caso
fonte: plano
p: No plano de evolução, memória foi o **primeiro** ciclo de construção. Mas na tabela do quadro ela aparece como terceiro camada. Número de ciclo e número de camada não coincidem. O quadro segue uma ordem de leitura, do fluxo para dentro. O plano seguiu uma ordem de urgência.

:::prosa
p: Por que começar pela memória? Porque era a falta que mais doía no dia a dia. Sem memória, cada sessão repetia descobertas que outra sessão já tinha feito. As outras faltas, como escolher ferramentas por fase ou provar comportamento com casos guardados, eram importantes, mas não faziam a mesma pessoa tropeçar na mesma pedra toda semana. **Resolver a pedra repetida primeiro** foi uma decisão de prioridade, não de arquitetura.

:::leve
cor: purple
frase: As gavetas já estavam cheias. Faltava o índice e alguém para escolher.

:::secao hoje
num: 07
toc: Hoje
kicker: Quadro de 15 de outubro
cor: red
titulo: Forte, com um pedido no fim de cada sessão.
intro: O quadro marca memória como **forte**. Vale ver como o editor lembra a pessoa de propor a lição.

:::imagine
cor: red
cena: Um hotel em que a recepção, no check-out, pergunta uma vez se você quer deixar um recado para o próximo hóspede do quarto. Se você disser que não, tudo bem. Se você sair sem passar pela recepção, alguém anota que o check-out ficou sem a pergunta.

:::conceito
fonte: quadro
p: **Forte** significa: ao fechar um fluxo, ou você **aprova** uma lição, ou **dispensa** com motivo — não fica no vácuo. Ao **começar** a construir, o agente **tenta ler** o resumo daquele projeto. Ao **fechar** o ship, **propõe** anotar o que aprendeu.
p: O Cursor ainda ajuda com lembretes. Ao parar a sessão, pede **uma vez** que alguém proponha a lição — não escreve por você. Ao encerrar de vez, só **confere** se houve carimbo e anota se faltou.

:::caso
fonte: capitulo
p: Esta camada não vale para o Dev Loop. Lá, o registro é o arquivo de progresso. Também não há um papel de “responsável pela memória”. E a camada fica separado da prova por tarefa, da telemetria, do freio de comandos e da linha de entregas. Entrega não é lição. Evento de painel não é lição.

:::prosa
p: Uma diferença curiosa com uma camada que vamos ver mais adiante, o de custo. A memória é **versionada no Git**. O contador de custo, não. A razão é a natureza de cada coisa. Uma lição é conhecimento do projeto, deve aparecer no histórico, ser revisada e poder ser corrigida por qualquer pessoa. O contador de uma sessão é um número de momento, que só interessa enquanto a sessão dura. Guardar o primeiro e descartar o segundo é coerente. Inverter seria estranho.

:::par
esquerda: green | Como contar | Proposta e carimbo. | Lição nasce pendente. | Pessoa aprova ou dispensa. | Mesma sessão não grava de novo. | Próxima sessão lê as aprovadas.
direita: red | Como não contar | Grava e pronto. | Toda lição vale na hora. | O modelo escolhe o que guardar. | Gravar duas vezes duplica. | Lição vira habilidade sozinha.

:::leve
cor: red
frase: Hoje a sessão termina com uma pergunta, e a resposta fica no caderno.

:::secao construcao
num: 08
toc: Como foi feito
kicker: A construção
cor: silver
titulo: Primeiro o caderno, depois o lembrete, depois o editor.
intro: Três decisões montaram a camada, cada uma acrescentando um pedaço.

:::imagine
cor: silver
cena: Uma biblioteca de bairro. Primeiro compraram as estantes. Depois puseram um aviso na saída lembrando de devolver. Por último, contrataram alguém para decidir quais doações entram no acervo.

:::conceito
fonte: plano
p: A decisão 006, de 11 de outubro de 2026, criou o caderno. Os comandos de buscar e gravar, o arquivo inicial que a reinstalação não apaga e as instruções nos agentes. A decisão 013, de 14 de outubro, criou o lembrete do editor. Pede a extração uma vez e só confere no fim. A decisão 017, no mesmo dia, criou o editor. A lição nasce pendente, alguém aprova ou dispensa, e o resumo é reescrito só com as aprovadas.
p: Quem lê só a primeira decisão ensina que toda extração grava direto. Quem lê só os documentos antigos ensina que gravar duas vezes duplica. A regra de hoje é a terceira decisão, em cima da primeira, com o lembrete da segunda ao lado.

:::caso
fonte: capitulo
p: O projeto que instala o harness recebe o módulo, o contrato e um caderno inicial vazio, que a reinstalação preserva. O documento curto de consulta lembra que esta camada não se mistura com os outros e que habilidade só nasce por promoção humana.

:::prosa
p: Repare no que ficou de fora, de propósito. Não há um papel de “responsável pela memória”, um agente que vigia e decide sozinho. Não há busca por semelhança. Não há memória no Dev Loop. E não há promoção automática de lição para habilidade. Cada uma dessas ausências foi escolhida. Juntas, elas mantêm a camada pequeno, previsível e fácil de conferir. **Um caderno simples que todo mundo entende** vale mais do que um sistema esperto que ninguém consegue auditar.

:::chamada silver | E se eu quiser abrir no disco? | Três tabelas **para quem já entendeu a história** e quer caminhos de arquivo. Se for a primeira passada, basta a seção **04** deste capítulo.

:::tabela
cabecalho: Ordem | Onde abrir | Em português claro
linha: 1 | Seção **04** deste guia | Dia a dia no **seu** projeto
linha: 2 | `docs/memory-gate-cheatsheet.md` | Folha de consulta de uma página
linha: 3 | `config/contracts/memory-gate.yaml` | Regras escritas (tamanho máximo, campos)
linha: 4 | `config/memory_gate/` | Código que busca, propõe e carimba
linha: 5–7 | ADRs 006, 013, 017 em `docs/adr/` | Por que o caderno, os lembretes e a aprovação existem
linha: 8 | `.harness/memory/` no projeto | Onde vivem diário e resumo na prática

:::tabela
cabecalho: Momento | Quem | Ação técnica (resumo) | Lembrete
linha: Começo do build | Agente build | `memory_gate prefetch` | Falhou? O trabalho **segue**
linha: Fim do ship | Agente ship | `memory_gate extract` | Propõe; **não** publica sozinho
linha: Depois | Você | `aprovar` / `dispensar` | Publica no resumo ou arquiva
linha: Parar Cursor | Editor | Lembrete de extrair | Uma vez por conversa
linha: Sair do Cursor | Editor | Confere carimbo | Não bloqueia o IDE

:::tabela
cabecalho: Isso não é memória | Onde ir
linha: Conserto rápido (Dev Loop) | Arquivo de progresso em `.claude/dev/`
linha: Lição virou regra do time | Skills/KB — seção **02** deste capítulo
linha: “A tarefa está pronta?” | Recibo — capítulo **1**
linha: “O que a próxima fase precisa?” | Passagem — capítulo **2**

:::trilho
item: 01 | Caderno | Buscar e gravar, sem modelo. Decisão 006.
item: 02 | Lembrete | O editor pede a extração uma vez. Decisão 013.
item: 03 | Editor | Pendente, aprovar ou dispensar. Decisão 017.

:::leve
cor: silver
frase: O caderno veio primeiro. O editor veio por último, e é ele que dá valor à lição.

:::secao revisao
ritmo: fecho
num: 09
toc: Revisão
kicker: Três frases
cor: green
titulo: Se você explica cada uma com o pedido de exemplo, a sessão valeu.
intro: Não decore jargão. Guarde as **três verdades** dos cards, use o **+** nas perguntas se quiser cola, e feche o ciclo mental abaixo.

:::cards
item: purple | Verdade 01 | Rastro não é memória. | Memória é o pedaço do rastro que alguém pôs no caminho da próxima sessão.
item: gold | Verdade 02 | Aprovar é humano. | Lição nasce pendente. Só a aprovada chega à próxima sessão.
item: green | Verdade 03 | Sem modelo no meio. | Busca por projeto, até vinte linhas, sem embeddings.

:::prosa
p: **Desenhe de memória** — no relatório mensal, o ciclo **mês a mês**:

:::fluxo
item: | purple | 1 | Fechar | Ship **propõe** anotação (fica pendente)
item: | gold | 2 | Carimbar | Você **aprova** → entra no resumo
item: hot | green | 3 | Construir | Build **lê** lições antes de codar
item: | cyan | 4 | Entregar | Tarefas + recibo (cap. 1) + passagem (cap. 2)
item: | purple | ↺ | De novo | Próximo ship → volta ao **1**

:::chamada cyan | Ao lado do ciclo | **Painel** só **mostra** o que correu. **Recibo** e **passagem entre fases** são outros capítulos — não substituem o caderno.

:::chamada gold | Regra de hoje | Antigamente diziam que “propor duas vezes duplica”. **Hoje**, na mesma sessão, o **mesmo identificador** não grava outra linha igual.

:::checagem
item: Explicar, com a cozinheira e o forno, **por que o agente repete erros**.
resp: Sem caderno, a descoberta morre na sessão. O substituto **repete o mesmo erro** com a mesma confiança. Memória = lição **escrita** no caminho de quem vem depois.
item: Dizer quais **dois tipos de memória** o harness guarda e qual fica com as pessoas.
resp: **Diário** (episódica) + **resumo aprovado** (semântica) — este capítulo. **Saber fazer fixo** (procedural) = skill/KB, **humano**. **Conversa ao vivo** (working) = IDE + cap. 2 — fora daqui.
item: Descrever o caminho de uma lição, de **pendente** a **aprovada**.
resp: Fechar o fluxo **propõe** → fica **pendente** no diário → você **aprova** → entra no **resumo** → no build seguinte o agente **lê** só aprovadas. **Dispensar** guarda motivo e **não** publica.
item: Explicar por que **nenhum modelo** escolhe as lições.
resp: Só comandos **fixos**, sem IA no meio, sem busca por “similaridade”. Até **20 linhas** daquele projeto. Quem decide relevância é **quem carimba**.
item: Apontar o **descompasso** entre a decisão 017 e os documentos antigos.
resp: Passo a passo/inventário antigos diziam “**extract duas vezes duplica**”. **ADR 017:** mesmo **run-id** não duplica; regra de hoje. Docs antigos = desatualizados (registrado, não reescrito neste guia).
item: Separar **memória**, **handoff** e **recibo** no exemplo do relatório mensal.
resp: **Handoff:** passagem **entre fases** (`HANDOFF.md`, camada 2). **Recibo:** task pronta (`evidence-gate`, camada 1). **Memória:** lição **entre meses/sessões** (duplicados na staging) — prefetch no build.
item: Dizer **onde** a memória **não** entra.
resp: **Dev Loop** (`PROGRESS_*.md`). **Não** substitui entrega em `metrics/entregas.jsonl`. **Não** vira skill/KB sozinha. Hooks **pedem/auditam** extract — não inventam os três bullets.

:::linha
item: purple | 17 de setembro | O deck | Muito rastro, nenhuma memória consultável.
item: cyan | 11 de outubro | O caderno | Buscar e gravar. Decisão 006.
item: gold | 14 de outubro | Lembrete e editor | Decisões 013 e 017.
item: green | 15 de outubro | O quadro | Forte, com o descompasso registrado.

:::leve
cor: green
frase: Na próxima sessão, as ferramentas que o agente pode pedir.
