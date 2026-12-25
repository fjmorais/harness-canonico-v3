---
formato: guia
titulo: Evoluir o harness com o princípio do trio
descricao: Referência Converge+Seamwise+Task-Spec — papéis, lacunas do harness hoje, mapa do que evoluir no canônico; passo a passo no guia 07.
idioma: pt-BR
dia: Sessão 6 de 6
papel: Mantenedor do canônico
rodape: Sessão 6 · O que evoluir
fechamento: Meta = mesmo princípio do trio dentro do harness (papéis separados, sequência verificável). Lacunas na sessão 03; mapa na 04; obra no guia 07.
fontes: Sketch comparativo do harness canônico v2, leitura de 16 de outubro de 2026.
perfil: leitura-dark-factory
fonte: aproximacao | estudo | ../06-como-aproximar.md
---

:::hero
tag: Guia de leitura · Sessão 6
eyebrow: Evoluir o harness · referência trio
titulo: O mesmo princípio,
destaque: dentro do método.
lede: Você quer que o **harness v2** incorpore as **melhores propriedades** de Converge, Seamwise e Task-Spec — **sem** instalar esses produtos no app filho. O trio é **referência de design**: papéis separados, ordem conferível no disco, sequência que **não pode ser quebrada** na máquina. Este guia diz **o que falta hoje** e **o que evoluir**; o **07** traz o passo a passo.
citacao: Um instalador para propagar. Peças separadas para decidir.
glosa: Sessão 02 — princípio e papéis. Sessão 03 — lacunas. Sessão 04 — mapa de evolução. Guia 07 — implementar no canônico e propagar com install.
leitura: Converge, Seamwise e Task-Spec aparecem aqui só como espelho — o entregável é código harness nativo.
papel: Mantenedor do canônico
lentes: papéis, lacunas, evolução
limite: Diagnóstico e mapa — implementação só no HTML 07.
ritmo: purple | 02 | Princípio do trio → papéis
ritmo: red | 03 | O que o harness não tem
ritmo: accent | 04 | O que evoluir (kernels)
ritmo: green | 07 | Passo a passo no canônico

:::secao meta
num: 01
toc: Sua meta
kicker: Uma linha
cor: purple
titulo: Trazer o rigor do trio para dentro do harness.
intro: **Não** é vendor Converge/Seamwise/Task-Spec no `stack_map`. **É** reimplementar o **mesmo modo de funcionamento** com kernels Python, skills e wiring — propagados por **`/install-harness`** no repo filho.

:::imagine
cor: purple
cena: Você estuda três manuais de segurança de fábricas diferentes e escreve o regulamento **da sua** planta — mesmas regras, equipamento seu.

:::conceito
fonte: aproximacao
p: Quatro princípios definem **como** evoluir o harness — o trio é espelho, não pacote a instalar no filho.

:::cards
item: purple | 1 | Uma dona por decisão | Sequenciar · decompor · selar · aceitar — **papéis distintos**. Dois verbos no mesmo kernel destrói confiança.
item: cyan | 2 | Evidência no disco | Próximo passo = **artefato + recibo** verificável. Chat orienta; não substitui gate.
item: gold | 3 | Sequência inviolável | Pular etapa **falha na máquina** (exit 1, fail-closed) — não só desobediência ao agent.
item: green | 4 | Um install no filho | Foundation **+** pacote descida quando shippar. **Sem** bins trio no PATH.

:::par
esquerda: accent | Na planta · trio | Converge **sequencia** motores externos | Recusa Seamwise com dispatch_authority indevido | Decompor ≠ autorizar execução
direita: purple | No harness alvo | descent_gate **sequencia** | compose **decompõe** | authorization_gate **sela** — três kernels, três perguntas

:::caso
fonte: aproximacao
p: Mesma fronteira, implementação nativa: evoluir no **canônico**, propagar com **`/install-harness`** — filho não baixa Converge/Seamwise/Task-Spec.

:::leve
cor: purple
frase: **Referência trio; evolução no canônico; filho recebe o kit pelo install.**

