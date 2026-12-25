---
formato: guia
titulo: Arqueólogo
descricao: Guia de leitura de exemplo no estilo visual do Bootcamp Dark Factory, gerado em português.
dia: Dia 1
papel: Arqueólogo
rodape: Dia 1 · Arqueólogo
fechamento: O trabalho de amanhã começa melhor quando o entendimento de hoje não depende da memória de quem estava na sala.
fontes: Guia de exemplo produzido a partir do roteiro markdown da skill make-slide-bootcamp-style.
idioma: pt-BR
---

:::hero
tag: Agentic Engineering Bootcamp · Dia 1
eyebrow: Guia de leitura · Onboard e Arqueólogo
titulo: Antes de construir,
destaque: descubra o que é verdade.
lede: O primeiro dia muda a ordem do trabalho. Você não começa escrevendo código — começa **entendendo o sistema, a dor, a restrição e a prova**.
citacao: Verde não é o objetivo. Verde pelo motivo certo é.
glosa: A regra que amarra o dia — sucesso sem prova não é sucesso.
papel: Arqueólogo
lentes: Arquiteto de soluções e engenheiro de IA
limite: Capture, depois Intent. Sem código de produto.

:::secao conceito
num: 01
toc: Conceito
kicker: O modelo mental
titulo: Dark Factory não é “o modelo escrevendo código”.
intro: É uma forma de **compilar intenção em trabalho executável**, com contexto, contrato, prova e limite.
p: A autonomia vem depois da verificabilidade. O agente avança quando aquilo que produziu **pode ser julgado** por algo que não é a própria resposta.
p: O harness é o sistema em volta do modelo — o que ele lê, o que não pode escrever, qual eval precisa passar e **onde a evidência fica registrada**.

:::cards
item: purple | Intenção | O que o negócio precisa? | Dor, objetivo e definição de DONE antes da stack.
item: cyan | Harness | O que o agente pode fazer? | Contexto explícito, cerca de escrita e evidência persistente.
item: green | Prova | Como sabemos que está certo? | O resultado é julgado por contrato e eval. O disco guarda o recibo.

:::trilho
item: 01 | Context | Fontes relevantes para a tarefa — não o repositório inteiro por reflexo.
item: 02 | Fence | Caminhos permitidos, arquivos só de leitura e condição explícita de parada.
item: 03 | Eval | Um juiz executável, de preferência independente da implementação.

:::chamada gold | Regra para lembrar | **Defina correto antes de construir.** Se o critério só aparece depois, o agente otimiza para parecer certo.

:::secao fluxo
num: 02
toc: Fluxo
kicker: A espinha
cor: gold
titulo: Converge coordena. Os passes certos entram na hora certa.
intro: No Dia 1 o trabalho efetivo para em **Capture e Intent**. O resto do mapa é o que vem depois.
p: Converge não gera código de produto. Ele governa artefatos e gates. O agente escreve rascunhos; **o pipeline decide quando algo pode seguir**.

:::fluxo
item: hot | gold | P0 | Capture | Compila o drop em BRD — ou encerra barato.
item: hot | gold | P1 | Intent | Transforma o BRD em especificação que responde ao brief.
item: | accent | P2 | Structure | O que é verdade, sem antecipar implementação.
item: | orange | P5 | Tasking | Uma folha atômica e um eval.
item: | green | P8 | Loop | tentativa, eval, aprendizado, repetição.

:::tabela
cabecalho: Pergunta | Arquiteto de soluções | Engenheiro de IA
linha: O que é correto? | Define requisito, restrição e DONE. | Transforma isso em eval e guardrail.
linha: O que é prova? | Conformidade com a fonte. | Recibo, teste e evidência em disco.

:::secao revisao
num: 03
toc: Revisão
kicker: Como revisar a aula
cor: cyan
titulo: O dia em uma sequência de investigação.
intro: Use a linha do tempo para voltar ao vídeo de forma seletiva.

:::linha
item: cyan | ≈ 00:27 → 00:42 | Setup do ambiente | Git, Docker, Make e Python. A máquina local vira um ambiente reproduzível.
item: gold | ≈ 00:50 → 00:57 | Mapa dos frameworks | Converge, SeamWise, Task-Spec e Brief-Spec como peças da fábrica.
item: green | ≈ 01:10 → 01:40 | A planta e o recibo | Um caso mínimo atravessa o sistema e o receipt fica em disco.

:::par
esquerda: green | Prova | O que “funcionou” quer dizer? | **Runtime saudável** no ambiente. | Um cenário mínimo executado. | Recibo em `evidence/`.
direita: red | Cerca | O que você não faz? | Não “conserta” o centavo na origem. | Não reescreve o legado só para ficar verde. | Não cria `modern/` no Dia 1.

:::secao saida
num: 04
toc: Saída
kicker: Critério de saída
cor: green
titulo: Se você consegue explicar isto, o dia ficou.
intro: Não memorize comando. Use estes pontos como teste antes de avançar.

:::checagem
item: Explicar por que **o modelo não pode julgar a própria resposta**.
item: Distinguir **registro, observação e correção**.
item: Explicar por que **evidência em disco** vale mais do que “deu certo” no chat.
item: Dizer por que o Dia 1 para em **Capture e Intent**, sem código de produto.
chamada: green | Resumo em uma frase | O arqueólogo transforma um brownfield desconhecido em **contexto confiável, intenção explícita e critério executável de verdade**.
