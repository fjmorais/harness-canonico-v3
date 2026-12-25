---
formato: guia
titulo: Ferramentas
descricao: Guia de leitura da master class do Agent Harness. Como o agente pede uma ferramenta, quem confere o pedido e por que as integrações extras nascem desligadas.
dia: Sessão 4 de 8
papel: Ferramentas
rodape: Master class · Camada 4 · Ferramentas
fechamento: Conferir o pedido não é executar o pedido. E a integração só liga quando a fase pede.
fontes: Capítulo da master class em sketch/harness-master-class, quadro de 15 de outubro de 2026 e plano em sketch/harness-evolution, deck de 17 de setembro de 2026. As analogias e o pedido de exemplo são deste guia.
idioma: pt-BR
perfil: leitura-dark-factory
fonte: capitulo | estudo | sketch/harness-master-class/04-ferramentas.md
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: quadro | estudo | sketch/harness-evolution/README.md
fonte: passo | estudo | sketch/harness-evolution/passo-a-passo.md
fonte: deck | estudo | slide-deck/harness-evolution-completo/outline.md
fonte: ferramentas | estudo | docs/tool-registry-cheatsheet.md
fonte: contexto | estudo | sketch/harness-master-class/roteiros/02-contexto.md
fonte: memoria | estudo | sketch/harness-master-class/roteiros/03-memoria.md
fonte: orquestracao | estudo | sketch/harness-master-class/roteiros/01-orquestracao.md
fonte: adr011 | estudo | docs/adr/011-kernel-tool-registry.md
fonte: adr020 | estudo | docs/adr/020-tools-extras-sob-demanda.md
fonte: adr007 | estudo | docs/adr/007-kernel-context-builder.md
---

:::hero
camada: 4
tag: Master class · Agent Harness
eyebrow: Guia de leitura · Camada 4 de 8
titulo: Toda ferramenta tem contrato.
destaque: E nem toda precisa estar ligada.
lede: Nos capítulos [1](../html/01-orquestracao.html)–[3](../html/03-memoria.html), o **`relatorio-mensal`** já tinha **ordem do trabalho** (cap. 1), **pacote por fase** — no cap. 2 a metáfora é a [mala certa](../html/02-contexto.html) — e **lições entre sessões** — no cap. 3, o [caderno](../html/03-memoria.html) de quem vem depois. Agora: o agente **não** vive só de texto — lê arquivos, roda testes, consulta docs. Cada ação é uma **ferramenta**. Duas perguntas simples: **quem confere o pedido antes?** E **por que não deixar tudo ligado o tempo todo?**
citacao: O registro confere o pedido. Quem sobe o processo é o editor.
glosa: A camada está forte no quadro de 15 de outubro. As integrações extras nascem desligadas.
papel: Ferramentas
lentes: Quem configura o ambiente e quem lê o erro
limite: Sem confundir conferir com executar.
leitura: Continua a história do pedido de exemplo. Leia na ordem. Cada capítulo usa o anterior.
ritmo: purple | O fio | o mesmo projeto, novas portas
ritmo: gold | Imagine | a cena, em linguagem de todo dia
ritmo: accent | Por dentro | a ideia, sem jargão
ritmo: cyan | Na planta | o harness de verdade
ritmo: green | Leve daqui | uma frase

:::secao problema
num: 01
toc: O problema
kicker: Por que existe
cor: accent
titulo: Uma caixa de ferramentas sem etiqueta vira uma gaveta de bagunça.
intro: Ferramenta, para um agente, é qualquer ação fora da conversa. O problema não é ter muitas. É não saber **o que cada uma faz, o que pode estragar e como avisa quando falha**.

:::imagine
cor: accent
cena: A oficina de um marceneiro. Cada ferramenta tem um lugar na parede, com o contorno pintado. Você sabe na hora se a serra está ali, se o martelo sumiu, se a furadeira é de impacto ou não. Agora imagine a mesma oficina com tudo jogado numa caixa só. A serra elétrica embaixo das chaves de fenda, ligada na tomada.

