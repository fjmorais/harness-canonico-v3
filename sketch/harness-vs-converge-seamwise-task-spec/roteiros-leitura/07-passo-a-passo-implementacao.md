---
formato: guia
titulo: Passo a passo de implementação
descricao: Obra no canônico alinhada ao guia 06 — mapa, install, kernels, fases 0–8, riscos, prompts e paths; pacote descida via /install-harness.
idioma: pt-BR
dia: Sessão 7 de 8
papel: Mantenedor do canônico
rodape: Sessão 7 · Implementação
fechamento: Evoluir o canônico; propagar com install; filho com sequenciar · decompor · selar · aceitar nativos — mesmo princípio do trio, sem bins externos.
fontes: Sketch comparativo, sessão de arquitetura Dark Factory, leitura de outubro de 2026.
perfil: leitura-dark-factory
fonte: implementacao | estudo | ../06-como-aproximar.md
fonte: roadmap | estudo | conversa-dark-factory-20261023
---

:::hero
tag: Guia de leitura · Sessão 7
eyebrow: Obra no canônico
titulo: Passo a passo
destaque: para evoluir o harness.
lede: **Resumo do [guia 06 — Como aproximar](../html-leitura/06-como-aproximar.html):** hoje o harness **orienta** (agents, handoff, evidence, revisor), mas **não trava na máquina** como o trio Converge+Seamwise+Task-Spec — falta condutor tipo `pre`, consensus antes do build, **selo** distinto de pytest, plano amarrado antes de tasks. A meta é **reimplementar esse rigor** em kernels Python no **`agent-harness-canonico-v2`** e levar ao seu app via **`/install-harness`**, **sem** instalar Converge/Seamwise/Task-Spec no filho. **Recomendamos** a leitura **completa** do guia 06; **este guia 07** é só a **execução** (mapa, install, código, SDD linha a linha).
citacao: CLI arbitra; skills roteiam; uma dona por decisão.
glosa: [Guia 06](../html-leitura/06-como-aproximar.html) explica papéis, lacunas e mapa. **Sessão 07 deste HTML** = SDD completo (grill-me incluso) · linhas 1–18 · entregas técnicas 0–8 só nas tasks de build.
leitura: Sessão **07** (deste HTML) = prompts e comandos Cursor · ADR e kernels ficam no **canônico** · o **filho** só recebe o install.
papel: Mantenedor do canônico
lentes: kernels, stack_map, install
limite: SDD no framework; validar em app exemplo após install.
ritmo: purple | 06 | Diagnóstico já lido
ritmo: accent | 02 | Mapa lacuna → entrega
ritmo: cyan | 03 | Install foundation + descent
ritmo: gold | 04 | Uma pergunta por kernel
ritmo: green | 05 | Fases 0–8
ritmo: accent | 07 | Passo a passo didático no Cursor
ritmo: red | 06 | Armadilhas
ritmo: silver | 08–09 | Disco e síntese

:::secao meta
num: 01
toc: Sua meta
kicker: Uma linha
cor: purple
titulo: Obra no canônico — kit no filho.
intro: **Não** instale o trio no app. **Sim** implemente o **mesmo comportamento** com kernels Python, contratos YAML e wiring — copiados pelo install.

:::imagine
cor: purple
cena: Você fabrica o kit na planta (canônico) e entrega montado no apartamento (filho). A usina de energia não vai para dentro do quarto.

:::conceito
fonte: roadmap
p: **Canônico** evolui; **filho** recebe foundation **+** pacote descida. **`descent_gate`** substitui `cvg next/pre` — **sem** bin Converge no PATH do app.
p: **Três provas no filho:** evidence-gate (execução) · authorization-gate (pré-build) · accept + revisor (entrega). Eval-gate continua no **ship** do framework.

:::cards
item: purple | Destino install | App ou pipeline | Nunca repos Converge/Seamwise/Task-Spec
item: cyan | Copiar | Comportamento | Não colar código-fonte do trio no stack_map
item: gold | CLI | Arbitra | Skills roteiam; kernel responde sim/não
item: green | Prova | Filho | Pular consensus ou selo **falha** na máquina

:::caso
fonte: implementacao
p: Branch sugerida **`feat/descent-native-install`**, slug SDD **`descent-native-install`**. Antifraude no bootcamp = **referência** de comportamento; implementação = **100% harness**.

:::leve
cor: purple
frase: **Referência trio · código no canônico · filho via install.**

:::secao mapa
num: 02
toc: Mapa de implementação
kicker: Diagnóstico → código
cor: accent
titulo: Cada lacuna vira uma peça no canônico.
intro: No [guia 06, sessão 03 — O que falta hoje](../html-leitura/06-como-aproximar.html), **lacuna** significa: o chat **explica** a ordem, mas o terminal **não impede** pular fase ou confundir teste verde com autorização. A tabela abaixo liga **cada lacuna** ao **módulo que você vai codificar** aqui no guia 07.