:::secao papeis
num: 02
toc: Papéis e sequência
kicker: Tabela + fluxo
cor: purple
titulo: Quem faz o quê — e a ordem que não pode pular.
intro: **Uma tabela** (trio · hoje · alvo) e **um fluxo** (passos 0–6). Lacunas detalhadas na sessão **03**.

:::imagine
cor: purple
cena: Num teatro, o regente não toca todos os instrumentos. Trocar de cena sem o sinal do regente é erro — não atalho criativo.

:::conceito
fonte: aproximacao
p: **Converge** sequencia · **Seamwise** decompõe · **Task-Spec** sela e aceita · **chat** captura/redige. No harness **alvo**, cada coluna da direita substitui bins externos por **kernel nativo** — uma dona por linha.

:::tabela
cabecalho: Papel | Trio (referência) | Harness hoje | Harness alvo
linha: Capturar | chat/skills · artefato + gate | brainstorm · prosa | descent/capture · CHECK fase
linha: Sequenciar | cvg next · pre · CHECK_* | context_builder handoff | descent_gate · /descent-next
linha: Decompor | compose · digest · ≠ autorizar | design · to-tasks solto | compose · plan-review · receipt
linha: Barreira pré-build | CHECK_CONSENSUS | grill · PRD consultivo | consensus fail-closed
linha: Selar | stamp · signed_off false | evidence ≠ selo revisão | authorization_gate
linha: Aceitar | accept · supervisor | revisor · entregas.jsonl | accept record
linha: Executar | loop após stamp | harness-build | build só com stamp válido

:::fluxo
item: hot | purple | 0 | Capture | Capturar — artefato no disco
item: | accent | 1 | Intent | Sequenciar — sem build autônomo
item: | cyan | 2 | Plano | Decompor — digest reviewado
item: | gold | 3 | Barreira | Consensus — fail-closed
item: | green | 4 | Folhas | Materializar — sem selo
item: | red | 5 | Selo | Autorizar — então executar
item: | silver | 6 | Aceite | Supervisor — após evidência

:::caso
fonte: aproximacao
p: **Ordem:** pular passo = pre ou gate **exit 1** — arquivo no disco **não** basta. **Fronteira:** decompor e selar **nunca** no mesmo kernel (lição do trio, sessão **01**).

:::leve
cor: purple
frase: **Tabela = papéis · fluxo = ordem · sessão 03 = o que falta fechar.**

:::secao lacunas
num: 03
toc: O que falta hoje
kicker: Tabela + par
cor: red
titulo: O que ainda falta para o harness agir como o trio.
intro: Aqui comparamos **o que o trio exige na prática**, **o que o harness já faz** e **o que ainda precisa nascer no framework**. Use a tabela como checklist de leitura; o **como implementar** fica nas sessões **04** e no guia **07**.

:::imagine
cor: red
cena: Na obra só há placa “tenha bilhete”. A catraca da planta ainda não foi instalada.

:::conceito
fonte: aproximacao
p: **Lacuna** significa: o método **parece** ordenado (agents, handoffs, revisor), mas **nada no terminal impede** pular uma fase ou confundir “arquivo existe” com “está aprovado”. No trio, um comando de verificação (**pre**) **recusa** seguir e devolve erro — isso é **ordem mecânica**.
p: **Fail-closed** (“fecha se falhar”): se falta consentimento humano ou artefato obrigatório, o fluxo **para** — não continua “porque o chat concordou”. **Selo** é aprovação explícita **antes** de executar código; **evidence-gate** prova **depois** que os critérios da task foram atendidos — são momentos diferentes.

