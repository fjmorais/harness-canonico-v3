---
formato: guia
titulo: Confiabilidade
descricao: Guia de leitura da master class do Agent Harness. Como retomar um trabalho interrompido sem repetir um efeito que já aconteceu.
dia: Sessão 5 de 8
papel: Confiabilidade
rodape: Master class · Camada 5 · Confiabilidade
fechamento: Quando o trabalho para no meio, a volta não adivinha. Pergunta.
fontes: Capítulo da master class em sketch/harness-master-class, quadro de 15 de outubro de 2026 e plano em sketch/harness-evolution, deck de 17 de setembro de 2026. As analogias e o pedido de exemplo são deste guia.
idioma: pt-BR
perfil: leitura-dark-factory
fonte: capitulo | estudo | sketch/harness-master-class/05-confiabilidade.md
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: quadro | estudo | sketch/harness-evolution/README.md
fonte: passo | estudo | sketch/harness-evolution/passo-a-passo.md
fonte: deck | estudo | slide-deck/harness-evolution-completo/outline.md
fonte: confiabilidade | estudo | docs/reliability-gate-cheatsheet.md
fonte: orquestracao | estudo | sketch/harness-master-class/roteiros/01-orquestracao.md
fonte: ferramentas | estudo | sketch/harness-master-class/roteiros/04-ferramentas.md
fonte: adr012 | estudo | docs/adr/012-kernel-reliability-dev-session.md
fonte: adr019 | estudo | docs/adr/019-reliability-pipeline-fluxo.md
---

:::hero
camada: 5
tag: Master class · Agent Harness
eyebrow: Guia de leitura · Camada 5 de 8
titulo: Caiu no meio?
destaque: Não repita o estrago.
lede: Nos capítulos [1](../html/01-orquestracao.html)–[4](../html/04-ferramentas.html), o **`relatorio-mensal`** ganhou **ordem**, **pacote por fase**, **lições entre sessões** e **ferramentas com conferência antes de rodar**. A sessão ainda **cai** — rede, bateria, janela fechada. Reabrir o chat é fácil; o difícil é saber se aquele passo que **mexe no mundo** (publicar arquivo, disparar job) **já terminou lá fora**. Esta camada responde: **como voltar sem repetir a consequência?**
citacao: O bilhete diz que o passo começou. Não diz o comando e não termina o passo.
glosa: A camada está forte no quadro de 15 de outubro. Ela lembra e pergunta. Não conserta nada sozinha.
papel: Confiabilidade
lentes: Quem retoma o trabalho e quem decide o próximo passo
limite: Sem religar trabalho e sem reparar dado.
leitura: Continua a história do pedido de exemplo. Leia na ordem. Cada capítulo usa o anterior.
ritmo: purple | O fio | o mesmo projeto, sessão interrompida
ritmo: gold | Imagine | a cena, em linguagem de todo dia
ritmo: accent | Por dentro | a ideia, sem jargão
ritmo: cyan | Na planta | o harness de verdade
ritmo: green | Leve daqui | uma frase

:::secao problema
num: 01
toc: O problema
kicker: Por que existe
cor: green
titulo: Repetir um passo pode ser pior do que não terminá-lo.
intro: Alguns passos são inofensivos de repetir. Outros, não. **O problema é não saber em qual dos dois você está** quando a conversa recomeça do zero.

:::imagine
cor: green
cena: Você está pagando uma conta pelo celular. Aperta confirmar e a tela trava. O aplicativo fecha. Quando você abre de novo, não aparece nem comprovante nem erro. Você paga de novo? Se pagar, pode pagar duas vezes. Se não pagar, a conta pode vencer. O que você queria era um bilhete dizendo “o pagamento começou às 14h02”.

:::chamada purple | Fio dos capítulos 1–4 | Confiabilidade **não** substitui o que veio antes. Ela entra quando o trabalho **para no meio** de um efeito real.