:::imagine
cor: accent
cena: Lista de compras da reforma: item da planta vira caixa numerada na obra — sem duplicar a planta inteira em cada cômodo.

:::conceito
fonte: implementacao
p: Implementar **no framework**; validar **copiando** install para app de exemplo. Detalhe de fases na sessão **05**; prompts na **07**.

:::tabela
cabecalho: Lacuna (guia 06 sessão 03) | Entregar no canônico | Fase técnica
linha: Condutor | descent_gate + `/descent-next` | 2
linha: Barreira | consensus receipt fail-closed | 3
linha: Plano | compose/ + plan-review | 3
linha: Selo | authorization_gate | 4
linha: Accept | accept record + harness-build | 4
linha: Workspace | template descent no install | 1
linha: Propagação | stack_map categoria descent | 5–7

:::trilho
item: 1 | Sessão 02 deste guia | Mapa (você está aqui)
item: 2 | Fase 0 | ADR autoridade nativa
item: 3 | Fases 1–4 | workspace · gate · plano · selo
item: 4 | Fases 5–7 | stack_map · wiring · teste install
item: 5 | Fase 8 | example app + ship canônico

:::caso
fonte: implementacao
p: Alinhado ao [guia 06, sessão 02 — Papéis](../html-leitura/06-como-aproximar.html): **sequenciar** → `descent_gate` · **decompor** → compose/plan-review · **selar** → `authorization_gate` · **aceitar** → accept record — **nunca** dois verbos no mesmo kernel.

:::leve
cor: accent
frase: **Sessão 02 = o que construir · sessão 05 = calendário das fases 0–8 · sessão 07 = o que digitar no Cursor.**

:::secao instalador
num: 03
toc: O install propaga
kicker: Um comando, dois blocos
cor: cyan
titulo: `/install-harness` equipa o app filho — sem trio no PATH.
intro: Como no [guia 06, sessão 05 — Um install · módulos separados](../html-leitura/06-como-aproximar.html): o mantenedor roda **só** `./install-harness` no **projeto de trabalho** (API, pipeline). O plano mostra **foundation** (já existe) **+ pacote descida** (o que você está construindo agora) — **autoridades separadas**, **uma** experiência de install.

:::imagine
cor: cyan
cena: Um portal matricula cursos diferentes. Uma entrada não funde três disciplinas numa aula só.

:::conceito
fonte: roadmap
p: **Bloco 1 — foundation (hoje):** agents, skills, rules, seeds `.harness/`, hooks, `/validar`.
p: **Bloco 2 — pacote descida (a shippar):** contrato workspace, template `projetos/{slug}/descent/`, kernels descent + authorization, skills `/descent-next` e plan-review.
p: **`stack_map.json`:** categoria **`descent`** opt-in; humano confirma plano; reinstall KEEP seeds.

:::tabela
cabecalho: Conceito trio | No filho (nativo) | Onde editar (canônico)
linha: Sequência | descent_gate + CHECK_* | config/descent_gate/
linha: Decomposição | compose/ + plan-review | templates + skills
linha: Contrato task | authorization_gate + accept | config/authorization_gate/
linha: Memória / contexto | memory-gate, context-builder | já foundation
linha: Obs / freio | fluxo-events, agent-policies | já foundation

:::caso
fonte: roadmap
p: `/install-harness` em **`meu-app/`** grava `.claude/` + `.cursor/` + descent template — **não** no repo converge.

:::leve
cor: cyan
frase: **Install une a experiência; não une as autoridades.**

:::secao kernels
num: 04
toc: Kernels ortogonais
kicker: Uma pergunta por peça
cor: gold
titulo: Não misture selo, evidence e painel live.
intro: Mesma regra do [guia 06, sessão 06 — Ordem e kernels existentes](../html-leitura/06-como-aproximar.html): cada peça responde **uma** pergunta (ex.: “posso executar **esta** task?” ≠ “os testes passaram?”). Antes de mergear **entregas técnicas 2–4** (condutor, plano, selo) deste guia, **releia esta sessão 04**.

:::imagine
cor: gold
cena: Cada fechadura abre uma porta. A chave que abre tudo anula o propósito das fechaduras.

:::conceito
fonte: implementacao
p: **Foundation** não vira condutor. **Evidence** não vira selo. **fluxo-events** só observa — nunca substitui CHECK.

:::tabela
cabecalho: Peça | Pergunta | Papel na obra
linha: descent_gate | Fase anterior fechou no disco? | Condutor nativo
linha: context_builder | Handoff existe? | Complementa — não substitui pre
linha: compose + plan-review | Plano revisado antes de tasks? | Decomposição
linha: authorization_gate | Humano autorizou **esta** task? | Selo pré-build
linha: evidence-gate | Critérios de aceite provados? | **Depois** da execução
linha: adversarial-judge | Plano contestado? | Fail-closed na trilha descida
linha: fluxo-events | O que rodou? | Telemetria — não gate