:::chamada purple | Fio dos capítulos 1–3 | Se “mala” ou “caderno” no hero não fecharam, use esta tabela. São **apelidos** dos capítulos anteriores — aqui usamos o **nome claro** primeiro.

:::tabela
cabecalho: Cap. | Nome claro (o que importa) | Metáfora no guia | Peça no harness
linha: [1](../html/01-orquestracao.html) | **Ordem do trabalho** — quem entra, quem confere, recibo | Palco e sequência | Fases SDD, evidence-gate, fluxo ao vivo
linha: [2](../html/02-contexto.html) | **Pacote por fase** — só o que aquela etapa precisa na conversa | **Mala certa** (não levar a casa inteira) | Context-builder, manifesto, handoff, lista de tools da fase
linha: [3](../html/03-memoria.html) | **Lições entre sessões** — o mês seguinte ainda lê | **Caderno** (anotar o que não repetir) | Memory-gate, lição carimbada, prefetch no build

:::conceito
fonte: capitulo
p: No harness, uma ferramenta é uma **interface com contrato**. O contrato diz três coisas. O que ela recebe, com um formato fechado. Qual é o efeito, que pode ser só leitura ou escrita. E como ela avisa que deu errado, com um formato de erro único. Com isso, o agente e a pessoa conseguem prever o que vai acontecer antes de acontecer.
p: Separar leitura de escrita parece pequeno, mas muda tudo. Ler um arquivo nunca estraga nada. Escrever num banco pode estragar muito. Quando o contrato diz o efeito, dá para tratar os dois casos de forma diferente, e pedir uma permissão extra só quando o efeito é escrita.

:::caso
fonte: plano
p: No pedido de exemplo, o relatório mensal, o agente precisa ler os arquivos do projeto, rodar os testes e talvez consultar a documentação de uma biblioteca. Não precisa escrever no banco de produção. Se uma ferramenta de banco estivesse ligada o tempo todo, ela estaria disponível numa fase que não deveria tocá-la.

:::prosa
p: A palavra que aparece muito neste capítulo é **MCP** — um jeito padrão de **plugar** serviços externos (documentação viva, banco de leitura, etc.). Cada plug novo aparece na lista do editor. Isso é útil e **custa atenção**: mais opções na tela, mais coisa que pode falhar. Este capítulo existe para **abrir só a porta que a fase precisa**.

:::tabela
cabecalho: Peça | O que faz (em uma frase) | Não confundir com
linha: **Lista da fase** (cap. 2) | Diz se a ferramenta **está autorizada** na fase ativa | Conferir **formato** do pedido
linha: **Registro** (este cap.) | Diz se o pedido **cabe no contrato** | **Executar** a ferramenta
linha: **Freio de terminal** (cap. 8) | Bloqueia **comandos** perigosos no shell | Pedido de tool MCP
linha: **Editor** (Cursor/Claude) | **Roda** de fato a ferramenta | O registro do harness

:::leve
cor: accent
frase: Ferramenta boa tem lugar na parede, contorno pintado e etiqueta de perigo.

:::secao registro
num: 02
toc: O registro
kicker: Quem confere
cor: gold
titulo: A recepção confere a reserva. Não arruma o quarto.
intro: O harness tem um **registro** que confere cada pedido de ferramenta. Ele diz sim ou não, com motivo. E não faz mais nada.

:::imagine
cor: gold
cena: A recepção de um hotel. Você chega, ela confere o nome, a data, o tipo de quarto e se o pagamento está certo. Se algo não bate, ela diz o quê. Se tudo bate, ela entrega a chave. Mas não é a recepcionista que sobe para arrumar a cama. Conferir e executar são trabalhos diferentes.