:::tabela
cabecalho: Lacuna | O que o trio faz (em português) | Harness hoje | Onde queremos chegar
linha: Quem manda na ordem | Comando verifica disco antes da fase; se falta peça, **para com erro** | Handoff de texto entre fases (útil, mas **fácil de pular**) | Motor **descent_gate**: mesma ideia do `pre`, nativo no harness
linha: Barreira antes do build | Último “sim” humano **registrado** antes da máquina codificar | Grill e PRD **orientam**; não **travam** build sozinhos | Recibo de **consensus** que **bloqueia** fase 3 sem aceite
linha: Plano antes das tasks | Plano **revisado**; só depois nasce fila de trabalho | **to-tasks** pode rodar **sem** plano amarrado; judge **não impede** merge | **plan-review** obrigatório + receipt no disco
linha: Autorizar execução | Carimbo **antes** do loop; task existe mas **não** pode rodar | Evidence prova testes **depois**; **não** substitui “humano autorizou esta revisão” | **authorization_gate** (selo) separado do manifesto de evidência
linha: Aceitar entrega | Supervisor **distinto** fecha a entrega após prova | Revisor + linha em entregas.jsonl (**parcial**, mistura papéis) | Registro de **accept** claro + revisor
linha: Pastas da descida | Árvore fixa por fase (ideia, plano, consensus…) | Tasks espalhadas; **sem** “gavetas” descent | Template **descent/** copiado no install
linha: Painel ao vivo | Só **observa**; não aprova | fluxo-events **ok** — manter assim | **Não** transformar live.html em gate
linha: Comandos perigosos | Freio de shell | agent-policies **ok** | Manter; **não** usar para ordem SDD
linha: Levar método ao app | Três produtos no produto | Um **install-harness** (foundation) | Acrescentar pacote **descent** no plano

:::par
esquerda: green | Já ajuda muito | Foundation | Memória, contexto por fase, evidências de task, políticas de shell, eval, revisor — **não jogue fora**
direita: red | Falta construir | Pacote descida | Condutor, compose, selo, accept e pastas — **backlog do canônico**

:::caso
fonte: aproximacao
p: Exemplo **antifraude**: hoje dá para avançar com harness “clássico” (tasks + evidence) — guia **04**. **Depois da evolução**, a mesma história exige **consensus** antes do build e **selo** antes da task, como no trio — sem instalar Converge no app.

:::leve
cor: red
frase: **Lacuna = diferença entre orientar no chat e impedir na máquina.**

:::secao evoluir
num: 04
toc: O que evoluir
kicker: Tabela + trilho
cor: accent
titulo: O que construir no canônico — e o que o filho passa a receber.
intro: Cada lacuna da sessão **03** vira **peça de código ou contrato** no repositório **framework** (`agent-harness-canonico-v2`). Quando estiver pronta, **`/install-harness`** copia essas peças para o **seu app** — você **não** instala Converge/Seamwise/Task-Spec no app.

:::imagine
cor: accent
cena: A fábrica do kit (canônico) ganha novas peças; a obra (filho) recebe a caixa já montada no caminhão `./install-harness`.

:::conceito
fonte: aproximacao
p: **Canônico** = onde você **desenvolve** o método (Python, YAML, skills, testes). **Filho** = seu produto (API, pipeline, app) — só **recebe** cópia. **Install Plan** = lista que o humano confirma antes de copiar; bloco **descent** será o pacote “trilha trio nativa”.
p: **Uma dona por linha:** quem sequencia **não** sela; quem decompõe **não** substitui evidence. A coluna **Não fazer** evita atalhos que **parecem** prontos e **quebram** confiança.

:::tabela
cabecalho: Lacuna (sessão 03) | O que entregar (significado) | Onde codificar no canônico | Evitar
linha: Condutor | Comando “posso entrar nesta fase?” com **sim/não mecânico** | Pasta **descent_gate** + skill **/descent-next** | Misturar sequência com decomposição ou selo
linha: Barreira | Arquivo de **consensus** que build **recusa** ignorar | Pasta **consensus** + agents obedecendo | Só texto “lembre de pedir OK” no agent
linha: Plano | Revisão de plano **antes** de gerar tasks | **compose/** + skill plan-review | **to-tasks** solto sem receipt
linha: Selo | “Humano autorizou **esta** task **agora**” | **authorization_gate** | Usar evidence-gate como se fosse selo
linha: Accept | “Entrega **aceita** por supervisor” | Schema accept + stop no harness-build | Executor marcar própria task como done
linha: Workspace | Pastas padrão por slug (capture, compose…) | Template **descent** no install | Só markdown solto em tasks/
linha: Propagação | App filho ganha foundation **+** descida | **stack_map** categoria descent | Copiar repos trio para dentro do install

:::trilho
item: 1 | Decidir | Guia 07 fase 0 — ADR “quem decide o quê”
item: 2 | Construir | Fases 1–5 — pastas, condutor, plano, selo
item: 3 | Empacotar | Fases 6–8 — install, wiring, teste em app exemplo
item: 4 | Provar | /validar no canônico + evidências de task SDD
item: 5 | Usar | install no app — tentar pular fase e ver **bloqueio**

:::par
esquerda: accent | Provar no framework | Antes do install | Testes e SDD no canônico — gates com erro quando falta artefato
direita: green | Provar no app | Depois do install | App exemplo: build **não** começa sem consensus/selo válidos

:::caso
fonte: aproximacao
p: **Próximo passo concreto:** abrir guia **07**, fase **0** — documentar autoridade (ADR) **antes** de escrever o primeiro `if exit 1`. Isso evita kernel que “faz tudo”.

:::leve
cor: accent
frase: **Construir no canônico · copiar no filho · provar com bloqueio real.**

:::secao instalador
num: 05
toc: Um install · módulos separados
kicker: Porta única
cor: cyan
titulo: `/install-harness` propaga — sem fundir autoridades num binário.
intro: O humano confirma um plano; o filho ganha `.cursor/` + kernels. **Pacote descida** = módulo **opt-in** no mapa — papéis **separados** dentro do framework.

:::imagine
cor: cyan
cena: Um portal matricula em cursos diferentes. Uma entrada não transforma três disciplinas numa aula só.

:::conceito
fonte: aproximacao
p: **Porta única** para o mantenedor do app. **Kernels ortogonais** por pergunta: sequencia · decompõe · sela · aceita · evidence · policies · fluxo observador.
p: Reinstall = KEEP seeds; nova categoria `descent` aparece no plano quando o canônico shippar o pacote.

:::caso
fonte: aproximacao
p: Install Plan futuro: bloco foundation (hoje) + bloco descent (pacote descida) — humano confirma uma vez; filho não baixa trio.

:::leve
cor: cyan
frase: **Install une a experiência; não une as autoridades.**

:::secao ordem
num: 06
toc: Ordem e kernels existentes
kicker: Tabela + par
cor: gold
titulo: Cada peça responde uma pergunta — só uma.
intro: **Kernel** aqui = ferramenta mecânica (CLI/hook) que **responde uma pergunta** sim/não ou grava um recibo. Evoluir o harness **não** é inventar um “super-comando” — é **completar** a trilha descida **sem** roubar trabalho dos kernels que já existem.

:::imagine
cor: gold
cena: Cada fechadura abre uma porta só. A chave mestra que abre tudo anula o propósito das fechaduras.

:::conceito
fonte: aproximacao
p: Pense em **duas camadas**: (1) **Foundation** — memória, contexto, evidência de task, freio de shell, painel live — já shipou; (2) **Pacote descida** — condutor, plano amarrado, selo, accept — **a construir**. A camada 2 **não substitui** a 1; **complementa**.
p: Se **evidence-gate** virar “libera build”, você perde o **selo**. Se **live.html** virar “pode codar”, você perde o **CHECK**. A tabela fixa **quem pergunta o quê**.

:::tabela
cabecalho: Peça | Pergunta que ela responde | Situação hoje | Papel na evolução
linha: descent_gate (novo) | “A fase anterior fechou no disco?” | Não existe ainda | **Condutor** — equivalente ao `pre` do trio, nativo
linha: context_builder | “O handoff da fase anterior existe?” | Só checa texto HANDOFF | Exigir **artefatos** — **não** vira condutor sozinho
linha: authorization_gate (novo) | “Humano autorizou executar **esta** task?” | Não existe selo dedicado | **Carimbo** antes do harness-build
linha: evidence-gate | “Os critérios de aceite da task foram provados?” | Já funciona (manifesto) | **Manter** — prova **depois** da execução
linha: adversarial-judge | “O plano foi contestado de forma séria?” | Opinião consultiva | Na trilha descida: **bloquear** até resolver
linha: fluxo-events | “O que rodou, em que ordem?” | live.html telemetria | **Só observar** — nunca substituir gate
linha: agent-policies | “Este comando shell é destrutivo?” | Bloqueia rm etc. | **Manter** — não decide fase SDD

:::par
esquerda: purple | Pacote descida (novo) | Sequência + plano + selo + accept | Peças que imitam **disciplina** do trio
direita: cyan | Foundation (já veio no install) | Contexto + prova + freio + painel | Continua igual — **não misturar** papéis

:::caso
fonte: aproximacao
p: Erro comum na implementação: “já temos evidence, não precisa de selo”. Isso **reabre** a lacuna da sessão **03** — teste verde **não** é permissão para começar a codar.

:::leve
cor: gold
frase: **Uma pergunta · uma peça · sem chave mestra.**

:::secao riscos
num: 07
toc: Erros ao evoluir
kicker: Tabela + par
cor: red
titulo: Atalhos que parecem boa ideia e enfraquecem o método.
intro: Ao implementar (sessão **04**, guia **07**), estes erros **repetem** o que o trio **evita**. Use a tabela na revisão de código e no ADR de autoridade.

:::imagine
cor: red
cena: Um formulário único “aprovo tudo” substitui quatro assinaturas — rápido e inauditável.

:::conceito
fonte: aproximacao
p: **Copiar o trio** não é colocar nomes parecidos no README — é manter **decisões separadas** auditáveis. Cada armadilha abaixo **junta** duas decisões que deveriam ficar **independentes**.
p: Se algo “acelera o demo” mas **remove** erro mecânico ao pular fase, você voltou ao harness **orientado só por chat** — exatamente o que a sessão **03** descreve como lacuna.

:::tabela
cabecalho: Armadilha | Como aparece no dia a dia | Por que é grave | O que fazer em vez disso
linha: Dois papéis num comando | “Gerar plano **e** já liberar build” num script só | Plano **parece** permissão; ninguém sabe quem selou | **compose** gera · **consensus** aceita · **stamp** autoriza — passos distintos
linha: Regra só no agent | Texto “não pule fase” no markdown | Outro agente ou humano **edita** arquivos adiante | **pre** com código de saída ≠ 0 + hook na fase ativa
linha: Painel vira gate | “Vi no live que deu certo, pode seguir” | Telemetria **não** é veredito | CHECK no terminal; live **só** observa
linha: Teste vira selo | “Pytest passou, pode mergear” **antes** de autorizar task | Prova **depois** ≠ permissão **antes** | **authorization_gate** antes · evidence **depois**
linha: Colar produto trio | Install puxa Seamwise/Task-Spec dentro do app | Dois métodos, duas versões, autoridade confusa | Só código **nativo** Python no canônico
linha: Super-CLI | Um `harness-go` faz sequência+selo+accept | Impossível auditar **quem** decidiu | Um kernel por pergunta (sessão **06**)

:::par
esquerda: red | Sinal de alerta | Nomes bonitos | “Gate universal”, “modo turbo”, “integração completa”
direita: green | Sinal saudável | Perguntas claras | “Quem sequenciou?” “Quem selou?” “Onde está o recibo?”

:::caso
fonte: aproximacao
p: No trio, Converge **rejeita** motor que quer **despachar** o que só deveria **decompor**. Na revisão do canônico, pergunte: **este PR mistura verbos?** Se sim, alinhe à sessão **06** antes de merge.

:::leve
cor: red
frase: **Atalho que remove erro mecânico = lacuna de volta.**

:::secao disco
num: 08
toc: No disco
kicker: Hoje vs alvo
cor: gold
titulo: Onde editar (canônico) vs onde rodar (filho).
intro: Coluna **alvo** = pacote descida quando implementado (guia 07).

:::imagine
cor: gold
cena: Planta da fábrica do kit e planta do apartamento — você sabe onde martelar em cada endereço.

:::conceito
fonte: aproximacao
p: **Canônico:** editar contratos, kernels, templates, stack_map. **Filho:** rodar install, SDD, gates — **sem** compilar trio no app.

:::tabela
cabecalho: Papel / propriedade | Hoje no canônico | Alvo (propagado no install)
linha: Sequenciar | context_builder | config/descent_gate/
linha: Decompor | to-tasks · design | descent/compose/ · plan-review
linha: Barreira | consultivo | consensus/receipt.yaml
linha: Selar | critérios task | config/authorization_gate/
linha: Aceitar | revisor · entregas | accept record
linha: Observar | fluxo-events | manter
linha: Propagar | stack_map foundation | + categoria descent

:::codigo
titulo: Fluxo do mantenedor
lang: bash
codigo: |
  # 1) Evoluir no canônico (guia 07)
  # 2) Propagar
  ./install-harness /path/meu-app
  # 3) Usar no filho — SDD com descent/, pre antes de build

:::caso
fonte: aproximacao
p: Comparativo install lado a lado: guia **05**. Detalhe harness foundation: guia **04**.

:::leve
cor: gold
frase: **Canônico = código dos gates; filho = produto equipado.**

:::secao revisao
num: 09
toc: Síntese
kicker: Checagem
cor: green
ritmo: fecho
titulo: O que você quer — em uma página.
intro: Use as respostas abaixo para **explicar o projeto** a outra pessoa ou para **retomar** depois de pausa. Trio = **referência**; entrega = **harness evoluído** + install no app.

:::cards
item: purple | Princípio | Papéis separados | Quem sequencia, decompõe, sela e aceita **não** é a mesma função
item: red | Hoje | Lacunas | Ordem ainda **pode** ser quebrada — sessão **03**
item: accent | Evoluir | Mapa | **O quê** construir — sessão **04**; **como** — guia **07**
item: green | Filho | Install | Seu app recebe método por **/install-harness** — sem trio instalado