:::par
esquerda: purple | Pacote descida | Sequência + plano + selo + accept | Disciplina do trio
direita: cyan | Foundation | Contexto + evidence + freio + live | **Não misturar** papéis

:::caso
fonte: implementacao
p: Erro clássico: “já temos evidence, não precisa de selo” — volta ao problema do guia 06 sessão 03: **pytest verde não substitui carimbo de autorização** antes do build.

:::leve
cor: gold
frase: **Uma pergunta por kernel · armadilhas detalhadas na sessão 06 (Armadilhas) deste guia 07.**

:::secao fases
num: 05
toc: Fases 0–8
kicker: Tabela + fluxo
cor: green
titulo: Do ADR ao filho equipado.
intro: **Única** visão das fases — detalhe operacional nos **prompts (sessão 07)** e **paths (sessão 08)**. Não pule número.

:::imagine
cor: green
cena: Cronograma de obra em uma parede: o pedreiro vê a semana inteira, não dez folhas soltas repetindo a mesma regra de segurança.

:::conceito
fonte: roadmap
p: **0** governança · **1** workspace · **2** condutor · **3** barreira+plano · **4** selo+accept · **5–7** install+wiring · **8** qualificar no filho. Passos **1–5** = mecanismos no canônico; **6–7** = empacotar; **8** = dogfood.

:::tabela
cabecalho: Fase | Entregável | CHECK / gate (nativo)
linha: 0 Decidir | ADR + PRD filho sem Converge | —
linha: 1 Workspace | descent-workspace.yaml + template install | scaffold no dry-run
linha: 2 Condutor | config/descent_gate/ + `/descent-next` | PRE + CHECK por fase SDD
linha: 3 Plano | consensus/receipt + compose/plan | CHECK_PLAN + CHECK_CONSENSUS
linha: 4 Selo | authorization_gate stamp + accept | CHECK_TASK_STAMP
linha: 5–7 Install | stack_map descent + wiring agents | teste install temp
linha: 8 Qualificar | example app + eval_golden | pre/stamp bloqueiam no filho

:::fluxo
item: hot | purple | 0 | Decidir | ADR autoridade nativa
item: | cyan | 1 | Workspace | template descent
item: | gold | 2 | Condutor | descent_gate
item: | green | 3 | Plano | consensus + compose
item: | red | 4 | Selo | authorization + accept
item: | silver | 5–7 | Install | stack_map + wiring
item: | accent | 8 | Qualificar | example + ship

:::tabela
cabecalho: Fase SDD | Inspiração Converge | Gate harness
linha: 0 | Capture | CHECK_IDEA
linha: 1 | Intent | CHECK_GRILL
linha: 2a | Structure | CHECK_ADR
linha: 2b | Plans | CHECK_PLAN
linha: 2c | Consensus | CHECK_CONSENSUS
linha: 3 | Build | CHECK_TASK_STAMP
linha: 4 | Ship | CHECK_SHIP

:::caso
fonte: implementacao
p: **MVP:** fases **0–5 + 8** no canônico; primeiro install real em repo interno. Tasks materializadas com **`signed_off: false`** até stamp.

:::leve
cor: green
frase: **Fases = uma tabela + um fluxo — prompts desdobram na sessão 07.**

:::secao riscos
num: 06
toc: Armadilhas na obra
kicker: Tabela + par
cor: red
titulo: Atalhos que enfraquecem o método.
intro: Checklist alinhado ao [guia 06, sessão 07 — Erros ao evoluir](../html-leitura/06-como-aproximar.html). Na revisão de PR: se o diff **mistura verbos** (planejar + selar no mesmo script), pare.

:::imagine
cor: red
cena: Formulário único “aprovo tudo” substitui quatro assinaturas — rápido e inauditável.

:::conceito
fonte: implementacao
p: Implementar **nativo** não é renomear README — é manter decisões **separadas** com exit code.

:::tabela
cabecalho: Armadilha | Sintoma | Em vez disso
linha: Dois papéis num script | Plano e build no mesmo comando | compose · consensus · stamp — passos distintos
linha: Regra só no agent | “Não pule fase” no markdown | pre exit 1 + hook fase ativa
linha: live.html vira gate | “Vi no painel, pode seguir” | CHECK no terminal
linha: Pytest vira selo | Merge antes de stamp | authorization antes · evidence depois
linha: Vendor trio | Install puxa bins Seamwise | Só Python/YAML harness
linha: Super-CLI | harness-go faz tudo | Um kernel por pergunta (sessão 04)

:::par
esquerda: red | Alerta | Sinais ruins | Gate universal ou modo turbo | Integração completa sem recibo
direita: green | Saudável | Perguntas certas | Quem sequenciou? | Quem selou? | Onde está o recibo?

:::caso
fonte: implementacao
p: Converge **rejeita** motor que despacha o que só deveria decompor — mesmo critério na revisão do canônico.