:::conceito
fonte: capitulo
p: O registro, chamado tool-registry, recebe um pedido e confere cinco coisas. Se a ferramenta existe no catálogo. Se o local onde ela vai agir é permitido. Se os dados do pedido seguem o formato do contrato. Se o tamanho do pedido cabe no teto de 2 MiB. E se uma ferramenta de escrita veio com a marca de permissão extra.
p: A resposta tem só três formas. **Tudo certo**, com a saída zero. **Tente de novo**, com a saída um, para falhas passageiras. E **não pode**, com a saída dois, quando falta permissão ou o pedido está fora do formato. Sempre com um único formato de erro, para que o agente saiba ler qualquer recusa do mesmo jeito.

:::caso
fonte: passo
p: O ponto mais importante, e o mais esquecido. **O registro não executa a ferramenta.** Ele não sobe processo, não chama a rede, não roda nada. Uma resposta “tudo certo” quer dizer que o pedido cabe no contrato. Não quer dizer que a ferramenta rodou. Quem de fato liga os serviços é o editor, Claude ou Cursor, quando lê o arquivo de configuração das integrações.

:::prosa
p: Por que separar assim? Porque misturar conferir com executar cria um segundo motor escondido. Se o registro também rodasse as ferramentas, ele passaria a ser responsável por tempo de execução, falhas de rede, processos travados e tudo o mais. Ficaria grande, difícil de testar e impossível de confiar. Mantendo o registro só como conferente, ele continua pequeno, roda sem rede e dá sempre a mesma resposta para o mesmo pedido.

:::tabela
cabecalho: Resposta | Saída | Quando
linha: Tudo certo | 0 | O pedido cabe no contrato.
linha: Tente de novo | 1 | Falha passageira ao ler o contrato ou a lista da fase.
linha: Não pode | 2 | Falta permissão ou o formato está errado.

:::leve
cor: gold
frase: O registro diz se o pedido cabe. Quem sobe a ferramenta é o editor.

:::secao demanda
num: 03
toc: Sob demanda
kicker: A regra de hoje
cor: green
titulo: A integração liga quando a fase pede e desliga quando a fase acaba.
intro: Esta é a mudança mais recente da camada. O arquivo de integrações **nasce vazio**.

:::imagine
cor: green
cena: Uma loja de aluguel de equipamentos para obra. Você não compra uma betoneira para ter em casa. Aluga no dia da laje e devolve no fim da tarde. Assim ela não ocupa a garagem nem fica ligada sem ninguém olhando.

:::conceito
fonte: capitulo
p: Hoje, quando um projeto instala o harness, o arquivo que lista as integrações começa **sem nenhuma**. As integrações possíveis ficam num catálogo à parte. Quando uma fase precisa de uma delas, um comando grava só aquela integração no arquivo. Quando a fase termina, outro comando esvazia o arquivo de novo.
p: Quem chama esses comandos é o módulo de contexto, aquele da sessão 2. Ao montar o pacote de uma fase, ele liga as integrações que aquela fase pediu. Ao gravar a passagem no fim, ele desliga. Os dois camadas se encostam aqui. Contexto decide o que a fase precisa. Ferramentas liga e desliga.

:::caso
fonte: quadro
p: Duas integrações são o exemplo clássico. Uma consulta documentação atualizada de bibliotecas. A outra conversa com um banco Postgres. Antes, as duas vinham ligadas de fábrica. Hoje, nenhuma das duas vem. No pedido de exemplo, se a fase de design quiser consultar a documentação de uma biblioteca, a integração liga só naquela fase.

:::prosa
p: O resultado prático é uma janela mais limpa e menos portas abertas. Uma fase de brainstorm não vê ferramentas de banco de dados. Uma fase de build vê só o que pediu. E quando o fluxo termina, nenhuma integração fica esquecida ligada no projeto. **O padrão é desligado.** Ligar é uma decisão da fase, registrada no pacote de contexto, que qualquer pessoa pode abrir e conferir.