:::checagem
item: Qual é a meta deste estudo?
resp: **Trazer para dentro do harness** o que torna Converge+Seamwise+Task-Spec confiáveis: **papéis claros** (quem faz cada tipo de decisão) e **ordem que a máquina respeita** (não só texto no agent). Você **não** precisa instalar esses três produtos no repositório do app — evolui o **framework canônico** e propaga com **install-harness**.
item: Quem sequencia, decompõe, sela e aceita?
resp: No **trio**, Converge **sequencia** (próximo passo e verificações), Seamwise **decompõe** (plano e costuras), Task-Spec **sela** (autoriza executar uma task) e **aceita** (supervisor fecha a entrega). No **harness alvo**, isso vira peças nativas: **descent_gate**, **compose/plan-review**, **authorization_gate** e **accept record** — ver tabela sessão **02**. **Capturar ideia** continua no chat/agents; o condutor **só avança** se o disco tiver o que precisa.
item: O que falta no harness hoje?
resp: Hoje o harness **orienta** bem (agents, handoff, revisor, evidence), mas **falta travar** como o trio: verificação **antes** da fase (`pre`), **consensus** antes do build, **selo** distinto de “testes passaram”, pastas **descent** e plano **amarrado** antes de `/to-tasks`. A sessão **03** lista linha a linha; resumo: **chat não pode ser a única catraca**.
item: O que fazer na prática?
resp: **1)** Ler sessões **02–04** deste guia para alinhar vocabulário. **2)** Abrir guia **07** e seguir fases **0–8** no repositório **canônico** (ADR primeiro, depois kernels, depois install no mapa). **3)** Rodar **`/install-harness`** em um **app de exemplo** e provar que **pular** consensus ou selo **falha** — não só “o agent pediu desculpas”.
item: Devo instalar Converge, Seamwise e Task-Spec no mesmo repo do harness?
resp: **Não** — fora do escopo deste estudo. Misturar **dois métodos** (trio + harness) no mesmo app gera **dois condutores** e confusão de autoridade. A meta é **um** método harness **evoluído**, inspirado no trio. Se quiser o trio **literal**, use os guias **01–03** no produto — é outro caminho, não este.
chamada: green | Próximo | Guia **07**, fase **0** — ADR de autoridade nativa antes de codificar gates

:::leve
cor: green
frase: **Referência trio · evolução no canônico · rigor no filho via install.**
