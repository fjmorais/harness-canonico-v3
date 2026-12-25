---
formato: guia
titulo: Contexto
descricao: Guia de leitura da master class do Agent Harness. O que cada fase recebe para trabalhar, e por que mandar o repositório inteiro atrapalha.
dia: Sessão 2 de 8
papel: Contexto
rodape: Master class · Camada 2 · Contexto
fechamento: Contexto bom não é o maior possível. É o suficiente para a tarefa, com a passagem de quem veio antes.
fontes: Capítulo da master class em sketch/harness-master-class, quadro de 15 de outubro de 2026 e plano em sketch/harness-evolution, deck de 17 de setembro de 2026. As analogias e o pedido de exemplo são deste guia.
idioma: pt-BR
perfil: leitura-dark-factory
fonte: capitulo | estudo | sketch/harness-master-class/02-contexto.md
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: quadro | estudo | sketch/harness-evolution/README.md
fonte: passo | estudo | sketch/harness-evolution/passo-a-passo.md
fonte: deck | estudo | slide-deck/harness-evolution-completo/outline.md
fonte: contexto | estudo | docs/context-builder-cheatsheet.md
fonte: spec | estudo | docs/context-builder.md
fonte: memoria | estudo | docs/memory-gate-cheatsheet.md
fonte: orquestracao | estudo | sketch/harness-master-class/roteiros/01-orquestracao.md
fonte: adr007 | estudo | docs/adr/007-kernel-context-builder.md
fonte: adr013 | estudo | docs/adr/013-hooks-ide-memory-context.md
fonte: adr016 | estudo | docs/adr/016-context-sessao-handoff.md
---

:::hero
camada: 2
tag: Master class · Agent Harness
eyebrow: Guia de leitura · Camada 2 de 8
titulo: Contexto não é despejar tudo.
destaque: É montar a mala certa.
lede: No [camada 1](../html/01-orquestracao.html), o pedido **`relatorio-mensal`** ganhou ordem — quem entra, quem sai, recibo e painel. Agora a pergunta muda. **O que cada fase leva na mala antes de trabalhar?** Um agente que recebe o repositório inteiro em toda conversa não fica mais esperto. Fica mais distraído.
citacao: Contexto é ouro. Ouro demais vira ruído.
glosa: A camada está forte no quadro de 15 de outubro. A camada de significado do negócio ainda não começou.
papel: Contexto
lentes: Quem prepara a tarefa e quem recebe a passagem
limite: Sem confundir esta camada com a memória nem com a ontologia.
leitura: Continua a história do pedido de exemplo. Leia na ordem. Cada capítulo usa o anterior.
ritmo: purple | O fio | continua o mesmo pedido de exemplo
ritmo: gold | Imagine | a cena, em linguagem de todo dia
ritmo: accent | Por dentro | a ideia, sem jargão
ritmo: cyan | Na planta | o harness de verdade
ritmo: green | Leve daqui | uma frase

:::secao problema
num: 01
toc: O problema
kicker: Por que existe
cor: cyan
titulo: Quem leva a casa inteira na viagem não acha o passaporte.
intro: A janela de um modelo tem limite. Tudo que entra nela compete pela atenção. **Mais texto não é mais entendimento.**

:::imagine
cor: cyan
cena: Você vai viajar três dias. Pode levar a mala pequena com o que precisa, ou pode levar o armário inteiro, por via das dúvidas. Com o armário, você chega cansado, procura a escova de dentes por meia hora e esquece o passaporte embaixo dos casacos de inverno.

:::conceito
fonte: capitulo
p: Contexto é o **pacote da tarefa**. É tudo o que o agente lê antes de começar. As regras do projeto, os documentos de conhecimento, o combinado das fases anteriores e as ferramentas que ele pode usar. Quando esse pacote é o repositório inteiro, o agente gasta atenção com o que não importa, mistura instruções que não valem para aquela fase e erra com muita confiança.
p: A camada de contexto existe para responder três perguntas antes de cada fase. O que entra? O que fica de fora? E o que a fase anterior deixou de passagem para esta? A resposta vira um arquivo, escrito antes do trabalho começar.