:::chamada green | A regra desta camada | Integração extra **não vem de fábrica**. Liga quando a fase pede. Desliga quando a fase limpa.

:::leve
cor: green
frase: Betoneira se aluga no dia da laje, não se deixa ligada na garagem.

:::secao disco
num: 04
toc: No disco
kicker: Catálogo e interruptor
cor: gold
titulo: A recepção confere; a tomada liga.
intro: Em linguagem simples: um **catálogo** diz o que existe; um **interruptor** (`.mcp.json`) diz o que está **ligado agora** no Cursor. Integrações extras **nascem desligadas**.

:::imagine
cor: gold
cena: A lista de fornecedores autorizados na parede da recepção. Ligar a betoneira não é a recepcionista subindo na obra — é assinar o pedido e o eletricista plugar na tomada.

:::conceito
fonte: ferramentas
p: **Dois papéis.** O **registro** responde: “este pedido está no formato certo?” — e **para por aí**. O **editor** é quem lê o interruptor e **sobe** o serviço externo, se estiver ligado.
p: Integrações como **documentação ao vivo** (`context7`) ou **consulta a Postgres** (`postgres`) ficam num **catálogo** separado. No projeto novo, o interruptor começa **vazio**. O capítulo 2 **liga** o que a fase pediu ao **entrar** e **desliga** ao **limpar** a fase.

:::caso
fonte: capitulo
p: No **design** do relatório mensal, o pacote da fase pede consultar docs de biblioteca. O interruptor ganha só essa entrada. No **ship**, a fase limpa e o interruptor **esvazia** — nada fica plugado “por esquecimento”.

:::prosa
p: **Na planta:** o comando **`dispatch`** valida nome, pasta permitida, formato JSON, tamanho máximo e permissão extra para **escrita**. `{"ok": true}` significa **“pode tentar”**, não “já rodou”. CLI: `python -m config.tool_registry`.

:::tabela
cabecalho: O quê | Para que serve (leigo) | Onde fica
linha: Catálogo oficial | Lista das 9 ferramentas + regras | `config/contracts/tool-registry.yaml`
linha: Receitas MCP | Como ligar context7/postgres (IDE não lê direto) | `config/tool_registry/mcp_catalog.json`
linha: Interruptor do Cursor | O que está **ligado** agora | `.mcp.json` na raiz
linha: Lista da fase | O que **esta fase** pode usar | `context-manifest.yaml` (cap. 2)
linha: Conferência local | Testar um pedido sem executar | `tool_registry dispatch …`

:::tabela
cabecalho: Resposta do registro | Significado | Saída (técnico)
linha: Tudo certo | Pedido no formato | 0
linha: Tente de novo | Leitura falhou (passageiro) | 1
linha: Não pode | Formato errado ou escrita sem permissão | 2

:::fluxo
item: | purple | 1 | Fase pede | Contexto **liga** integração no `.mcp.json`
item: | accent | 2 | Crachá | Hook do cap. 2: tool na **lista da fase**?
item: | gold | 3 | Recepção | Registro: pedido **cabe no contrato**?
item: hot | green | 4 | Editor | **Executa** (se passou nos dois)
item: | silver | 5 | Fim | `clear-phase` **desliga** extras

:::trilho
item: A | Interruptor | Vazio por padrão — liga só o que a fase pediu.
item: B | Registro | Balança: pesa o pedido, não corta a carne.
item: C | Cap. 2 | Monta o **pacote por fase** **e** mexe no interruptor MCP.

:::prosa
p: Bloco **opcional** — como fica o interruptor depois de ligar documentação externa:

:::codigo
titulo: Trecho · `.mcp.json` após ligar context7 (ilustrativo)
lang: json
codigo: |
  {
    "mcpServers": {
      "context7": { "command": "npx", "args": ["-y", "@upstash/context7-mcp"] }
    }
  }