:::tabela
cabecalho: Cap. | O que já estava resolvido | O que **este** cap. acrescenta
linha: [1](../html/01-orquestracao.html) | Ordem, recibo da tarefa, painel ao vivo | Não diz se o **último comando** terminou lá fora
linha: [2](../html/02-contexto.html) | Pacote certo por fase | Não retoma **Dev Loop** interrompido
linha: [3](../html/03-memoria.html) | Lição para o **mês** seguinte | Não marca “publicação **começou** hoje às 14h”
linha: [4](../html/04-ferramentas.html) | Conferir pedido de tool | Não lembra **shell** que já rodou pela metade

:::conceito
fonte: capitulo
p: Confiabilidade, no harness, é **retomar sem repetir a consequência**. Um agente executa passos com efeito no mundo: criar tabela, publicar CSV, enviar arquivo. Se a sessão cai no meio, a próxima **não enxerga** a pasta compartilhada nem o banco — só o chat vazio.
p: Rodar de novo “por via das dúvidas” é natural e **perigoso**. Passo que publica pode publicar duas vezes. A camada guarda um **bilhete** antes do passo arriscado e, na volta, **pergunta** em vez de adivinhar.

:::caso
fonte: plano
p: No pedido de exemplo, o relatório mensal, uma tarefa do **Dev Loop** publica o CSV do mês numa pasta compartilhada. A sessão cai depois de **começar** a publicação. Na volta, o agente precisa saber: arquivo já está lá? **Pular** o passo ou **repetir** uma vez? Sem bilhete, vira palpite.

:::prosa
p: Passos que podem repetir sem estrago às vezes se chamam **idempotentes** (apertar o elevador cinco vezes ≠ transferir dinheiro cinco vezes). O harness **não classifica** sozinho cada passo do seu projeto. Por isso **anota** e, na dúvida, **pergunta a você**.

:::tabela
cabecalho: Peça | O que faz (em uma frase) | Não confundir com
linha: **Recibo da tarefa** (cap. 1) | Prova que a task passou nos testes | Bilhete de passo **no meio**
linha: **PROGRESS** (Dev Loop) | Diário: em qual task você parou | Caderno de bilhetes (LEDGER)
linha: **Reliability-gate** (este cap.) | Lembra se passo arriscado **começou / terminou** | Freio de shell (cap. 8)
linha: **Freio** (cap. 8) | Bloqueia comando **antes** de rodar | “Já rodou?” na retomada
linha: **Memória** (cap. 3) | Lição para outra **sessão/mês** | Pendente de **hoje às 14h**

:::leve
cor: green
frase: O perigo não é parar no meio. É voltar e adivinhar.

:::secao bilhete
num: 02
toc: O bilhete
kicker: O modelo mental
cor: accent
titulo: Antes do passo arriscado, deixe um bilhete na porta.
intro: O mecanismo é simples. Antes de começar, anota que começou. Ao terminar com sucesso, anota que terminou. **A última anotação é a que vale.**

:::imagine
cor: accent
cena: Um bilhete na porta do escritório. “Fui ao banco, 14h.” Se você voltar e o bilhete ainda estiver lá, sabe que a pessoa saiu e talvez não tenha voltado. Se ao lado estiver escrito “voltei, 14h40”, sabe que o assunto foi resolvido. O bilhete não diz o que a pessoa fez no banco. Só diz que foi e se voltou.

:::conceito
fonte: capitulo
p: O harness mantém um **caderno de bilhetes** (ledger), arquivo que **só cresce** — nenhuma linha é apagada. Cada bilhete tem um **tipo de passo** (identificador) e um **estado**. Antes do comando rodar: **pendente**. Depois de sucesso: **concluído**. Se alguém decide rodar de novo: **limpo** — como se o bilhete anterior não contasse mais para “posso rodar?”.
p: Para saber o estado, leia a **última linha** daquele passo. Concluído → na retomada pode **pular**. Pendente → algo começou e **não sabemos** se terminou lá fora. Limpo ou ausente → pode **rodar**.