:::caso
fonte: plano
p: No pedido de exemplo, o relatório novo, a fase de define não precisa ler o guia de engenharia de dados inteiro, nem as decisões de segurança de nuvem, nem os agentes de Spark. Precisa do que foi combinado no brainstorm, das regras de definição de pronto e do documento que ensina a escrever critérios testáveis. O resto pode esperar.

:::prosa
p: Existe uma tentação forte de mandar tudo, porque parece mais seguro. Se o agente tiver acesso a tudo, nunca vai faltar nada. Na prática acontece o contrário. Uma regra de dados que vale para pipelines aparece no meio de uma conversa sobre interface, e o agente tenta aplicá-la. Um documento antigo contradiz um novo, e o agente escolhe o errado. **Contexto é uma escolha, e escolher é um trabalho.** O harness transforma esse trabalho num passo da fase, em vez de deixá-lo para o improviso.

:::leve
cor: cyan
frase: Cada fase leva a mala dela, não o armário da casa.

:::secao gestos
num: 02
toc: Quatro gestos
kicker: O modelo mental
cor: accent
titulo: Anotar, escolher, compactar e separar.
intro: O harness organiza o contexto em **quatro gestos**. Os nomes são em inglês, porque é assim que a literatura chama. A ideia é de todo dia.

:::imagine
cor: accent
cena: Uma mudança de apartamento bem feita. Você anota o que vai em cada caixa. Escolhe o que vai para a casa nova e o que fica. Compacta as roupas em sacos a vácuo. E separa as caixas por cômodo, para a cozinha não chegar misturada com o quarto.

:::conceito
fonte: capitulo
p: **Write**, anotar, é gravar fora da conversa o que precisa sobreviver a ela. Decisões, pendências, o próximo passo. **Select**, escolher, é decidir quais documentos, quais regras e quais ferramentas entram nesta fase. **Compress**, compactar, é resumir a passagem entre fases num texto curto, em vez de reenviar a conversa inteira. **Isolate**, separar, é garantir que cada sessão, cada fase e cada tarefa tenham o próprio pacote, sem vazar para a vizinha.
p: Os quatro gestos estão descritos num documento do projeto e são executados por um módulo pequeno, que não usa modelo de linguagem. Ele só lê um contrato e monta arquivos. É uma escolha deliberada. Se o pacote de contexto fosse montado por outro modelo, ninguém conseguiria repetir a montagem nem conferir por que algo entrou.

:::caso
fonte: passo
p: O módulo se chama context-builder e tem dois comandos. Um **monta** o pacote de uma fase, chamado manifesto. O outro **grava** a passagem da fase, chamada handoff. Os dois arquivos ficam na pasta do projeto, um ao lado do outro. Se a pasta do outro ambiente, Claude ou Cursor, existir, a mesma chamada grava a cópia lá também.

:::prosa
p: O manifesto parece um arquivo de configuração, mas a melhor forma de lê-lo é como uma **lista de compras assinada**. Diz quais documentos de conhecimento a fase lê, quais habilidades pode acionar, quais ferramentas pode usar e quais fontes deve consultar. Quando uma fase sai estranha, a primeira pergunta deixa de ser “o que o agente estava pensando?” e passa a ser “o que estava na lista?”. A segunda pergunta tem resposta no disco. A primeira, nunca teve.
p: Repetir a montagem também importa. Duas pessoas que montam o pacote da mesma fase, no mesmo projeto, recebem o mesmo pacote. Gravar de novo substitui a versão anterior, em vez de empilhar cópias. Se o caminho do projeto não existe, ou se a fase pedida não existe, o módulo para com erro e não grava nada pela metade.

:::cards
item: cyan | Write | Anotar | O que precisa sobreviver à conversa vai para um arquivo.
item: accent | Select | Escolher | Só os documentos, regras e ferramentas desta fase.
item: gold | Compress | Compactar | A passagem é um resumo, não a conversa inteira.
item: green | Isolate | Separar | Cada sessão, fase e tarefa com o próprio pacote.