:::chamada cyan | Dois lugares | **Registro** = conferência de contrato (local, sem rede). **`.mcp.json`** = o que o Cursor lê para subir MCP. Perdido? Veja se a fase pediu a extra no manifesto e se o interruptor está vazio ou não.

:::chamada green | Com o cap. 2 | O **menu** do IDE continua mostrando tudo. O **crachá** nega fora da lista **com fase ativa**. O **registro** é outra camada — formato e permissão de escrita.

:::leve
cor: gold
frase: Conferir é texto e regra; executar continua sendo o editor.

:::secao antes
num: 05
toc: Setembro
kicker: Como era antes
cor: purple
titulo: Em setembro, havia ferramentas e freios, mas nenhum catálogo.
intro: O harness já usava muitas ferramentas. Só não tinha uma lista oficial do que cada uma fazia.

:::imagine
cor: purple
cena: Um condomínio onde cada morador tem uma cópia da chave do salão de festas. Funciona. Ninguém rouba nada. Mas se alguém perguntar quantas cópias existem e quem tem cada uma, a resposta é “acho que umas dez”.

:::conceito
fonte: deck
p: O deck de 17 de setembro de 2026 inventariava as ferramentas e os freios do harness, mas sem catálogo formal. A integração de documentação e a de banco de dados vinham carregadas o tempo todo, de forma fixa. O freio contra comandos perigosos já cobria famílias de comandos de terminal. A validação, a checagem de dados, a prova por tarefa e os hooks já existiam.
p: O alvo descrito no deck tinha três partes. Um registro, um conferente de pedidos e integrações sob demanda. O status era parcial. As três partes existem hoje.

:::caso
fonte: plano
p: No plano de evolução, ferramentas foi o sexto ciclo de construção, depois do contexto. A ordem não foi acaso. Para ligar uma integração “quando a fase pede”, é preciso antes existir algo que saiba qual fase está ativa e o que ela precisa. Esse algo é o módulo de contexto. Sem ele, não haveria quem pedisse.

:::prosa
p: Vale notar o que o deck **não** pedia. Não pedia que o harness escondesse ferramentas da tela do editor. Não pedia um agente vigiando o uso das ferramentas. E não pedia que o registro executasse nada. Essas três ausências continuam valendo. A camada cresceu exatamente na direção desenhada, sem inventar responsabilidades que ninguém tinha pedido.

:::leve
cor: purple
frase: Em setembro havia chaves espalhadas. Faltava o livro que diz quem tem cada uma.

:::secao hoje
num: 06
toc: Hoje
kicker: Quadro de 15 de outubro
cor: red
titulo: Forte, e com duas datas que não podem ser trocadas.
intro: O quadro marca ferramentas como **forte**. Para contar direito, é preciso saber o que mudou em dois dias de outubro.

:::imagine
cor: red
cena: Uma lei aprovada numa terça e corrigida na quinta. Quem ler só a de terça vai cumprir uma regra que já não vale. Quem ler só a de quinta não vai entender de onde veio a correção. As duas ficam no arquivo. Só a segunda manda.

:::conceito
fonte: quadro
p: A decisão de 13 de outubro de 2026 criou o registro, o teto de tamanho e as três formas de resposta. Mas ainda deixava as integrações ligadas o tempo todo. A decisão de 15 de outubro corrigiu esse ponto. Criou o catálogo à parte, fez o arquivo nascer vazio e encostou o registro no módulo de contexto.
p: As duas decisões continuam valendo, cada uma no seu pedaço. A primeira explica o conferente. A segunda explica o arquivo de integrações de hoje. Quem desenhar as integrações sempre ligadas está contando o dia 13, não o dia 15.