:::leve
cor: red
frase: **Atalho que só existe no chat devolve o harness ao “orientado por texto” — o que o guia 06 sessão 03 chama de lacuna.**

:::secao prompts
num: 07
toc: SDD no Cursor — linha a linha
kicker: Prompts prontos
cor: accent
titulo: O que digitar em cada etapa (SDD completo).
intro: Siga **Linha 1 → 18** sem pular. **SDD do harness** = Brainstorm (0) · Define (1) · Design (2) · Build (3) · Ship (4) — ver `.claude/projetos/README.md`. **Entregas técnicas 0–8** (sessão **05** deste guia) entram **só** na Define (0) e no Build (1–8). **Inclui `/grill-me`.** Não cole todos os briefs no `/novo-projeto`.

:::imagine
cor: accent
cena: O SDD é uma fila de balcão: brainstorm → **grill** → define → design → tasks → build → ship. Você não pula o grill porque “já sabe o que quer”; ele vira `01-grill.md` e alimenta o PRD. Só depois do `/to-tasks` você martela código — **uma task por vez**.

:::conceito
fonte: roadmap
p: **Repositório:** você está **dentro** do `agent-harness-canonico-v2` (evolui o **framework**). **Exceção importante:** **não** use `/harness-architect` para montar `.claude/` de app filho — o entregável é **`config/`**, **`stack_map`**, skills e testes. Registre o plano em `03-harness.md` como “evolução canônica — pacote descent”.
p: **Grill-me faz parte do SDD:** após `/novo-projeto`, rode **`/grill-me`** (skill) para stress-test; depois **`harness-define`** ou **`/novo-projeto salvar-grill`** grava `01-grill.md`.
p: **Briefs técnicos (Entrega 0–8):** copie **somente na linha indicada** — Entrega **0** nas linhas SDD Define/Design; Entregas **1–8** dentro de **`harness-build`** (uma por task). **Nunca** cole todos no `/novo-projeto`.

:::fluxo
item: hot | purple | SDD0 | Brainstorm | novo-projeto · grill-me · define
item: | accent | SDD1 | Design | harness-design · to-prd · ADR
item: | cyan | SDD2 | Tasks | to-tasks · salvar-tasks
item: | gold | SDD3 | Build | harness-build task 01 a 08 · validar
item: | green | SDD4 | Ship | harness-ship · install-harness no app

:::tabela
cabecalho: Linha | Fase SDD | Digite ou invoque no Cursor | Entrega técnica | Artefato no disco
linha: 1 | (git) | `/nova-branch` → nome feat/descent-native-install | — | branch de trabalho
linha: 2 | 0 Brainstorm | `/novo-projeto` + texto **Linha 2** abaixo | — | `.claude/projetos/descent-native-install/00-ideia.md`
linha: 3 | 0 Brainstorm | `/grill-me` ou skill `@grill-me` — stress-test do pacote descent | — | conversa (Q&A)
linha: 4 | 1 Define | `harness-define` **ou** `/novo-projeto salvar-grill` | — | `01-grill.md`
linha: 5 | 1 Define | `harness-define` + skill `new-adr` se quiser · cole **Entrega 0** | Entrega **0** Governança | `docs/adr/` + lista CHECK_* (sem kernel ainda)
linha: 6 | 2 Design | `@harness-design` + texto **Linha 6** (sem harness-architect) | — | instrução registrada
linha: 7 | 2 Design | `/to-prd` (via design ou skill `@to-prd`) | — | `PRD.md` na raiz do repo
linha: 8 | 2 Design | `/novo-projeto salvar-prd` | — | `02-prd.md` no slug
linha: 9 | 2 Design | `adversarial-judge` opcional — contestar PRD | — | registro consultivo
linha: 10 | 2 Design | Escreva `03-harness.md`: plano config/ + stack_map (não .claude filho) | — | `03-harness.md`
linha: 11 | 3 Build prep | `/to-tasks` + texto **Linha 11** | mapeia Entregas **1–8** | `tasks/descent-native-install/01-…` … `08-…`
linha: 12 | 3 Build prep | `/novo-projeto salvar-tasks` | — | `04-tasks-index.md`
linha: 13 | 3 Build | `@tasks/.../01-….md` + `@harness-build` + **Entrega 1** | Entrega **1** Workspace | YAML + template install
linha: 14 | 3 Build | task **02** + build + **Entrega 2** · `/validar` + evidence | Entrega **2** Condutor | `config/descent_gate/`
linha: 15 | 3 Build | task **03** + build + **Entrega 3** · gates | Entrega **3** Plano | consensus + compose schema
linha: 16 | 3 Build | task **04** + build + **Entrega 4** | Entrega **4** Selo | `authorization_gate/`
linha: 17 | 3 Build | tasks **05–07** + brief **Entrega 5–8** (fatias) | Entregas **5–7** Install | stack_map · wiring · tests/install
linha: 18 | 4 Ship | task **08** + `@harness-ship` · `/novo-projeto shippar` · `./install-harness` app | Entrega **8** Qualificar | filho com descent/ · ship canônico