:::leve
cor: accent
frase: Quatro gestos simples, feitos sempre do mesmo jeito, sem modelo no meio.

:::secao passagem
num: 03
toc: A passagem
kicker: O handoff
cor: gold
titulo: Ninguém assume o plantão sem ouvir quem sai.
intro: Desde a fase 1, o harness **se recusa** a montar o pacote se a fase anterior não deixou a passagem escrita.

:::imagine
cor: gold
cena: A troca de plantão num hospital. A enfermeira que sai não vai embora sem passar o caso. Quem está em observação, o que foi dado, o que ficou pendente. Quem chega lê a folha antes de entrar no quarto. Se a folha não existir, o plantão não começa às cegas. Alguém vai atrás.

:::conceito
fonte: capitulo
p: O handoff é a folha de plantão entre fases. Ao sair de cada fase, o agente grava o que foi decidido, o que ficou pendente, quais arquivos importam e qual é o próximo passo. Essa gravação acontece no fim do brainstorm, do define, do design, do build e do ship.
p: A regra nova, e talvez a mais importante desta camada, é a recusa. A partir da fase 1, o módulo não monta o pacote se a passagem da fase anterior não existir. O agente não pode começar o define fingindo que sabe o que o brainstorm decidiu. Ou a folha existe, ou o trabalho para e alguém vai buscá-la.

:::caso
fonte: quadro
p: No pedido de exemplo, o brainstorm termina e grava a passagem. Relatório mensal, uma linha por cliente, nada de escrever no banco de produção. Quando o define começa, o módulo lê essa passagem e monta o pacote. Se alguém apagasse o arquivo e tentasse começar o define, o módulo responderia com erro e não gravaria nada.
p: Uma segunda passagem, mais curta, ainda é feita de outro jeito. Existe uma ferramenta antiga, chamada handoff, que resume uma conversa para outro agente continuar. Ela continua existindo. A nova, context-handoff, só aciona a gravação da fase. Os nomes se parecem. Os papéis não.

:::chamada gold | Por que recusar | Montar o pacote sem a passagem anterior parece ajudar. Na verdade, deixa o agente inventar o que foi combinado. **A recusa protege a próxima fase de começar de uma suposição.**

:::leve
cor: gold
frase: Sem a folha de plantão, o próximo turno não começa.

:::secao disco
num: 04
toc: No disco
kicker: Manifesto e plantão
cor: gold
titulo: O pacote da fase é arquivo, não conversa.
intro: O slug **`relatorio-mensal`** (fictício) usa os mesmos caminhos de qualquer projeto SDD. Com `.cursor/projetos/` presente, cada `write` e `render` espelha a cópia.

:::imagine
cor: gold
cena: A enfermeira não leva na cabeça o que o turno anterior falou. Ela pega a pasta na mesa: folha de plantão, lista de exames autorizados, crachá de quais portas abrir hoje.

:::conceito
fonte: contexto
p: O **context-builder** não usa modelo. Dois comandos bastam. **`render`** monta o pacote da fase (manifesto + leitura obrigatória do handoff anterior). **`write`** grava a passagem ao sair da fase. Se a fase anterior não deixou handoff, o render **sai com erro** — a partir da fase 1.
p: A fase ativa da sessão fica em `.harness/context/active-phase` (local, gitignored). Sessões paralelas usam `.harness/context/sessions/{id}.yaml`. Isso separa o crachá de ferramentas entre duas conversas abertas.

:::caso
fonte: capitulo
p: O define do relatório mensal roda `render --phase 1` e lê `.claude/projetos/relatorio-mensal/HANDOFF.md` do brainstorm. Ao terminar, `write --phase 1` substitui o handoff e acrescenta histórico. O design entra com `render --phase 2` — só funciona se a folha do define existir.
p: Trate **`render`** como “**o que ler agora**” (enter) e **`write`** como “**o que deixar para o próximo**” (exit). São subcomandos de `python -m config.context_builder`, não texto que você cola no chat.