:::caso
fonte: capitulo
p: Um detalhe que costuma confundir. A lista de ferramentas que o editor mostra na tela continua a mesma. Isso vem de uma decisão da camada de contexto. O registro não esconde nada da tela. E quando há uma fase ativa, quem nega uma ferramenta fora da lista é o hook do contexto, não o registro. Os dois trabalham juntos, mas cada um tem sua tarefa.

:::prosa
p: Esta camada também fica separado do freio contra comandos perigosos, que veremos na última sessão. O freio olha comandos de terminal e decide se bloqueia, pede revisão ou pergunta. O registro olha pedidos de ferramenta e decide se cabem no contrato. **Um comando bloqueado pelo freio não é um pedido fora do formato.** As saídas não se misturam, e misturar os dois na explicação desfaz o desenho.

:::par
esquerda: green | Como contar | Conferente e sob demanda. | O registro confere e não executa. | Arquivo de integrações nasce vazio. | Liga na fase, desliga no fim. | A tela do editor não muda.
direita: red | Como não contar | Motor escondido. | O registro roda as ferramentas. | Integrações vêm ligadas de fábrica. | Ficam ligadas para sempre. | O registro esconde o menu.

:::leve
cor: red
frase: Dia 13 nasceu o conferente. Dia 15 as integrações passaram a nascer desligadas.

:::secao percurso
num: 07
toc: Um pedido
kicker: Do começo ao fim
cor: cyan
titulo: Um pedido de ferramenta, passo a passo.
intro: Juntando as peças, vale seguir **um único pedido** do pedido de exemplo, desde a fase que precisa até a limpeza no fim.

:::imagine
cor: cyan
cena: Uma encomenda pelo correio. Você preenche o formulário, o atendente confere peso e endereço, cola a etiqueta e despacha. O caminhão leva. No fim, o recibo volta para você. Cada pessoa fez uma parte. Ninguém fez tudo.

:::conceito
fonte: capitulo
p: Primeiro, a fase de design do relatório começa. O módulo de contexto monta o pacote e vê que essa fase pediu a integração de documentação de bibliotecas. Ele chama o comando que grava só essa integração no arquivo. Na próxima vez que o editor carrega o arquivo, ele liga o serviço. Agora o agente vê as ferramentas de documentação.
p: Segundo, o agente pede uma consulta. Antes de executar, o pedido passa pelas verificações. O hook do contexto confere se a ferramenta está na lista da fase ativa. O registro confere nome, local, formato e tamanho. Se tudo bate, o editor executa. Se não, o agente recebe uma recusa com motivo, no formato único.

:::caso
fonte: passo
p: Terceiro, a fase de design termina. O módulo de contexto grava a passagem e chama o comando que esvazia o arquivo de integrações. O editor deixa de oferecer as ferramentas de documentação. Quando a fase de build começar, ela monta o próprio pacote e liga só o que ela pediu. Se não pediu nada extra, nada liga.
p: Repare em quantas mãos o pedido passou. O módulo de contexto decidiu o que ligar. O editor ligou. O hook conferiu a fase. O registro conferiu o contrato. O editor executou. Nenhuma peça fez o trabalho da outra.

:::prosa
p: Agora imagine o mesmo pedido com uma ferramenta de escrita, como editar um arquivo ou rodar um comando no terminal. O caminho é igual, com uma diferença. O registro exige a marca de permissão extra. Sem ela, a resposta é “não pode”, com a saída dois. Curiosamente, a integração de banco do catálogo é marcada como leitura, porque consulta e não altera. Nada disso substitui a regra de segurança do projeto, que proíbe escrever em produção sem aprovação humana e uma decisão registrada. **A marca é um lembrete mecânico.** A aprovação continua sendo de uma pessoa.

:::fluxo
item: hot | cyan | 1 | Fase pede | O contexto liga a integração.
item: | accent | 2 | Hook | Confere a lista da fase.
item: | gold | 3 | Registro | Confere o contrato.
item: | green | 4 | Editor | Executa a ferramenta.
item: | silver | 5 | Fim da fase | O contexto desliga.