:::tabela
cabecalho: Linha | Passo a passo (você) | Invocação | Terminou quando
linha: 1 | Confirme que está no repo canônico | `/nova-branch` → `feat/descent-native-install` | Branch ativa · working tree ok
linha: 2 | Inicie slug SDD | `/novo-projeto` + prompt **Linha 2** | Existe `00-ideia.md` e STATUS.md
linha: 3 | Stress-test do plano | `/grill-me` + prompt **Linha 3** | Q&A cobre riscos e papéis
linha: 4 | Grave grill estruturado | `harness-define` ou `/novo-projeto salvar-grill` | Existe `01-grill.md`
linha: 5 | ADR sem código | `harness-define` ou `new-adr` + **Entrega 0** | ADR em docs/adr/ · CHECK_* listados
linha: 6 | PRD sem architect filho | `@harness-design` + prompt **Linha 6** | Plano explícito: só canônico
linha: 7 | Gere PRD | `/to-prd` ou via design | `PRD.md` na raiz
linha: 8 | Checkpoint PRD no slug | `/novo-projeto salvar-prd` | `02-prd.md` no projeto
linha: 9 | Opcional contestar PRD | `@adversarial-judge` | Registro da contestação
linha: 10 | Plano de implementação | Editar `03-harness.md` (prompt **Linha 10**) | Lista config/ · stack_map · testes
linha: 11 | Fatie PRD em 8 tasks | `/to-tasks` + prompt **Linha 11** | `tasks/descent-native-install/01-…08-`
linha: 12 | Índice de tasks | `/novo-projeto salvar-tasks` | `04-tasks-index.md`
linha: 13 | Code task 01 | `@tasks/.../01-….md` `@harness-build` + Entrega 1 | `/validar` · evidence task 01
linha: 14 | Code task 02 | Mesmo padrão + Entrega 2 | descent_gate pytest fail-closed
linha: 15 | Code task 03 | Entrega 3 | consensus + CHECK_PLAN
linha: 16 | Code task 04 | Entrega 4 | authorization_gate
linha: 17 | Code tasks 05–07 | Entregas 5–7 fatiadas | stack_map · wiring · test install
linha: 18 | Fechar + provar | task 08 · `harness-ship` · `shippar` · `./install-harness` | Filho bloqueia pre/stamp

:::par
esquerda: green | SDD completo | grill-me antes do PRD | harness-design sem architect | build task a task
direita: red | Confusão comum | Pular grill | Colar Entregas 0–8 no passo 2 | architect no canônico

:::painel
kicker: Prompts — copie na linha indicada
cor: accent
p: Use a **tabela “Passo a passo”** acima como checklist. Cada bloco abaixo = **uma** mensagem ou comando — **não** junte várias linhas num único chat.

:::codigo
codigo: |
  # Linha 1 — terminal (comando /nova-branch ou equivalente git)
  Criar branch feat/descent-native-install a partir do tronco atualizado (fetch + ff-only no tronco antes).
  Não commitar direto em main/master.

:::codigo
codigo: |
  # Linha 2 — chat: primeiro input após /novo-projeto (agent harness-brainstorm)
  Ideia: evoluir o repositório agent-harness-canônico-v2 com pacote descida nativo,
  inspirado no rigor Converge+Seamwise+Task-Spec (guias 06–07 deste sketch), sem instalar o trio no app filho.
  Entregável final: /install-harness num app-example cria pastas descent/ e CLIs nativas (descent_gate, authorization).
  Tipo de projeto: evolução do framework (canônico). Slug: descent-native-install.
  Responda SI assessment e confirme slug.

:::codigo
codigo: |
  # Linha 3 — chat: /grill-me ou @grill-me (skill)
  Grill este plano de pacote descent no canônico.
  Pergunte: quem sequencia, quem decompõe plano, quem sela task, quem aceita entrega.
  Exigir fail-closed: pular fase ou build sem consensus deve falhar no terminal.
  Separar evidence-gate (depois da execução) de authorization-gate (antes do build).
  Filho nunca instala cvg/seamwise/taskspec.

:::codigo
codigo: |
  # Linha 4 — chat: harness-define OU comando /novo-projeto salvar-grill
  Estruture o Q&A do grill em 01-grill.md.
  Checklist: problema real, critérios testáveis, riscos de misturar papéis, escopo canônico vs filho.

:::codigo
codigo: |
  # Linha 5 — Entrega 0 — harness-define ou skill new-adr (AINDA SEM harness-build)
  Registrar ADR: autoridade 100% harness — descent_gate, plan-review, authorization_gate, install propaga ao filho.
  PRD deve exigir: install em app-example equipa descent/ sem Converge no PATH.
  Produzir lista CHECK_* (IDEA, GRILL, ADR, PLAN, CONSENSUS, TASK_STAMP, SHIP) como contrato.
  Proibido: implementar Python em config/descent_gate nesta etapa.