:::caso
fonte: passo
p: **O caderno não guarda o texto do comando.** Guarda uma **impressão digital** (hash), o tipo de passo, estado e hora. Assim senha ou dado pessoal que estivesse no comando **não** vai parar no arquivo. Consequência: o caderno **não reexecuta** nada — só **lembra** para a pessoa decidir.

:::prosa
p: No instante em que grava **pendente**, o harness **tranca** o caderno só naquele momento (evita duas sessões achando que estão livres). O comando roda **fora** da tranca. Se o processo morrer, a tranca cai — é o mínimo para não haver dois bilhetes “pendente” do mesmo passo ao mesmo tempo.

:::tabela
cabecalho: Estado (leitura) | Significado | Nome técnico no arquivo
linha: **Pendente** | Começou; fim incerto | `pending`
linha: **Concluído** | Terminou com sucesso; pode pular | `committed`
linha: **Limpo** | Humano escolheu repetir; bilhete “zerado” | `cleared`

:::cards
item: gold | Pendente | Começou | Bilhete na porta **antes** do passo.
item: green | Concluído | Terminou | Sucesso. Na volta, **pula** sem rodar de novo.
item: cyan | Limpo | Repetir | Alguém disse “pode rodar outra vez”.

:::leve
cor: accent
frase: O bilhete diz que começou e se terminou. Não diz o que foi feito.

:::secao pergunta
num: 03
toc: A pergunta
kicker: A regra de hoje
cor: gold
titulo: Se parou no meio, a volta pergunta. Quem decide é a pessoa.
intro: Quando o bilhete diz **pendente**, o harness **não escolhe sozinho** entre pular, repetir ou zerar.

:::imagine
cor: gold
cena: Um mecânico assume um carro que outro deixou pela metade. Na ficha: “troca de óleo iniciada”. Ele não sabe se o óleo novo já entrou. Não enche de novo por precaução, nem manda o carro sair assim. Pergunta ao dono ou abre o capô e **confere lá fora**.

:::conceito
fonte: capitulo
p: Na retomada, o Dev Loop lê o caderno, acha **pendente** e **para com uma pergunta**. Três respostas — todas **humanas**. **Pular:** você viu lá fora que deu certo; grava **concluído** sem rodar. **Repetir:** não aconteceu ou repetir é seguro; grava **limpo** e o passo pode rodar. **Zerar:** limpar o estado daquela linha de trabalho quando fizer sentido.
p: O agente **não adivinha** olhando a pasta nem o banco. Ele só sabe o que está no bilhete. **A pergunta é o desenho**, não esquecimento de feature.

:::caso
fonte: quadro
p: Volta a publicação do CSV pendente. Você abre a pasta compartilhada: arquivo do mês **está lá** → responde **pular** → caderno ganha **concluído**, build segue **sem** publicar de novo. Pasta **vazia** → **repetir** → publicação roda **uma vez**, com bilhete novo.

:::chamada gold | A regra desta camada | O harness lembra que o passo **começou**. **Não sabe se terminou lá fora.** Quem sabe é você.

:::leve
cor: gold
frase: Na dúvida, o harness pergunta. Nunca adivinha.

:::secao disco
num: 04
toc: Na planta
kicker: Dev Loop e caderno
cor: cyan
titulo: O diário diz onde parou; o bilhete diz se o passo arriscado terminou.
intro: **Onde isso mora de verdade:** sobretudo no **Dev Loop** (tarefa pontual com `--resume`). O fluxo SDD do relatório mensal usa **recibo** e **pacote** dos caps. 1–2 — **pastas diferentes**, **papéis diferentes**.

:::imagine
cor: cyan
cena: Duas gavetas na bancada. Uma é o **diário de bordo**: “estou na task 2, falta testar”. A outra é o **prendedor de bilhetes**: “a publicação **começou** às 14h — ainda pendente”.

:::conceito
fonte: confiabilidade
p: **`PROGRESS_{NOME}.md`** — diário retomável: tasks, decisões, o que já foi marcado. **`LEDGER_{NOME}.jsonl`** — bilhetes em fila, um por linha, **sem** texto do comando. Mesma pasta: `.claude/dev/progress/`.
p: Antes de um shell arriscado, o executor chama **`check`**. Se responder “pode rodar”, grava **pendente**, roda, e no sucesso grava **concluído**. Se a sessão cair com **pendente**, o próximo **`check`** devolve **pergunta** — não executa sozinho.