:::leve
cor: cyan
frase: Cada peça faz uma parte do pedido. Nenhuma faz tudo.

:::secao construcao
num: 08
toc: Como foi feito
kicker: A construção
cor: silver
titulo: Um conferente pequeno, sem rede, sem agente no meio.
intro: A camada segue o mesmo molde dos outros. Um contrato, um módulo, um documento curto e uma decisão escrita.

:::imagine
cor: silver
cena: A balança do açougue. Ela não corta a carne, não embala e não cobra. Só pesa, sempre do mesmo jeito, e mostra o número. Por ser tão simples, todo mundo confia nela.

:::conceito
fonte: plano
p: O registro é um módulo pequeno, que roda sem rede e não sobe processo. O catálogo inicial tem nove entradas, cada uma marcada como leitura ou escrita. O projeto que instala o harness recebe o contrato. Não recebe nenhum arquivo de estado, porque não há estado para guardar. O registro só confere.
p: Não existe um papel de “responsável pelas ferramentas”. Não há agente decidindo, em tempo real, se uma ferramenta pode ou não ser usada. As regras estão no contrato. O conferente aplica. A fase decide o que liga.

:::caso
fonte: capitulo
p: As decisões ficam numeradas como 011 e 020 na pasta de decisões do projeto. O catálogo de integrações fica num arquivo próprio, ao lado do módulo. O documento curto de consulta repete as duas frases mais importantes. A entrada não sobe processo. As integrações extras nascem desligadas.

:::prosa
p: Um exercício curto ajuda a fixar. Abra um projeto que acabou de instalar o harness e olhe o arquivo de integrações. Ele está vazio. Agora imagine uma fase que pede a integração de documentação. O arquivo passa a ter uma entrada. A fase termina e o arquivo esvazia de novo. **Se alguém esperar a integração de documentação ligada no projeto novo**, está com a imagem de setembro na cabeça.

:::chamada silver | E se eu quiser abrir no disco? | Três tabelas para **depois** da primeira leitura. A seção **04** deste capítulo já conta a história; aqui são caminhos de arquivo.

:::tabela
cabecalho: Ordem | Onde abrir | Em português claro
linha: 1 | Seção **04** deste guia | Interruptor + registro no dia a dia
linha: 2 | `docs/tool-registry-cheatsheet.md` | Folha de consulta de uma página
linha: 3 | `config/contracts/tool-registry.yaml` | Nove ferramentas, leitura vs escrita
linha: 4 | `config/tool_registry/` | Código do `dispatch` e extras MCP
linha: 5 | ADR **020** | Integrações **nascem desligadas**
linha: 6 | ADR **011** | Registro **não executa**
linha: 7 | ADR **007** (cap. 2) | Menu do IDE vs crachá de fase

:::tabela
cabecalho: Momento | Quem | O que acontece
linha: Enter da fase | Context-builder | Pode ligar MCP pedido (`extras-apply`)
linha: Pedido de tool | Hook cap. 2 + registro | Lista da fase **e** contrato
linha: Execução | Cursor / Claude | Sobe processo se interruptor ligado
linha: Fim / clear-phase | Context-builder | `extras-clear` → interruptor vazio

:::tabela
cabecalho: Não é tool-registry | Onde ir
linha: Comando shell perigoso | Freio agent-policies (cap. 8)
linha: Task pronta? | Evidence-gate (cap. 1)
linha: Passagem entre fases | Context-builder (cap. 2)
linha: Lição entre meses | Memory-gate (cap. 3)

:::trilho
item: 01 | Contrato | Formato, efeito e forma de falha de cada ferramenta.
item: 02 | Conferente | Diz sim ou não, sem executar. Decisão 011.
item: 03 | Sob demanda | Liga na fase, desliga no fim. Decisão 020.

:::leve
cor: silver
frase: Como a balança do açougue, o registro é confiável porque faz uma coisa só.