:::codigo
codigo: |
  # Linha 6 — chat: @harness-design
  Contexto: slug descent-native-install, 01-grill.md e ADR já existem.
  Gere PRD via /to-prd com critérios testáveis de install no filho.
  NÃO invoque /harness-architect — não montamos .claude de app; evoluímos config/ e install-harness.
  Ao final, preparar 03-harness.md listando kernels, contratos YAML e alterações no stack_map.

:::codigo
codigo: |
  # Linha 7 — normalmente o harness-design dispara; se precisar manualmente:
  /to-prd
  (ou @to-prd com o mesmo contexto do 01-grill.md e do ADR)

:::codigo
codigo: |
  # Linha 8 — comando após PRD.md gerado na raiz
  /novo-projeto salvar-prd

:::codigo
codigo: |
  # Linha 10 — editar .claude/projetos/descent-native-install/03-harness.md
  Plano de implementação (canônico):
  - config/contracts/descent-workspace.yaml
  - config/descent_gate/ e config/authorization_gate/
  - templates descent no install
  - stack_map categoria descent
  - tests/install/ e example app-descent-min
  Explicitar: foundation inalterada em papéis; pacote descent aditivo.

:::codigo
codigo: |
  # Linha 11 — chat: /to-tasks ou skill to-tasks
  Slug: descent-native-install.
  Quebre o PRD em exatamente 8 tasks em tasks/descent-native-install/01- até 08-.
  Mapeamento: 01 workspace · 02 descent_gate · 03 consensus/compose · 04 authorization
  · 05 stack_map · 06 wiring agents · 07 tests install · 08 example+ship.
  Cada task: critérios de aceite testáveis, escopo fechado, referência evidence-gate.

:::codigo
codigo: |
  # Linha 12 — comando
  /novo-projeto salvar-tasks

:::codigo
codigo: |
  # Linha 13 — task 01 · Entrega 1 (Workspace)
  @tasks/descent-native-install/01-workspace.md
  @harness-build
  Implemente SOMENTE a task 01. Não altere kernels das entregas 2–8 neste chat.
  Ao concluir: /validar · evidence-gate collect/check desta task · revisor se a DoD pedir.
  Brief (Entrega 1 — Workspace):
  - Criar config/contracts/descent-workspace.yaml (schema fechado, versionado).
  - Template descent/ (compose, consensus, etc.) pronto para COPY no install.
  - Registrar no plano o path no stack_map (implementação da categoria na task 05).
  - Critério: dry-run ou teste de install em diretório temporário cria scaffold descent/ sem erro.

:::codigo
codigo: |
  # Linha 14 — task 02 · Entrega 2 (Condutor)
  @tasks/descent-native-install/02-descent-gate.md
  @harness-build
  Implemente SOMENTE a task 02. Depende do workspace (Entrega 1) já mergeada.
  Ao concluir: /validar · evidence-gate collect/check · pytest que falha ao pular fase (fail-closed).
  Brief (Entrega 2 — Condutor):
  - Pacote config/descent_gate/: next, pre, CHECK_* alinhados ao contrato YAML.
  - CLI ou módulo python -m config.descent_gate — sem binários Converge no PATH.
  - Skill/command /descent-next (ou equivalente) só roteia; kernel arbitra sim/não.
  - Testes negativos: pre exit ≠ 0 sem handoff/consensus quando aplicável.

:::codigo
codigo: |
  # Linha 15 — task 03 · Entrega 3 (Barreira e plano)
  @tasks/descent-native-install/03-consensus-compose.md
  @harness-build
  Implemente SOMENTE a task 03. Não misture selo (Entrega 4) neste diff.
  Ao concluir: /validar · evidence-gate · CHECK_CONSENSUS e CHECK_PLAN fail-closed em pytest.
  Brief (Entrega 3 — Barreira e plano):
  - consensus/receipt.yaml no template descent; compose/ + plan-review skill.
  - CHECK_CONSENSUS antes de liberar build; CHECK_PLAN antes de /to-tasks na trilha descida.
  - Wiring consultivo adversarial-judge na trilha; tasks nascem signed_off false até stamp.
  - Documentar diferença: plano revisado ≠ evidence verde.

:::codigo
codigo: |
  # Linha 16 — task 04 · Entrega 4 (Selo e aceite)
  @tasks/descent-native-install/04-authorization-gate.md
  @harness-build
  Implemente SOMENTE a task 04. authorization_gate é ortogonal a evidence-gate.
  Ao concluir: /validar · evidence-gate · testes provando evidence ≠ stamp ≠ accept.
  Brief (Entrega 4 — Selo e aceite):
  - config/authorization_gate/: stamp (pré-build) + accept (pós-revisor).
  - harness-build wiring: não executar task sem TASK_STAMP válido quando trilha descida ativa.
  - Contrato YAML + CLI stamp/accept; exit codes fail-closed.
  - Pytest: merge/evidence verde sozinho não substitui carimbo.