:::tabela
cabecalho: Arquivo | Papel
linha: `.claude/projetos/{slug}/context-manifest.yaml` | Lista KB, skills, tools e sources (select) — **só paths**, sem colar corpo de KB.
linha: `.claude/projetos/{slug}/HANDOFF.md` | Plantão: quatro seções fixas (decisões, pendências, arquivos, próximo passo).
linha: `.claude/projetos/{slug}/HANDOFF-HISTORICO.md` | Cada gravação, sem apagar as anteriores.
linha: `config/contracts/context-builder.yaml` | Defaults das fases 0–4 (contrato versionado).
linha: `.harness/context/active-phase` | Fase ativa local para o hook de tools (gitignored).
linha: `tasks/{slug}/NN-*.md` | Opcional: `## Context` na task **estreita** tools na fase 3.

:::tabela
cabecalho: Fase | Enter (`render`) | Exit (`write`) | Handoff exigido?
linha: 0 · Brainstorm | `--phase 0` | `--phase 0` | Não.
linha: 1 · Define | `--phase 1` | `--phase 1` | Sim — handoff da fase 0.
linha: 2 · Design | `--phase 2` | `--phase 2` | Sim — handoff da fase 1.
linha: 3 · Build | `--phase 3 --task tasks/…/01-….md` | handoff ao fechar lote/task | Sim — handoff 2; prefetch memória é source separada (fail-soft).
linha: 4 · Ship | `--phase 4` | `--phase 4` + `clear-phase` | Sim — handoff da fase 3.

:::fluxo
item: hot | gold | 0 | Brainstorm | **Exit:** `write --phase 0` → `HANDOFF.md`
item: | accent | 1 | Define | **Enter:** `render --phase 1` (recusa se handoff 0 ausente)
item: | cyan | 2 | Design | **Enter:** `render --phase 2` · **Exit:** `write --phase 2`
item: | gold | →3 | /to-tasks | Fora do context-builder — cria `tasks/` (camada 1)
item: | green | 3 | Build | **Enter:** `render --phase 3 --task …` · prefetch memória no manifesto
item: | purple | 4 | Ship | **Enter:** `render --phase 4` · **Exit:** `write` + **`clear-phase`**

:::trilho
item: A | Manifesto | `context-manifest.yaml` = lista assinada do que a fase pode ler e acionar.
item: B | Plantão | `HANDOFF.md` = compress — a conversa não viaja; o arquivo sim.
item: C | Ponte | Orquestração diz **quem** chama o agente; contexto diz **o que** entra na mala.

:::conceito
fonte: spec
p: **`render`** grava o manifesto e, da fase 1 em diante, confirma o handoff anterior. Handoff ausente ou de fase errada → exit **1**, nada gravado. **`write`** exige quatro strings não vazias; substitui `HANDOFF.md` e append no histórico. **Sem LLM** nos dois.

:::codigo
titulo: Simulação · janela do chat (define após brainstorm)
lang: transcript
codigo: |
  ┌─ Você ─────────────────────────────────────────────────────────────
  │ harness-define
  └────────────────────────────────────────────────────────────────────
  ┌─ Agente · harness-define ───────────────────────────────────────────
  │ (enter) python -m config.context_builder render --slug relatorio-mensal --phase 1
  │ Lê HANDOFF.md · monta context-manifest.yaml da fase 1
  │ … grill … 01-grill.md …
  │ (exit) python -m config.context_builder write --slug relatorio-mensal --phase 1 \
  │   --decisoes "…" --pendencias "…" --arquivos "01-grill.md" --proximo "harness-design"
  └────────────────────────────────────────────────────────────────────

  ┌─ Você ─────────────────────────────────────────────────────────────
  │ harness-design
  └────────────────────────────────────────────────────────────────────
  ┌─ Agente · harness-design ───────────────────────────────────────────
  │ render --phase 2  ← exit 1 se o handoff do define sumiu
  └────────────────────────────────────────────────────────────────────