:::caso
fonte: capitulo
p: Publicar CSV do relatório mensal no Dev Loop: `check` → pending → comando de publicação → sucesso → committed. Queda no meio → `--resume` → status **pendente** → você olha `/exports` → pular ou repetir.

:::prosa
p: **Na planta:** módulo `reliability_gate`, sem rede e **sem** rodar o comando por você. Só **`run`** autoriza o shell. **`skip`** também sai “ok”, mas **não** executa — você já disse que pode pular. CLI: `python -m config.reliability_gate` com verbos `check`, `record`, `status`, `skip`, `rerun`, `reset`.

:::tabela
cabecalho: O quê | Para que serve (leigo) | Onde fica
linha: Plano da task | O que fazer, em que ordem | `.claude/dev/tasks/PROMPT_{NOME}.md`
linha: Diário (PROGRESS) | Onde parou para `--resume` | `.claude/dev/progress/PROGRESS_{NOME}.md`
linha: Caderno (LEDGER) | Bilhetes pendente / concluído / limpo | `.claude/dev/progress/LEDGER_{NOME}.jsonl`
linha: Regras da camada | Teto 2 MiB, trava de 3 validações | `config/contracts/reliability-gate.yaml`

:::tabela
cabecalho: Resposta do check | Significado | Pode rodar shell?
linha: **Pode rodar** (`run`) | Primeira vez ou bilhete limpo | Sim
linha: **Pular** (`skip`) | Já concluído ou você marcou pular | Não — segue sem repetir
linha: **Perguntar** (`ask`) | Pendente, disjuntor ou caderno ilegível | Não — humano decide

:::fluxo
item: | purple | 1 | Antes | `check` — último bilhete deste passo?
item: | accent | 2 | Bilhete | Grava **pendente** (tranca só aqui)
item: hot | gold | 3 | Shell | Comando arriscado roda **fora** do módulo
item: | green | 4 | Sucesso | Grava **concluído**
item: | silver | 5 | Queda | Pendente na volta → **pergunta**, não adivinha

:::trilho
item: A | PROGRESS | “Em qual task estou?”
item: B | LEDGER | “Este passo arriscado terminou?”
item: C | Pessoa | Olha **lá fora** e responde pular / repetir

:::prosa
p: Bloco **opcional** — forma de uma linha no caderno (valores ilustrativos):

:::codigo
titulo: Trecho · linha do LEDGER (sem comando, sem segredo)
lang: json
codigo: |
  {"pattern_id":"publish_csv","status":"pending",
   "command_hash":"a1b2…","ts":"2026-10-16T14:02:00Z"}

:::chamada cyan | SDD vs Dev Loop | Fluxo **relatorio-mensal** em cinco fases usa **evidence-gate** no fim da task — não substitui bilhete de shell no meio. Dev Loop é onde a camada 5 **morou primeiro**.

:::chamada green | Com o cap. 8 (depois) | **Freio** = “pode rodar **este** comando?” **Caderno** = “**já** rodou / ficou no meio?” Camadas diferentes.

:::leve
cor: cyan
frase: PROGRESS diz onde parou; LEDGER diz se o passo arriscado terminou.

:::secao trava
num: 05
toc: A trava
kicker: Três falhas
cor: red
titulo: Três validações vermelhas seguidas, e o Dev Loop para.
intro: Proteção **extra**, **só no Dev Loop**: quando o agente entra em ciclo “tenta, falha nos testes, tenta de novo” sem sair do lugar.

:::imagine
cor: red
cena: Disjuntor na caixa de luz. Curto uma vez — religa. Desarma de novo, e de novo — **para de religar** e chama eletricista. Insistir queima algo.