:::codigo
codigo: |
  # Linha 17 — task 05 · Entrega 5 (stack_map)
  @tasks/descent-native-install/05-stack-map-descent.md
  @harness-build
  Implemente SOMENTE a task 05.
  Ao concluir: /validar · evidence-gate · teste que install plan lista categoria descent opt-in.
  Brief (Entrega 5 — Install stack_map):
  - Atualizar .claude/skills/install-harness/scripts/stack_map.json: categoria descent.
  - COPY templates + refs kernels; KEEP seeds foundation; reinstall não apaga .harness/ do filho.
  - Documentar no cheatsheet o que o humano confirma no Install Plan.

:::codigo
codigo: |
  # Linha 17 — task 06 · Entrega 6 (wiring agents)
  @tasks/descent-native-install/06-wiring-agents.md
  @harness-build
  Implemente SOMENTE a task 06. Espelhar .claude → .cursor na mesma sessão.
  Ao concluir: /validar · evidence-gate · agents/commands referenciam /descent-next e gates sem misturar papéis.
  Brief (Entrega 6 — Wiring):
  - Ajustar harness-build / harness-ship / plan-review para trilha descida quando marker ativo.
  - Commands e skills: roteiam; não implementam CHECK no markdown sozinho.
  - Atualizar install-harness SKILL se paths de propagacao mudarem.

:::codigo
codigo: |
  # Linha 17 — task 07 · Entrega 7 (tests install)
  @tasks/descent-native-install/07-tests-install.md
  @harness-build
  Implemente SOMENTE a task 07.
  Ao concluir: /validar · evidence-gate · pytest tests/install/ verde no canônico.
  Brief (Entrega 7 — Testes install):
  - tests/install/: fixture temp dir, install-harness dry-run ou subprocess controlado.
  - Assert: filho recebe descent/ + módulos config.*_gate importáveis.
  - Sem rede; sem secret real; placeholders only em maps.

:::codigo
codigo: |
  # Linha 18 — task 08 · Entrega 8 (qualificar + example)
  @tasks/descent-native-install/08-example-ship.md
  @harness-build
  Implemente SOMENTE a task 08 (example app + docs filho + eval_golden se no escopo da task).
  Ao concluir: /validar · evidence-gate · example reproduz bloqueio pre/stamp.
  Brief (Entrega 8 — Qualificar):
  - examples/app-descent-min/ (ou path acordado no PRD): dogfood pós-install.
  - Cheatsheet do filho: ordem descent vs foundation.
  - Preparar ship canônico (não substitui harness-ship abaixo).

:::codigo
codigo: |
  # Linha 18 — fechamento SDD (após task 08 mergeada)
  @harness-ship
  Fechar fluxo descent-native-install: scorecard, sync-context, eval ship-gate conforme DoD canônico.
  Depois: /novo-projeto shippar
  Terminal: ./install-harness /caminho/app-exemplo
  Provar no filho: python -m config.descent_gate pre --slug … falha sem artefato; stamp idem.

:::tabela
cabecalho: Comando ou agent | Tipo | Quando (linha)
linha: /nova-branch | command | 1
linha: /novo-projeto | command | 2
linha: /grill-me | skill | 3
linha: harness-define | agent | 4–5
linha: new-adr | skill | 5 opcional
linha: harness-design | agent | 6–7
linha: /to-prd | skill | 7
linha: /novo-projeto salvar-prd | command | 8
linha: adversarial-judge | agent | 9 opcional
linha: /to-tasks | skill | 11
linha: /novo-projeto salvar-tasks | command | 12
linha: harness-build | agent | 13–18 (tasks 01–08)
linha: /validar | command | cada task build
linha: harness-ship | agent | 18
linha: /novo-projeto shippar | command | 18
linha: ./install-harness | script | 18 (prova no filho)

:::caso
fonte: roadmap
p: **Leitura rápida:** você **não** cola Entregas 0–8 no `/novo-projeto`. Você **percorre o SDD**: brainstorm (2) → **grill (3–4)** → define + ADR Entrega 0 (5) → design + PRD (6–10) → **to-tasks (11–12)** → **build** com **um prompt por linha 13–18** (tasks 01–08) → **ship + install** no fechamento da linha 18.
p: **`STATUS.md`:** `cat .claude/projetos/descent-native-install/STATUS.md` — retome na linha que a fase SDD indicar.

:::chamada cyan | Retomar projeto | STATUS.md diz fase 0 → linha 3 grill · fase 1 → linha 6 design · tasks criadas → linha 13 build
:::chamada red | Não fazer | harness-architect neste slug · colar todas Entregas no chat · pular salvar-grill