:::codigo
titulo: Simulação · terminal (padrão por fase)
lang: bash
codigo: |
  SLUG=relatorio-mensal

  python -m config.context_builder render --slug "$SLUG" --phase 1

  python -m config.context_builder write --slug "$SLUG" --phase 1 \
    --decisoes "Uma linha por cliente; só leitura em dev." \
    --pendencias "Nenhuma" \
    --arquivos "01-grill.md" \
    --proximo "harness-design com 02-prd.md"

  python -m config.memory_gate prefetch --slug "$SLUG" || true
  python -m config.context_builder render --slug "$SLUG" --phase 3 \
    --task tasks/relatorio-mensal/01-export.md

  python -m config.context_builder clear-phase

:::codigo
titulo: Trecho · HANDOFF.md (forma real, fictício)
lang: markdown
codigo: |
  ## Decisões tomadas
  - Relatório: uma linha por cliente por mês; sem escrita em produção.
  ## Pendências
  - Nenhuma.
  ## Arquivos alterados
  - `.claude/projetos/relatorio-mensal/01-grill.md`
  ## Próximo passo
  Abrir `harness-design` e produzir `02-prd.md`.

:::codigo
titulo: Trecho · context-manifest.yaml (fase 3, ilustrativo)
lang: yaml
codigo: |
  phase: 3
  slug: relatorio-mensal
  kb:
    - .claude/kb/testing/index.md
  skills:
    - .claude/skills/gen-tests/SKILL.md
  tools:
    - Read
    - Write
    - Edit
    - Bash
    - TodoWrite
  sources:
    - python -m config.memory_gate prefetch --slug relatorio-mensal

:::codigo
titulo: Trecho · task estreita tools (`## Context` na task)
lang: markdown
codigo: |
  # Task 01-export
  ## Context
  tools:
    - Read
    - Bash

:::chamada cyan | Dois lugares | **Chat** = agente chama render/write. **Terminal** = você repete para debug. Perdido? `HANDOFF.md` + `context-manifest.yaml` — não reabra o chat inteiro.

:::chamada green | Ponte com a camada 1 | Pular o define ainda é possível na orquestração; aqui o **`render --phase 2`** para se o handoff 1 não existir. Recibo e painel são outras autoridades.

:::leve
cor: gold
frase: Sem HANDOFF no disco, a próxima fase não monta a mala.

:::secao portas
num: 05
toc: O crachá
kicker: Ferramentas da fase
cor: green
titulo: O menu mostra tudo. O crachá só abre algumas portas.
intro: Além de documentos, o pacote diz **quais ferramentas** a fase pode usar. Aqui mora um detalhe que confunde muita gente.

:::imagine
cor: green
cena: Um hotel. No elevador, o painel mostra todos os andares, inclusive a cobertura e a casa de máquinas. Você pode apertar qualquer botão. Mas o seu cartão só faz o elevador subir até o seu andar e até a academia. O painel não esconde nada. O cartão decide.

:::conceito
fonte: capitulo
p: Cada fase tem uma lista de ferramentas permitidas. O brainstorm não precisa de uma ferramenta que escreve no banco. O build talvez precise. Quando uma fase está ativa, uma verificação automática, chamada hook, roda antes de cada uso de ferramenta. Se a ferramenta não está na lista da fase, o uso é **negado**.
p: O detalhe que confunde. A lista que aparece na tela do editor continua mostrando **todas** as ferramentas. O harness não esconde o menu. Ele nega a execução. Quando nenhuma fase está ativa, por exemplo numa conversa solta fora do fluxo, nada é negado.

:::caso
fonte: passo
p: Cada sessão guarda a própria fase. Se você tem duas conversas abertas, uma no define e outra no build, cada uma usa a lista dela. No encerramento do fluxo, um comando limpa a fase ativa, para que ela não vaze para a conversa seguinte.

:::prosa
p: Por que não esconder o menu de uma vez? Porque o menu é do editor, não do harness. Claude e Cursor mostram as ferramentas do jeito deles, e o harness não manda nessa tela. O que o harness controla é o momento logo antes da execução. É ali que o hook confere a lista da fase e decide. Na prática, o agente às vezes tenta usar uma ferramenta que vê no menu e recebe uma negativa com o motivo. Isso não é defeito. **É o cartão funcionando no elevador.**