:::conceito
fonte: capitulo
p: O Dev Loop roda **validação do projeto** (testes e checagens — no harness, o comando **`/validar`**). **Três falhas seguidas** na **mesma task** abrem um **disjuntor**: o loop para e devolve para uma pessoa.
p: Isso é **outro contador** do “circuit breaker” que para quando **não há progresso nenhum**. Um conta **vermelho no validar**. O outro percebe **estagnação**. Não misture na explicação.

:::caso
fonte: passo
p: Nos cadernos de **pipeline** e **fluxo SDD** (decisão 019), a trava das três validações **não** entra — só bilhete + pergunta. Lá existem outros freios; a trava ficou onde o laço tentar-validar do Dev Loop doía de verdade.

:::prosa
p: Disjuntor aberto? Olhe as **três** falhas juntas — quase sempre contam história (corrigiu A, quebrou B). **Três vermelhos seguidos raramente são azar.** É sinal de decisão que o agente não pode tomar sozinho.

:::leve
cor: red
frase: Depois de três curtos seguidos, não se religa. Chama-se alguém.

:::secao antes
num: 06
toc: Setembro
kicker: Como era antes
cor: purple
titulo: Em setembro, a sessão era protegida, mas a volta não.
intro: O harness já impedia muitos estragos. Só não sabia dizer, depois de uma queda, **o que já tinha acontecido** no mundo real.

:::imagine
cor: purple
cena: Prédio com alarme, extintor e porta corta-fogo. Seguro **enquanto** você está lá. Falta luz no meio da mudança — ninguém sabe quais caixas já desceram pelo elevador.

:::conceito
fonte: deck
p: Deck de 17/set/2026: sessão protegida, **recuperação** ainda parcial. Já havia Dev Loop com PROGRESS e `--resume`, freio de shell, recibo por task. **Faltava** bilhete por efeito, pergunta na volta e disjuntor de validação.
p: Retomar sabia **qual task**. Não sabia se o **último comando** da task fez efeito. Parece detalhe até publicar **duas vezes**.

:::caso
fonte: plano
p: Confiabilidade foi o **sétimo** ciclo de construção — depois de contexto e ferramentas. Dev Loop primeiro; **no dia seguinte**, mesma lógica de bilhete para pipeline e fluxo (sem disjuntor de validar).

:::prosa
p: **Proteger** ≠ **recuperar**. Freio impede estrago **antes**. Caderno ajuda **depois** da queda. Esta camada não mexe no freio — acrescenta **memória curta** do passo arriscado.

:::leve
cor: purple
frase: Em setembro havia alarme e extintor. Faltava saber quais caixas já tinham descido.

:::secao hoje
num: 07
toc: Hoje
kicker: Quadro de 15 de outubro
cor: cyan
titulo: Forte, com três cadernos e nenhum conserto automático.
intro: O quadro marca confiabilidade como **forte**. Três cadernos, mesmo gesto: **sem comando na linha**, volta **pergunta**.

:::imagine
cor: cyan
cena: Três cadernos de recados numa casa grande — cozinha, garagem, escritório. Cada um registra o que **começou** naquele cômodo. Nenhum faz o trabalho. Nenhum recado se perde.

:::conceito
fonte: quadro
p: **Dev Loop:** `LEDGER_{NOME}.jsonl` ao lado do PROGRESS. **Pipeline:** `LEDGER_PIPELINE_{PROJETO}.jsonl`. **Fluxo SDD:** `LEDGER_FLUXO_{SLUG}.jsonl`. Mesma pergunta se ficou **pendente**; **sem** trava de três validações fora do Dev Loop.
p: A camada **não** religa trabalho, **não** repara dado, **não** executa comando, **não** tem hook automático. Caderno ilegível ou cheio (2 MiB) → **para** (fail closed) — melhor parar do que repetir estrago **sem** bilhete.

:::caso
fonte: capitulo
p: Isso contrasta com painel ao vivo (cap. 1) e contador de custo (cap. 7), que **fail soft** — seguem mesmo se telemetria falhar. Aqui, seguir sem bilhete **arriscaria** repetir efeito.