:::secao revisao
ritmo: fecho
num: 09
toc: Revisão
kicker: Três frases
cor: green
titulo: Se você explica cada uma com o pedido de exemplo, a sessão valeu.
intro: Não decore siglas. Guarde as **três verdades** dos cards, use o **+** se quiser cola, e feche o fluxo abaixo.

:::cards
item: accent | Verdade 01 | Toda ferramenta tem contrato. | O que recebe, se lê ou escreve, e como avisa que falhou.
item: gold | Verdade 02 | Conferir não é executar. | O registro diz se o pedido cabe. Quem sobe a ferramenta é o editor.
item: green | Verdade 03 | Extra nasce desligado. | A integração liga quando a fase pede e desliga quando a fase limpa.

:::prosa
p: **Desenhe de ferramentas** — um pedido no relatório mensal:

:::fluxo
item: | accent | 1 | Pedido | Agente quer consultar docs externos
item: | purple | 2 | Ligar | Design liga **só** context7 no interruptor
item: | gold | 3 | Conferir | Crachá (cap. 2) + registro (contrato)
item: hot | green | 4 | Executar | Editor roda — se passou
item: | silver | ↺ | Desligar | Ship limpa fase → interruptor **vazio** de novo

:::chamada cyan | Erro comum no desenho | Se a **recepção** (registro) também **executa**, o desenho está errado. Se integração veio **ligada de fábrica**, é imagem de **13/out** — hoje é **15/out** (nasce vazio).

:::checagem
item: Explicar, com a oficina do marceneiro, **por que ferramenta precisa de contrato**.
resp: Sem etiqueta e contorno, tudo na **mesma caixa** — perigo e ruído. Contrato = **o que entra**, **só lê ou escreve**, **como avisa erro** — previsível antes de agir.
item: Dizer as **três respostas** possíveis do registro e quando cada uma aparece.
resp: **Tudo certo** (0) — pedido válido. **Tente de novo** (1) — falha passageira ao ler arquivos. **Não pode** (2) — formato errado ou **escrita** sem permissão extra.
item: Explicar por que **conferir** é diferente de **executar**.
resp: **Registro** = balança/recepção — **sem rede**, não sobe processo. **Editor** = quem **liga MCP** e **roda** a tool. `ok: true` ≠ “já executou”.
item: Descrever o caminho de uma integração, de **desligada** a **ligada** e de volta.
resp: `.mcp.json` **vazio** → fase pede → **extras-apply** (via contexto) → Cursor carrega → uso → **clear-phase** / **extras-clear** → **vazio** outra vez.
item: Separar a decisão do **dia 13** da decisão do **dia 15**.
resp: **13/out (ADR 011):** nasce o **conferente**. **15/out (ADR 020):** integrações **não** vêm ligadas; catálogo à parte; contexto liga/desliga. Contar só 13 = extras sempre on.
item: Separar **registro**, **crachá de fase** e **freio de shell**.
resp: **Registro** = contrato/formato. **Crachá** (cap. 2) = tool fora da lista da fase. **Freio** (cap. 8) = comando Bash destrutivo — **saídas diferentes**, não misturar na explicação.
item: Dar um exemplo no **`relatorio-mensal`** em que **Postgres** não deveria ficar ligado o tempo todo.
resp: Relatório **só leitura** em dev — fase de brainstorm/design **não** precisa banco MCP ligado 24h. Liga **se** a fase pedir consulta; **desliga** no fim — padrão **sob demanda**.

:::linha
item: purple | 17 de setembro | O deck | Ferramentas e freios, sem catálogo.
item: gold | 13 de outubro | O conferente | Registro, teto e três respostas.
item: green | 15 de outubro | Sob demanda | Arquivo nasce vazio. Quadro marca forte.

:::leve
cor: green
frase: Na próxima sessão, como retomar sem repetir um estrago.