:::par
esquerda: green | Como contar | O cartão decide. | A tela mostra tudo. | Com fase ativa, a execução fora da lista é negada. | Sem fase ativa, nada é negado. | No fim, a fase é limpa.
direita: red | Como não contar | O menu some. | O editor esconde as ferramentas. | Toda chamada é bloqueada sempre. | A fase continua ativa para sempre. | O bloqueio vale fora do fluxo.

:::codigo
titulo: Trecho · negação do hook (forma ilustrativa)
lang: text
codigo: |
  Tool "Write" blocked: not in effective tool list for active phase 3
  (manifesto + task ## Context). Menu do IDE continua mostrando Write.

:::leve
cor: green
frase: A lista orienta, o hook nega, e só quando há fase ativa.

:::secao antes
num: 06
toc: Setembro
kicker: Como era antes
cor: purple
titulo: Em setembro, o contexto era registrado, não montado.
intro: Os ingredientes já estavam na despensa. Ninguém ainda separava a porção de cada prato.

:::imagine
cor: purple
cena: Uma despensa bem organizada, com etiqueta em cada pote. Mas cada cozinheiro pegava o que achava necessário, do jeito que lembrava. Às vezes faltava sal. Às vezes vinha sal duas vezes.

:::conceito
fonte: deck
p: O deck de 17 de setembro de 2026 descrevia um harness que já **registrava** contexto. Existiam os documentos principais do projeto, as regras, vinte e um documentos de conhecimento lidos só quando necessários, uma sincronização de contexto no fechamento e a ferramenta antiga de handoff. Tudo isso continua existindo.
p: O que faltava era **montar**. Não havia um pacote por fase, nem passagem obrigatória entre fases, nem escolha de quais ferramentas cada fase usa. O status era parcial. O alvo desenhado no deck era exatamente o que hoje existe. Manifesto por fase, passagem de projeto e seleção de conhecimento, memória e ferramentas.

:::caso
fonte: plano
p: No plano de evolução, contexto foi o segundo ciclo de construção. Veio logo depois da memória. Faz sentido. Primeiro o harness aprendeu a guardar o que não pode esquecer. Depois aprendeu a escolher o que carregar agora.

:::prosa
p: Contexto e memória parecem a mesma coisa, e é bom separá-los cedo. **Memória escolhe o que não esquecer.** Ela guarda lições de uma sessão para as próximas. **Contexto escolhe o que carregar agora.** Ele monta o pacote desta fase. Os dois conversam num ponto só. Na fase de build, o pacote de contexto traz um trecho de texto vindo da memória, com as lições daquele projeto. Mas o módulo de contexto não chama o módulo de memória. Cada um faz o seu trabalho, e o trecho entra como texto, sem que um dependa do outro para funcionar.

:::leve
cor: purple
frase: A despensa já existia. Faltava alguém montar a porção de cada fase.

:::secao hoje
num: 07
toc: Hoje
kicker: Quadro de 15 de outubro
cor: red
titulo: Forte, e com um cômodo que ainda não foi construído.
intro: O quadro de 15 de outubro marca contexto como **forte**. Uma coisa que muita gente espera encontrar aqui ainda não existe.

:::imagine
cor: red
cena: Uma biblioteca nova, bem catalogada, com empréstimo funcionando. Mas a seção que explica o vocabulário próprio da cidade, as palavras que só os moradores usam, ainda está com a porta fechada e uma placa de “em breve”.

:::conceito
fonte: quadro
p: Forte significa que os quatro gestos funcionam, que a passagem é obrigatória a partir da fase 1, que cada sessão guarda a própria fase e que o hook nega ferramentas fora da lista. Isso é comportamento real, não intenção.
p: O que não está aqui é a **ontologia do negócio**. É a camada que explicaria o que as palavras significam para aquele negócio específico. O que é um cliente ativo, quando uma venda vira receita. O plano chama essa camada de Loop 8. Ela **não começou**. Não há documento de conhecimento nem ferramenta para ela. Quem disser que o módulo de contexto já cobre o significado do negócio está adiantando um cômodo que não foi construído.

:::caso
fonte: capitulo
p: Existe também um descompasso de documentação. O plano e o inventário, em trechos antigos, dizem que a decisão 013 não existe. Ela existe, e trata da fase ativa e do hook. Não é a ontologia. Esta sessão registra o descompasso e não reescreve aqueles documentos.
p: No pedido **`relatorio-mensal`**, a recusa do contexto **não** substitui a trava de orquestração: alguém ainda pode tentar pular fase no chat. Mas o **`render`** da fase seguinte para sem handoff — e o ship continua cobrando recibo (camada 1).

:::prosa
p: Um último cuidado, que vale para quase todos os camadas. Gravar a passagem com sucesso **não prova** que ela não tem dado pessoal. O módulo não procura CPF nem e-mail no texto. Se a pessoa escrever um dado sensível na passagem, ele vai junto. A responsabilidade continua com quem escreve, e a regra de segurança do projeto continua valendo por cima de tudo.

:::par
esquerda: green | Como contar | Forte, com ressalva. | Pacote, handoff e hook funcionam. | Loop 8 (ontologia) fora do escopo. | Memória é outra camada. | Write exit 0 ≠ sem PII.
direita: red | Como não contar | Contexto = significado do negócio. | O hook esconde tools do menu. | Memória e contexto são a mesma coisa. | Render prova que não há PII. | Recusa de handoff impede pular fase SDD.

:::leve
cor: red
frase: O pacote funciona. O dicionário do negócio ainda não foi escrito.

:::secao construcao
num: 08
toc: Como foi feito
kicker: A construção
cor: silver
titulo: Três decisões, uma em cima da outra.
intro: A camada foi montado em camadas. Cada decisão acrescentou um pedaço sem apagar o anterior.

:::imagine
cor: silver
cena: Uma escada construída degrau por degrau. Primeiro o degrau que existe. Depois o corrimão. Depois a luz que acende quando alguém pisa. Cada peça faz sentido sozinha. Juntas, a escada fica segura.

:::conceito
fonte: plano
p: A primeira decisão, de 11 de outubro de 2026, criou o módulo. Dois comandos, montar e gravar, sem modelo de linguagem, e sem depender do módulo de memória. A segunda, de 14 de outubro, gravou a fase ativa e criou o hook que nega ferramentas fora da lista. A terceira, no mesmo dia, tornou a passagem anterior obrigatória, separou a fase por sessão e passou a limpar a fase no encerramento.
p: Quem contar só a primeira decisão descreve um pacote sem porta. Quem contar só a segunda descreve uma porta sem folha de plantão. A história completa é a sequência. Pacote, depois fase ativa, depois passagem obrigatória e limpeza no fim.

:::caso
fonte: capitulo
p: O projeto que instala o harness recebe o módulo e o contrato. Não recebe nenhum arquivo de estado inicial, porque a fase ativa nasce vazia. Não há um papel de “responsável pelo contexto”. As decisões ficam numeradas como 007, 013 e 016 na pasta de decisões do projeto.

:::painel
kicker: E se eu quiser abrir no disco?
cor: silver
p: A tabela da seção **No disco** é o mapa de estudo. Depois, no canônico: `docs/context-builder.md`, `docs/context-builder-cheatsheet.md`, contrato `config/contracts/context-builder.yaml`, pacote `config/context_builder/`, skill `context-handoff`, ADRs **007**, **013** e **016**.
p: Wiring nos agentes: `harness-define` / `harness-design` / `harness-build` / `harness-ship` — enter `render`, exit `write`; ship chama `clear-phase`. Skill antiga **`handoff`** (resumo de conversa) ≠ **`context-handoff`** (só grava plantão de fase).

:::trilho
item: 01 | Pacote | Montar e gravar, sem modelo. Decisão 007.
item: 02 | Porta | Fase ativa e hook que nega. Decisão 013.
item: 03 | Plantão | Passagem obrigatória e limpeza no fim. Decisão 016.

:::leve
cor: silver
frase: A camada cresceu em três degraus. Contar só um deixa a escada incompleta.

:::secao revisao
ritmo: fecho
num: 09
toc: Revisão
kicker: Três frases
cor: green
titulo: Se você explica cada uma com o pedido de exemplo, a sessão valeu.
intro: Não decore os comandos. Guarde as três ideias, use o acordeão **+** para conferir, e guarde a linha do tempo.

:::cards
item: cyan | Verdade 01 | Menos é melhor. | Cada fase leva a mala dela. O repositório inteiro atrapalha.
item: gold | Verdade 02 | Sem passagem, sem fase. | A partir da fase 1, o pacote não é montado sem a folha anterior.
item: green | Verdade 03 | O menu não some. | Com fase ativa, o hook nega a execução. A tela continua mostrando tudo.

:::chamada purple | Desenhe de memória | Uma fila de cinco fases SDD: **0 brainstorm** (`harness-brainstorm`) → **1 define** (`harness-define`) → **2 design** (`harness-design`) → **3 build** (`harness-build`, depois de `/to-tasks`) → **4 ship** (`harness-ship`). Entre cada par, uma folha de plantão (`HANDOFF.md`). Antes de cada fase, uma mala (`context-manifest.yaml`) e um cartão de ferramentas. Ao lado, uma porta fechada: **Loop 8** (ontologia do negócio) — ainda não começou.

:::checagem
item: Explicar, com a mala de viagem, **por que mandar tudo atrapalha**.
resp: Tudo na janela **compete por atenção**. Repositório inteiro = regras e docs de outras fases **misturados**; o agente aplica o errado com confiança. **Contexto é escolha** — mala da fase, não o armário.
item: Dar um exemplo de cada um dos **quatro gestos** (write, select, compress, isolate).
resp: **Write:** `write` grava `HANDOFF.md`. **Select:** `render` + contrato → `context-manifest.yaml`. **Compress:** handoff substitui reenviar o chat. **Isolate:** pacote por fase/sessão; `clear-phase` no fim; prefetch memória só como texto na fase 3.
item: Dizer **quando** o harness se recusa a montar o pacote.
resp: **`render` da fase ≥ 1** sem handoff válido da fase anterior (ausente ou fase errada) → **exit 1**, manifesto não gravado. Também: slug inválido, path de KB/skill/task ausente, tool na task fora do permitido.
item: Explicar a diferença entre **esconder o menu** e **negar a execução**.
resp: O **IDE mostra todas** as tools. Com **fase ativa**, o **hook preToolUse** nega a execução se o nome não estiver na lista efetiva (manifesto + estreita da task). **Sem fase ativa**, nada é negado. **`clear-phase`** tira o crachá.
item: Separar esta camada da **ontologia do negócio**, que não começou.
resp: **Context-builder** monta KB/skills/tools/sources **técnicos** por fase. **Loop 8 / ontologia** = vocabulário do negócio (cliente ativo, receita…) — **não iniciado**; não confundir com manifesto.
item: Separar **memória** desta camada, com um exemplo no **`relatorio-mensal`**.
resp: **Memória** = o que **não esquecer** entre sessões (`memory_gate`, `.harness/memory/`). **Contexto** = o que **carregar agora**. No build, prefetch entra como **linha no manifesto**; os módulos **não se importam** — fail-soft separado.
item: Diferenciar a skill **`handoff`** da **`context-handoff`**.
resp: **`handoff`** antiga: resume conversa para outro agente. **`context-handoff`**: só roteia o **`write`** do plantão SDD (quatro seções no slug). Nomes parecidos; **papéis diferentes**.

:::linha
item: purple | 17 de setembro | O deck | Contexto registrado, ainda não montado.
item: cyan | 11 de outubro | O módulo | Montar e gravar, sem modelo.
item: gold | 14 de outubro | Porta e plantão | Fase ativa, hook e passagem obrigatória.
item: green | 15 de outubro | O quadro | Forte. O Loop 8 segue fora.

:::leve
cor: green
frase: Na próxima sessão, o que o harness guarda para não esquecer.