:::leve
cor: accent
frase: **SDD 0–4 na ordem · grill-me incluso · Entrega 0 no define · Entregas 1–8 no build · linha 18 no filho.**

:::secao disco
num: 08
toc: No disco
kicker: Hoje vs alvo
cor: gold
titulo: Onde editar (canônico) vs rodar (filho).
intro: Paralelo ao [guia 06, sessão 08 — Onde fica no disco](../html-leitura/06-como-aproximar.html): **canônico** = onde você **escreve** kernels e install; **filho** = onde você **roda** `./install-harness` e prova bloqueios. Coluna **Path** = editar **antes** de propagar.

:::imagine
cor: gold
cena: Planta da fábrica do kit e planta do apartamento — martelar no endereço certo.

:::conceito
fonte: roadmap
p: Não crie `config/descent_gate/` **no filho** até o kernel existir no **canônico** e o install copiar refs.

:::tabela
cabecalho: Propriedade | Harness hoje | Alvo | Path canônico
linha: Sequenciar | context_builder | descent_gate | config/descent_gate/
linha: Decompor | to-tasks | compose + plan-review | templates descent/compose/
linha: Barreira | consultivo | consensus fail-closed | descent/consensus/receipt.yaml
linha: Selar | evidence critérios | authorization_gate | config/authorization_gate/
linha: Aceitar | revisor | accept record | wiring harness-build + revisor
linha: Propagar | foundation | + descent | install-harness stack_map.json

:::codigo
codigo: |
  # Evoluir (canônico):
  edit config/contracts/descent-workspace.yaml
  edit .claude/skills/install-harness/scripts/stack_map.json

  # Provar (filho):
  ./install-harness /path/meu-app
  cd /path/meu-app && python -m config.descent_gate pre --slug meu-projeto --phase 3

:::caso
fonte: implementacao
p: Cross-link: [06 sessão 08](../html-leitura/06-como-aproximar.html) · [04 harness](../html-leitura/04-harness-canonico-v2.html) · [master class orquestração](../../harness-master-class/html/01-orquestracao.html).

:::leve
cor: gold
frase: **Canônico = código dos gates; filho = produto equipado.**

:::secao revisao
num: 09
toc: Síntese
kicker: Checagem
cor: green
ritmo: fecho
titulo: Obra alinhada ao guia 06.
intro: Mesma história: trio = referência; entrega = harness + install no app.

:::cards
item: purple | Guia 06 sessão 02 | Papéis | Sequenciar · decompor · selar · aceitar — kernels distintos
item: accent | Guia 07 sessão 02 | Mapa | Lacuna (guia 06 sessão 03) → entrega no canônico
item: green | Guia 07 sessão 05 | Fases | Entregas técnicas 0–8 em uma visão
item: cyan | Filho | Install | foundation + descent — sem trio

:::checagem
item: Este guia instala Converge/Seamwise/Task-Spec no filho?
resp: **Não.** Kernels **nativos** no canônico; **`/install-harness`** copia para o app.
item: A ordem das sessões segue o guia 06?
resp: **Sim:** neste HTML, sessão 01 meta → 02 mapa (diagnóstico no guia 06 sessões 03–04) → 03 install (guia 06 sessão 05) → 04 kernels (guia 06 sessão 06) → 05 fases 0–8 → 06 armadilhas (guia 06 sessão 07) → 07 prompts SDD → 08 disco (guia 06 sessão 08) → 09 checagem.
item: Onde estão fases, prompts e paths?
resp: **Sessão 05** = mapa Entregas técnicas 0–8 · **07** = **linhas 1–18 SDD** + textos para colar · **08** = paths no disco.
item: O grill-me entra onde?
resp: **Linha 3–4** da sessão **07**: `/grill-me` depois do `/novo-projeto`, depois `harness-define` ou `salvar-grill` → `01-grill.md`. **Não** pule se você segue SDD completo.
item: Onde colo Entrega 0 vs Entregas 1–8?
resp: **Entrega 0** (governança ADR) na **linha 5** — define/new-adr, **sem** harness-build. **Entregas 1–4** = prompts **linhas 13–16** · **5–7** = três prompts na **linha 17** · **8** = prompt **linha 18** (task 08) + fechamento ship/install.
item: harness-architect neste projeto?
resp: **Não** — você evolui o **canônico**. Use **harness-design** + **03-harness.md** com plano `config/` e stack_map (linha 6 e 10).
item: Próximo passo se estou zerado?
resp: Linha **1** `/nova-branch` → linha **2** `/novo-projeto` → linha **3** `/grill-me` — sessão **07**.
chamada: green | Retomar diagnóstico | [Guia 06 sessão 03](../html-leitura/06-como-aproximar.html) se precisar relembrar lacunas

:::leve
cor: green
frase: **Canônico evolui; filho receibe o kit — leia o guia 06 para o porquê; use o guia 07 para o como.**