:::prosa
p: **Honestidade (§1.3):** caderno é arquivo **local** — dá para editar à mão; não é prova contra má-fé. Ajuda quem retomou de boa-fé. **Não** substitui freio de shell. Gravar “ok” **não** prova que não havia dado sensível no caminho — por isso o **texto do comando fica fora**.

:::par
esquerda: green | Como contar | Lembra e pergunta. | Bilhete antes do passo. | Comando fora do caderno. | Pessoa escolhe. | Sem caderno legível, para.
direita: red | Como não contar | Conserta sozinho. | Guarda comando para repetir. | Religa o que caiu. | Agente escolhe pular. | Segue sem gravar.

:::leve
cor: cyan
frase: Três cadernos, nenhum conserto. Na dúvida, para e pergunta.

:::secao construcao
num: 08
toc: Como foi feito
kicker: A construção
cor: silver
titulo: Primeiro o Dev Loop, um dia depois o resto.
intro: Duas decisões em dias seguidos. A segunda **copia** o bilhete; a trava de três validações **fica** só na linha principal.

:::imagine
cor: silver
cena: Regra de segurança na linha de montagem. No dia seguinte, outros setores pedem a mesma regra — **sem** o alarme extra que só a linha principal precisa.

:::conceito
fonte: plano
p: **ADR 012 (14/out):** caderno Dev Loop, pendente antes do shell, concluído no sucesso, tranca só ao gravar pendente, fail closed, **sem** hook, disjuntor de três **`/validar`**. **ADR 019 (15/out):** cadernos pipeline e fluxo — mesma pergunta, **sem** disjuntor.
p: Sem agente “reliability officer”. Na instalação (`/install-harness`), o projeto recebe **só as regras** — o contrato YAML e o código do módulo. O arquivo **`LEDGER_…jsonl` não vem criado** (diferente de memória ou evidence-gate, que plantam pasta em `.harness/`). O caderno **surge na primeira vez** que um passo arriscado ganha bilhete **pendente**.

:::caso
fonte: capitulo
p: Seis verbos CLI: **conferir**, **anotar**, **ver estado**, **pular**, **repetir**, **zerar**. Nenhum roda o passo. Execução continua com quem estava trabalhando.

:::prosa
p: **Freio (cap. 8)** e **caderno** não se chamam. Freio: “este comando **pode**?” Caderno: “este passo **já** começou?” Um passa no freio e ainda precisa de bilhete; bilhete **não** autoriza o que o freio bloqueia.

:::chamada silver | E se eu quiser abrir no disco? | Três tabelas **depois** da primeira leitura. A seção **04** já conta o dia a dia.

:::tabela
cabecalho: Ordem | Onde abrir | Em português claro
linha: 1 | Seção **04** deste guia | PROGRESS + LEDGER no Dev Loop
linha: 2 | `docs/reliability-gate-cheatsheet.md` | Uma página: check, run, skip, ask
linha: 3 | `config/contracts/reliability-gate.yaml` | Teto, versão, três falhas validar
linha: 4 | `config/reliability_gate/` | Código do `check` / `record`
linha: 5 | ADR **012** | Bilhete + disjuntor Dev Loop
linha: 6 | ADR **019** | Pipeline e fluxo, sem disjuntor
linha: 7 | `docs/get-started/DEV-LOOP.md` | Retomada `--resume` que pergunta

:::tabela
cabecalho: Momento | O que acontece
linha: Antes do shell arriscado | `check` → se ok, grava **pendente**
linha: Sucesso (exit 0) | Grava **concluído**
linha: Retomada com pendente | **Pergunta** — pular / repetir / zerar
linha: Três `/validar` vermelhos (Dev Loop) | Disjuntor — para a task

:::tabela
cabecalho: Não é reliability-gate | Onde ir
linha: Task passou nos testes? | Evidence-gate (cap. 1)
linha: Comando destrutivo no terminal | Agent-policies (cap. 8)
linha: Tool MCP fora da fase | Context-builder (cap. 2)
linha: Lição mês seguinte | Memory-gate (cap. 3)
linha: Formato do pedido de tool | Tool-registry (cap. 4)

:::trilho
item: 01 | Bilhete | Pendente antes, concluído depois. ADR 012.
item: 02 | Disjuntor | Três validações vermelhas — só Dev Loop.
item: 03 | Outros cômodos | Pipeline e fluxo. ADR 019.

:::leve
cor: silver
frase: A regra nasceu na linha principal e foi copiada, sem o alarme extra.

:::secao revisao
ritmo: fecho
num: 09
toc: Revisão
kicker: Três frases
cor: green
titulo: Se você explica cada uma com o pedido de exemplo, a sessão valeu.
intro: Não decore verbos CLI. Guarde as **três verdades**, use o **+** na checagem se quiser cola, e feche o fluxo abaixo.

:::cards
item: green | Verdade 01 | Repetir pode estragar. | Voltar e rodar de novo, por dúvida, é a reação perigosa.
item: gold | Verdade 02 | O bilhete não é o comando. | O caderno lembra que começou. Não guarda texto e não executa.
item: red | Verdade 03 | A pessoa decide. | Pendente vira pergunta. Pular, repetir ou zerar é escolha humana.

:::prosa
p: **Desenhe de confiabilidade** — publicação do CSV no relatório mensal (Dev Loop):

:::fluxo
item: | accent | 1 | Bilhete | `check` grava **pendente** antes de publicar
item: | purple | 2 | Queda | Sessão morre — pasta lá fora incerta
item: | gold | 3 | Retomada | LEDGER ainda **pendente** → harness **pergunta**
item: hot | green | 4 | Você | Olha `/exports` → **pular** ou **repetir**
item: | silver | ↺ | Segue | PROGRESS + próxima task — sem publicar duas vezes

:::chamada cyan | Erro comum no desenho | Se o **caderno** também **executa** o shell, o desenho está errado. Se o **agente** escolhe pular sem perguntar com pendente, também.

:::checagem
item: Explicar, com o pagamento pelo celular, **por que voltar e repetir é perigoso**.
resp: Tela travou **sem** comprovante nem erro — repetir pode **duplicar** o efeito (dois pagamentos). Você precisava de “**começou às 14h**”, não de adivinhar.
item: Descrever os três estados do bilhete: **pendente**, **concluído** e **limpo**.
resp: **Pendente** = começou, fim incerto. **Concluído** = sucesso, pode pular na volta. **Limpo** = humano liberou repetir; última linha manda.
item: Dizer por que o caderno **não guarda o comando**.
resp: Evitar **senha/PII** no arquivo; o caderno **lembra**, não **reexecuta**. Só hash + tipo de passo + estado + hora.
item: Explicar por que o harness **pergunta** em vez de escolher.
resp: Não vê pasta, banco nem e-mail — só bilhete. Automatizar seria **chute**; chute é o que a camada elimina.
item: Dizer onde vale a **trava das três validações** e onde não vale.
resp: **Só Dev Loop** (três **`/validar`** vermelhos seguidos na mesma task). **Pipeline** e **fluxo SDD**: bilhete + pergunta, **sem** esse disjuntor.
item: Separar **PROGRESS** e **LEDGER**.
resp: **PROGRESS** = diário “em qual task parei”. **LEDGER** = bilhetes do passo **arriscado** (pendente/concluído/limpo). Mesma pasta, gavetas diferentes.
item: Separar **caderno**, **freio de shell** e **recibo da task**.
resp: **Caderno** = retomada “já rodou / ficou no meio?”. **Freio** = bloqueia **antes** de rodar. **Recibo** (evidence) = task **pronta** com prova — outro momento do fluxo.

:::linha
item: purple | 17 de setembro | O deck | Sessão protegida, volta sem garantia.
item: gold | 14 de outubro | Dev Loop | Bilhete, pergunta e disjuntor. ADR 012.
item: green | 15 de outubro | Pipeline e fluxo | Mais dois cadernos. Quadro forte. ADR 019.

:::leve
cor: green
frase: Na próxima sessão, como provar que o harness não piorou.
