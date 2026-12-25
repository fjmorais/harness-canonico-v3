---
formato: guia
titulo: Introdução
descricao: Guia de leitura da master class do Agent Harness. O que é o framework, para que servem os arquivos de contexto, duas IDEs e como gerar estes HTMLs.
dia: Sessão 0 · Antes das oito camadas
papel: Introdução
rodape: Master class · Sessão 0 · Introdução
fechamento: O modelo esquece. O disco lembra — se você souber onde escrever e quando sincronizar.
fontes: Agent Harness Canônico v2, docs/get-started, skill install-harness e make-slide-bootcamp-style. Analogias deste guia.
idioma: pt-BR
perfil: leitura-dark-factory
fonte: guia | estudo | docs/get-started/HARNESS-GUIDE.md
fonte: como-usar | estudo | docs/get-started/COMO-USAR.md
fonte: install | estudo | .cursor/skills/install-harness/SKILL.md
fonte: sync | estudo | .cursor/skills/sync-context/SKILL.md
fonte: masterclass | estudo | sketch/harness-master-class/README.md
fonte: claude-template | estudo | .cursor/skills/harness-architect/references/claude-dir-templates.md
fonte: contexto | estudo | docs/context-builder-cheatsheet.md
fonte: memoria | estudo | docs/memory-gate-cheatsheet.md
fonte: devloop | estudo | docs/get-started/DEV-LOOP.md
---

:::hero
tag: Master class · Agent Harness
eyebrow: Guia de leitura · Sessão 0
titulo: O agente esquece.
destaque: O harness lembra no disco.
lede: Esta pasta reúne **oito capítulos** ([01](../html/01-orquestracao.html)–[08](../html/08-governanca.html)) sobre **camadas** do método — ordem, contexto, memória, ferramentas, retomada, provas, taxímetro e freio. **Antes** de entrar nelas, este guia responde: **o que é o harness**, **por que tantos arquivos `.md`**, **onde moram**, **como nascem** e **como se relacionam** com **Claude Code**, **Cursor** e outras IDEs.
citacao: Contexto no chat some. Contexto no repositório fica.
glosa: Não é curso de programação — é mapa do **palco** em volta do modelo.
papel: Introdução
lentes: Analista, desenvolvedor e quem instala o harness no projeto
limite: Não substitui o HARNESS-GUIDE completo — abre a porta.
leitura: Leia **esta sessão 0** uma vez. Depois siga **01 → 08** na ordem. Use o exemplo **relatório mensal** que atravessa todos os capítulos.
ritmo: purple | O mapa | onde tudo mora
ritmo: gold | Imagine | a cena, em linguagem de todo dia
ritmo: accent | Por dentro | a ideia, sem jargão
ritmo: cyan | Na planta | pastas e nomes
ritmo: green | Leve daqui | uma frase

:::secao harness
num: 01
toc: O harness
kicker: O modelo mental
cor: purple
titulo: Harness é tudo em volta do modelo — não o modelo.
intro: Você não contrata só um **chat inteligente**. Contrata **ordem**, **limites**, **prova** e **memória escrita** para o trabalho de software com agente.

:::imagine
cor: purple
cena: Um teatro. O **ator** improvisa bem. O **palco** tem roteiro na parede, marca no chão, fiscal de entrada e caderno de ocorrências. Sem palco, o ator corre rápido — **para o lado errado**.

:::conceito
fonte: guia
p: **Agent Harness** (método deste repositório canônico) empacota: **agents** (quem faz cada fase), **skills** (receitas), **rules** (invariantes), **KBs** (conhecimento de biblioteca), **commands** (atalhos), **kernels** em Python (evidence, fluxo, memória, etc.) e **arquivos de contexto** que a IDE injeta no prompt.
p: O **projeto filho** (seu pipeline, app ou relatório) recebe isso via **`/install-harness`**. O **canônico** (este repo framework) é a **fonte** que evolui e propaga.

:::caso
fonte: masterclass
p: A **master class** em `sketch/harness-master-class/html/` conta a história de um pedido fictício — **relatório mensal** — passando pelas **oito camadas**. Você lê como **guia de leitura**, não como manual de API.

:::leve
cor: purple
frase: Modelo = ator. Harness = palco, roteiro e fiscal.

:::secao por-que-md
num: 02
toc: Por que tantos .md
kicker: Memória externa
cor: gold
titulo: A conversa some. O arquivo fica.
intro: A maior parte dos `.md` **não é decoração** — é **memória de trabalho** para humano **e** agente na **próxima** sessão.

:::imagine
cor: gold
cena: Reunião longa **sem ata**. Na segunda-feira ninguém lembra o combinado. Com **ata escrita**, quem entrou tarde alinha em dez minutos. Os `.md` do harness são **atas** do projeto — só que vivem no Git.

:::conceito
fonte: sync
p: Chat **não é** banco de dados. Fechou a janela, mudou de IDE ou estourou contexto — **sumiu** o que não virou arquivo. Por isso existem camadas de **contexto** (cap. 2), **memória** (cap. 3) e **handoff**: transformar decisão em **texto versionado**.
p: **Boas práticas:** escrever **critérios testáveis** cedo; **não** duplicar a mesma regra em dez lugares; **sincronizar** no fechamento (`/sync-context`) para `CLAUDE.md` descrever o código **de hoje**, não o de mês passado.

:::caso
fonte: contexto
p: Fase **design** pediu consultar docs de uma lib. Isso ficou no **manifesto de contexto** da fase — não na cabeça do analista. Fase seguinte **lê o manifesto**, não adivinha.

:::leve
cor: gold
frase: Se não está no disco, não existe para o próximo agente.

:::secao duas-ides
num: 03
toc: Duas IDEs
kicker: Claude e Cursor
cor: accent
titulo: CLAUDE.md e AGENTS.md — mesmo palco, portas diferentes.
intro: Muita equipe usa **Claude Code** num dia e **Cursor** noutro. O harness **espelha** artefatos para as duas.

:::imagine
cor: accent
cena: Manual da fábrica em **português** e **inglês** — **mesmo conteúdo**, leitores diferentes. Não são dois manuais concorrentes; são **duas entradas** para o mesmo prédio.

:::conceito
fonte: claude-template
p: **`CLAUDE.md`** (raiz do projeto): guia principal para **Claude Code** — invariantes, comandos, o que o agente **pode** e **não pode**, links para rules e fluxo SDD. Nasce no **`/harness-architect`** e evolui com **`/sync-context`**.
p: **`AGENTS.md`**: guia para **Cursor** — em geral **derivado** do `CLAUDE.md` por script (`sync-context`). **Não edite à mão** salvo blocos marcados “agents-only”; senão a próxima sync **sobrescreve** e você perde trabalho.
p: **`.claude/`** e **`.cursor/`**: mesma árvore lógica (agents, skills, rules, kb, commands). Rule `.md` no Claude vira **`.mdc`** no Cursor. **Invariante do canônico:** editou um lado, **espelhe** o outro na mesma sessão.

:::tabela
cabecalho: IDE / runtime | Arquivo que lê primeiro | Onde clicar ou @
linha: **Claude Code** | `CLAUDE.md` | `.claude/agents/`, `.claude/skills/`, commands
linha: **Cursor** | `AGENTS.md` + rules | `.cursor/agents/`, `@.cursor/rules/`
linha: **Outras** (Copilot, etc.) | Copie o essencial | Adapte — método não trava uma marca só

:::caso
fonte: guia
p: Analista abre **Cursor** para task pontual: `@.cursor/agents/workflow/harness-build.md` + rules. Tech lead revisa no **Claude Code** com o mesmo repo — lê **`CLAUDE.md`**. **Um repositório**, **dois leitores**, **um** conjunto de rules sincronizado.

:::leve
cor: accent
frase: CLAUDE.md fala com Claude. AGENTS.md fala com Cursor. A verdade operacional deve bater.

:::secao mapa-raiz
num: 04
toc: Mapa na raiz
kicker: Arquivos vitais
cor: cyan
titulo: O que fica na raiz — e para quê.
intro: Tabela de **referência rápida**. Caminhos são do **projeto com harness instalado** (filho). Canônico tem ainda `config/`, `tests/`, `docs/guia/`, etc.

:::imagine
cor: cyan
cena: Gavetas na entrada do escritório: **crachá** (quem somos), **planta** (como o prédio funciona), **livro de visitas** (decisões). Cada `.md` na raiz é uma gaveta.

:::tabela
cabecalho: Arquivo | Para que serve (simples) | Quem escreve / atualiza
linha: **`CLAUDE.md`** | Manual do agente no Claude — regras do **projeto** | harness-architect, depois sync-context
linha: **`AGENTS.md`** | Manual no Cursor (espelho derivado) | Script sync — **não** editar solto
linha: **`CONTEXT.md`** | Vocabulário do domínio, stack, decisões vivas | Humano + `/sync-context` + grill-with-docs
linha: **`README.md`** | Cartão de visitas **público** do repo | `/make-readme` ou humano
linha: **`PRD.md`** | Requisitos fechados (às vezes na raiz) | `/to-prd` + harness-design
linha: **`tasks/{slug}/`** | Fatias de implementação com critérios | `/to-tasks` + harness-build
linha: **`metrics/entregas.jsonl`** | Uma linha por task entregue (prova de fechamento) | harness-build / ship
linha: **`docs/adr/`** | Decisões contestáveis registradas | `/new-adr`
linha: **`.harness/`** | Estado local (evidence, memória, budget, policies…) | Kernels + install — **gitignore**
linha: **`.claude/harness-manifest.json`** | Memória do install (o que veio do canônico) | `/install-harness`

:::conceito
fonte: install
p: **`/install-harness`** copia ou atualiza `.claude/` (e espelho `.cursor/`), contratos, hooks, seed em `.harness/` onde aplicável. **Não** substitui **`CLAUDE.md` do seu domínio** — o architect **gera** a partir do PRD.

:::caso
fonte: guia
p: Projeto **relatório mensal** após install: raiz tem `CLAUDE.md` declarando SI, comando `/validar`, path de tasks; `CONTEXT.md` com siglas do BI; `tasks/relatorio-mensal/01-….md` com critérios testáveis.

:::leve
cor: cyan
frase: Raiz = crachá + manual + lista de entregas. Detalhe do fluxo mora em `.claude/projetos/`.

:::secao mapa-projeto
num: 05
toc: Pasta do slug
kicker: SDD por projeto
cor: green
titulo: `.claude/projetos/{slug}/` — a pasta do **seu** pedido.
intro: Cada fluxo SDD (ex.: `relatorio-mensal`) ganha **slug** e **pasta própria**. No Cursor, espelho em **`.cursor/projetos/{slug}/`** quando existir.

:::imagine
cor: green
cena: **Um processo numa pasta de arquivo**: contrato, atas e recibos **juntos**. O **slug** é o nome no rótulo; **STATUS.md** é a **folha de rosto** — “estamos na etapa X”.

:::tabela
cabecalho: Arquivo (padrão) | O que guarda
linha: **`STATUS.md`** | Fase atual, checklist, link mental do fluxo
linha: **`00-ideia.md`** | Ideia + SI + tipo (app / pipeline / …)
linha: **`01-grill.md`** | Requisitos da entrevista
linha: **`02-prd.md`** | PRD arquivado do fluxo
linha: **`03-harness.md`** | Decisões do harness-architect
linha: **`04-tasks-index.md`** | Índice das tasks locais
linha: **`05-retro.md`** | Retrospectiva no ship
linha: **`HANDOFF.md`** | Passagem entre **fases** (context-builder)
linha: **`context-manifest.yaml`** | Pacote de contexto da fase ativa
linha: **`evidencias/`** | Recibos por task (evidence-gate)
linha: **`fluxo/`** | Telemetria live (`live.html`) — local, gitignore em partes

:::conceito
fonte: contexto
p: **Context-builder** (cap. 2) **monta** o pacote por fase — o que ler, quais skills, quais tools. **Memory-gate** (cap. 3) guarda **lições** em `.harness/memory/` no fechamento. **Introdução** só aponta: **slug** concentra a **história**; raiz concentra **regras globais**.

:::caso
fonte: masterclass
p: Master class usa o **mesmo slug** nos capítulos 1–8 para você **não** reaprender com projeto diferente a cada HTML.

:::leve
cor: green
frase: **Um pedido, uma pasta** — o **slug** é o nome dela. Antes de seguir, abra **STATUS.md**: é o “onde paramos” do fluxo SDD.

:::secao nasce
num: 06
toc: Como nasce
kicker: Do zero ao disco
cor: silver
titulo: Quem cria cada arquivo — e quando.
intro: **Não** existe botão “gerar tudo”. Existe **ordem** (cap. 1) e **agents** que gravam nos lugares certos.

:::imagine
cor: silver
cena: Construir casa **sem planta**: cada pedreiro improvisa. Com **plantas por fase** (ideia, alvará, obra, vistoria), o próximo time sabe onde parou.

:::conceito
fonte: guia
p: Cada **fase SDD** grava **papel** em `.claude/projetos/{slug}/`. **Install** traz o **método**; **brainstorm** traz o **seu** pedido; **build** traz **código** e **evidência**.

:::caso
fonte: guia
p: **`/novo-projeto`** no filho cria `00-ideia.md`. **`/to-tasks`** cria `tasks/relatorio-mensal/01-….md`. **`harness-ship`** fecha `05-retro.md` e dispara sync — **sem** sync, `CONTEXT.md` mente na semana seguinte.

:::fluxo
item: hot | purple | 0 | `/novo-projeto` | Brainstorm → `00-ideia.md` + STATUS
item: | gold | 1 | Grill + define | `01-grill.md`
item: | accent | 2 | Design | PRD + `/harness-architect` → `CLAUDE.md`, `.claude/`
item: | cyan | 3 | `/to-tasks` | `tasks/{slug}/NN-*.md`
item: | green | 4 | harness-build | Código + testes + evidências
item: | silver | 5 | harness-ship | Retro + **`/sync-context`**

:::tabela
cabecalho: Você quer… | Comando / agent | Artefato principal
linha: Instalar harness no repo | `/install-harness` | `.claude/`, manifest, seeds
linha: Atualizar do canônico | `/install-harness` (modo atualização) | Diff no Install Plan
linha: Alinhar docs com código | `/sync-context` | CLAUDE, AGENTS, CONTEXT
linha: Task pontual (1–4 h) | `/dev` + prompt-crafter | `.claude/dev/tasks/PROMPT_*.md`
linha: Decisão importante | `/new-adr` | `docs/adr/NNN-….md`
linha: Aula visual (como esta) | `make-slide-bootcamp-style` | `roteiros/*.md` → `html/*.html`

:::prosa
p: **Canônico vs filho:** este repositório **é** o framework. Seu pipeline **instala** dele. Master class **explica** o framework; **não** substitui install no seu repo de produto.

:::leve
cor: silver
frase: Arquivo nasce na fase certa — ou vira mentira na próxima sessão.

:::secao sdd-dev-atualiza
num: 07
toc: SDD, Dev e atualização
kicker: Quem mexe em quê
cor: accent
titulo: Nem tudo nasce no SDD — mas o **pacote completo** do slug, sim.
intro: Resposta curta: a **história do projeto** (`00-ideia` … `05-retro`, tasks, evidências, handoff por fase) é **SDD** (`/novo-projeto` → `harness-*`). O **Dev Loop** (`/dev`) usa **outra pasta** e **não substitui** esse pacote — mas **pode** (e deve, no fechamento) **alinhar** os `.md` da **raiz** se o código mudou.

:::imagine
cor: accent
cena: **Reforma no apartamento** (Dev: trocar torneira, 2 h) vs **construir prédio** (SDD: alvará, planta, vistoria). Nos dois casos você atualiza o **manual do prédio** na entrada (`CLAUDE.md`, `CONTEXT.md`) — no SDD isso é **ritual no ship**; no Dev, no passo **SYNC** ao terminar.

:::conceito
fonte: devloop
p: **SDD** = trilha por **fase** (cada passo grava arquivos em **lugares fixos**). **Dev** = trilha **curta** em `.claude/dev/`. Os dois podem **alinhar a raiz** com **`/sync-context`** quando o **código** mudou.

:::fluxo
item: hot | purple | 0 | Brainstorm | `00-ideia.md`, `STATUS.md` no slug
item: | gold | 1 | Grill / define | `01-grill.md`
item: | accent | 2 | Design | `02-prd.md`, `03-harness.md`, **`CLAUDE.md`**, `.claude/`
item: | cyan | 3 | Tasks | `tasks/{slug}/`, `04-tasks-index.md`
item: | green | 4 | Build | código, `evidencias/`, **`HANDOFF`** + manifesto **a cada saída de fase**
item: | silver | 5 | Ship | `05-retro.md`, **`/sync-context`**, memory extract, `entregas.jsonl`

:::tabela
cabecalho: Momento SDD | O que grava ou atualiza | Onde fica
linha: **Saída de fase** (brainstorm → design → build…) | `HANDOFF.md`, `context-manifest.yaml` | `.claude/projetos/{slug}/`
linha: **Build** (por task) | Manifestos e logs do evidence-gate | `{slug}/evidencias/` + `evidencias/tasks/`
linha: **Ship** (fechamento) | Retro, sync da raiz, lições de sessão | `05-retro.md`, **`CLAUDE` / `CONTEXT` / `AGENTS`**, `.harness/memory/`
linha: **Decisão contestável** (qualquer fase) | ADR registrada | `docs/adr/NNN-….md`
linha: **Stack ou domínio mudou** | Vocabulário e invariantes | **`CONTEXT.md`**, **`CLAUDE.md`** (+ sync **AGENTS**)

:::fluxo
item: | accent | D0 | `/dev` + crafter | `PROMPT_*.md` em `.claude/dev/tasks/`
item: | cyan | D1 | dev-loop-executor | Código, `PROGRESS_*.md`, logs, ledger
item: hot | green | D2 | **SYNC** (`EXIT_COMPLETE`) | Drift check → **`/sync-context`** na raiz (opcional, não bloqueia)

:::painel
kicker: Dev Loop — o que **não** faz
cor: accent
p: **Não** cria `00-ideia`, PRD do slug, `tasks/{slug}/` SDD, `05-retro` nem evidence-gate do fluxo longo.
p: Telemetria opcional: **`dev-loop-{nome}/fluxo/`** — pasta **diferente** do slug do relatório mensal.
p: **SYNC** no fim: alinha **`CLAUDE.md`**, **`CONTEXT.md`**, **`AGENTS.md`** com o código; drift vira **pendência humana**, não trava a saída.

:::tabela
cabecalho: Arquivo / pasta | Criado / atualizado no **SDD** | No **Dev Loop** (`/dev`)
linha: **`00-ideia` … `05-retro`** (slug) | Sim — fase a fase | Não (salvo você copiar à mão)
linha: **`tasks/{slug}/NN-*.md`** | Sim — `/to-tasks` + build | Não — Dev usa **PROMPT_*.md** em `.claude/dev/tasks/`
linha: **`HANDOFF.md`** (slug) | Sim — saída de fase (`context-builder write`) | Não automático
linha: **`evidencias/`** + evidence-gate | Sim — tasks SDD com manifesto | Não — Dev não substitui prova de task SDD
linha: **`metrics/entregas.jsonl`** | Sim — fechamento de task SDD | Não — salvo registrar à mão
linha: **`CLAUDE.md`**, **`CONTEXT.md`** | Sim — architect + sync no ship (+ grill-with-docs) | **Pode** — passo **SYNC** no fim do loop
linha: **`AGENTS.md`** | Sim — derivado no sync | **Pode** — mesmo sync (script a partir do CLAUDE)
linha: **`.harness/memory/`** | Sim — extract no ship (memory-gate) | Não automático no Dev
linha: **`PROMPT_*.md`**, **`PROGRESS_*.md`** | Não | Sim — coração do Dev

:::caso
fonte: devloop
p: Time já tem slug **relatório mensal** no SDD e precisa **só** ajustar um parser (2 h): usa **`/dev`**. Código muda; no fim o loop **SYNC** aponta drift em `CONTEXT.md`. Analista confirma sync — **sem** abrir fase 3 de novo. Se a mudança **mudar requisito de produto**, volte ao SDD (task nova ou fase design).

:::chamada accent | Resposta direta | **“Só SDD atualiza os `.md`?”** — **Quase.** O **pacote do slug** e **provas de entrega SDD** são **SDD**. **Raiz** (`CLAUDE`, `CONTEXT`, `AGENTS`) também **podem** ser atualizados no **fechamento do Dev** e **sempre** podem ser atualizados **manualmente** ou com **`/sync-context`** quando você editou código fora de qualquer fluxo.

:::leve
cor: accent
frase: SDD = pasta do pedido + provas. Dev = task curta + sync da raiz se o código mudou.

:::secao atualizar-manual
num: 08
toc: Atualizar à mão
kicker: Quando não há agente
cor: cyan
titulo: Processo manual — seguro e na ordem certa.
intro: Manual **não** significa “ignorar o método”. Significa: **humano** edita o **arquivo certo**, depois **deriva** o espelho e **checa drift**.

:::imagine
cor: cyan
cena: Atualizar **cadastro** no hospital: primeiro o **prontuário oficial**, depois a **etiqueta na pulseira**. `CLAUDE.md` é o prontuário; `AGENTS.md` é a pulseira — **não** troque só a pulseira.

:::conceito
fonte: sync
p: **Oito passos em ordem.** **`CLAUDE.md`** é o manual que o **Claude Code** carrega — trate como **fonte**. **`AGENTS.md`** é o que o **Cursor** lê — **cópia derivada**; não reescreva o arquivo inteiro à mão. **`CONTEXT.md`** alimenta **as duas** IDEs (vocabulário do produto).

:::fluxo
item: hot | cyan | 1 | Drift | Relatório **antes** de prometer feature no `.md`
item: | accent | 2 | **CLAUDE.md** | Invariantes e comandos — **Claude Code**
item: | green | 3 | **AGENTS.md** | Derivar do CLAUDE — **Cursor**
item: | gold | 4 | **CONTEXT.md** | Domínio e regras de negócio
item: | purple | 5 | **HANDOFF** (slug) | Passagem entre fases SDD
item: | silver | 6 | **ADR** | Decisão contestável no Git
item: | cyan | 7 | **Task SDD** | Critério testável + gates se “pronta”
item: | red | 8 | **STATUS** | Só se souber a fase; senão retome o agent

:::tabela
cabecalho: Passo | Arquivo | Quem lê | O que fazer | Comando / skill
linha: **1** | — | — | Stack ou código mudou: **não invente** no texto | `check_context_drift.py --warn` (ou `--check` em CI)
linha: **2** | **`CLAUDE.md`** | **Claude Code** | Editar invariantes, comandos, links — **fonte** | Edição manual ou `/sync-context` (após drift)
linha: **3** | **`AGENTS.md`** | **Cursor** | **Não** editar solto; regerar do CLAUDE | `sync_agents_from_claude.py --diff` → `--apply` ou **`/sync-context`**
linha: **4** | **`CONTEXT.md`** | **Claude + Cursor** | O que o produto **é** (não só “como rodar teste”) | Edição manual + sync no ship/Dev
linha: **5** | **`HANDOFF.md`** | Agents do fluxo SDD | Só seção **Context** na fase válida | **context-handoff** ou `context_builder write --slug … --phase N`
linha: **6** | **`docs/adr/`** | Equipe | Decisão que alguém vai contestar depois | **`/new-adr`** — não só chat
linha: **7** | **`tasks/{slug}/`** | harness-build | Critério **testável**; “pronta” exige prova | evidence-gate + **`/validar`** (DoD)
linha: **8** | **`STATUS.md`** | Você | Marcar fase **só** se tiver certeza | Preferível **retomar o agent** da fase

:::codigo
titulo: Passo 1 — checar drift (só leitura)
lang: bash
codigo: |
  python3 .claude/skills/sync-context/scripts/check_context_drift.py --warn

:::caso
fonte: sync
p: Analista editou **`AGENTS.md`** direto no **Cursor** durante uma task. Semana depois, **`/sync-context`** no ship **sobrescreve** o AGENTS. Lição: mudança duradoura vai no **`CLAUDE.md`** (Claude Code / fonte, ou bloco **agents-only**) e depois **`--apply`** no script — o Cursor passa a ver o espelho certo.

:::tabela
cabecalho: Situação | O que fazer (manual ou comando)
linha: “O agente não sabe mais nossa stack” | Drift check → editar **`CLAUDE.md`** → sync **`AGENTS.md`**
linha: “Mudamos regra de negócio do relatório” | **`CONTEXT.md`** + task ou PRD no slug; ADR se for decisão grossa
linha: “Fechei sessão no meio da fase” | **HANDOFF** via context-builder ou notas até retomar harness-build
linha: “Só fiz um utilitário com `/dev`” | Confirmar **SYNC** do Dev ou rodar **`/sync-context`** você mesmo
linha: “Quero espelhar Claude ↔ Cursor” | Copiar árvore **`.claude/` → `.cursor/`** (rules `.md` → `.mdc`) na **mesma sessão**

:::leve
cor: cyan
frase: Edite **CLAUDE** (Claude Code). Derive **AGENTS** (Cursor). **CONTEXT** serve às duas. Drift antes de mentir no manual.

:::secao masterclass
num: 09
toc: Esta master class
kicker: HTML e roteiro
cor: gold
titulo: Onde estão estes guias — e como **não** editar HTML na mão.
intro: Pasta: `sketch/harness-master-class/`. Leitura: **`html/`**. Fonte: **`roteiros/*.md`**.

:::imagine
cor: gold
cena: **Receita** na cozinha, **prato** na mesa. Comer o prato sem receita impede repetir o sabor. Aqui a **receita** é o roteiro markdown; o **prato** é o HTML.

:::conceito
fonte: masterclass
p: **Fluxo correto:** editar `sketch/harness-master-class/roteiros/NN-nome.md` → rodar **build** → abrir `html/NN-nome.html`. Espelhar cópia em `sketch/harness-master-class/NN-nome.md` se for convenção do sketch.
p: Comando (na raiz do canônico):

:::codigo
titulo: Gerar ou validar um capítulo
lang: bash
codigo: |
  python3 .cursor/skills/make-slide-bootcamp-style/scripts/build.py \
    sketch/harness-master-class/roteiros/00-introducao.md \
    -o sketch/harness-master-class/html/00-introducao.html \
    --check

:::tabela
cabecalho: Arquivo | Papel
linha: `roteiros/00-introducao.md` … `08-governanca.md` | **Fonte** — prosa, tabelas, analogias
linha: `html/00-introducao.html` … `08-governanca.html` | **Saída** — guia de leitura visual
linha: `01`–`08` | Oito **camadas** do método (mapa orbital nos HTML 01–08)
linha: **`00` (este)** | **Antes** das camadas — mapa de arquivos e IDEs

:::caso
fonte: masterclass
p: Você abre `06-avaliacao.html` no browser para estudar eval — se notar typo, corrija **`roteiros/06-avaliacao.md`** e rode build de novo. O HTML **regenerado** mantém estilo e mapa orbital intactos.

:::chamada gold | Ordem de leitura sugerida | **00** (mapa) → **01** orquestração → … → **08** governança. Mesmo exemplo **relatório mensal** em todos.

:::leve
cor: gold
frase: Markdown é a receita. HTML é o prato. `--check` é provar que a receita está válida.

:::secao praticas
num: 10
toc: Boas práticas
kicker: Evite dor
cor: red
titulo: Sete hábitos que salvam a próxima sessão.
intro: Lista curta — detalhe nos capítulos **01–08** e no **HARNESS-GUIDE**.

:::imagine
cor: red
cena: Desligar o carro **sem puxar freio de mão** num morro. Funciona até não funcionar. Hábitos abaixo são o **freio de mão** do trabalho com agente.

:::conceito
fonte: guia
p: O harness **não** substitui **julgmento humano** — reduz **surpresa**: contexto errado, secret no commit, task sem prova, docs mentindo sobre o código.

:::tabela
cabecalho: Hábito | Por quê
linha: **Critério testável** na task | “Melhorar X” não é prova — cap. 1 e 6
linha: **`/sync-context` no ship** | CLAUDE/CONTEXT desatualizado = agente errado
linha: **Não editar AGENTS.md** solto | Use CLAUDE + sync, ou bloco agents-only
linha: **Espelhar .claude ↔ .cursor** | Divergência = regra diferente por IDE
linha: **Install Plan antes de copiar** | `/install-harness` — nunca copiar canônico à mão
linha: **ADR antes de decisão grossa** | Futuro você agradece
linha: **Master class: roteiro → build** | HTML manual quebra `--check` na próxima vez

:::conceito
fonte: guia
p: **Git:** branch de trabalho, não tronco direto (rule git-hygiene). **Segurança:** sem secret no commit; PII mascarado (rule segurança). **Honestidade:** gates locais **não** substituem portal remoto (cap. 8).

:::caso
fonte: masterclass
p: Analista pula sessão 0, vai direto ao cap. 6 **eval** — confunde **prova da franquia** com **prova do relatório**. Sessão 0 + cap. 6 juntos evitam essa armadilha.

:::leve
cor: red
frase: Boas práticas são o preço de um agente que não depende de quem estava na sala ontem.

:::secao revisao
ritmo: fecho
num: 11
toc: Revisão
kicker: Antes do cap. 01
cor: green
titulo: Se você explica isto a um colega, pode abrir a camada 1.
intro: Use o **+** na checagem se quiser cola. Depois abra [01 Orquestração](../html/01-orquestracao.html).

:::cards
item: purple | Verdade 01 | Palco ≠ ator. | Harness = ordem, limite, prova, memória em arquivo.
item: gold | Verdade 02 | Disco ≠ chat. | `.md` e YAML são memória de equipe.
item: cyan | Verdade 03 | Duas portas. | CLAUDE.md e AGENTS.md — mesmo método, IDEs diferentes.
item: accent | Verdade 04 | SDD ≠ Dev. | Slug + tasks + evidência = SDD; PROMPT + PROGRESS = Dev; raiz pode sync nos dois.

:::fluxo
item: | accent | 1 | Sessão 0 | Mapa de arquivos e IDEs (você está aqui)
item: | purple | 2 | Caps. 1–8 | Camadas do método no exemplo relatório mensal
item: hot | green | 3 | Projeto filho | `/install-harness` + SDD no **seu** repo

:::checagem
item: Dizer em uma frase o que é **harness** neste método.
resp: Tudo **em volta** do modelo — agents, rules, kernels, contexto em arquivo — para trabalho **ordenado** e **provável**.
item: Por que **muitos `.md`**?
resp: Chat **some**; arquivo **fica** — memória, decisão, critério e handoff para próxima sessão/IDE.
item: Diferença **`CLAUDE.md`** vs **`AGENTS.md`**.
resp: **CLAUDE** = guia Claude Code (fonte). **AGENTS** = guia Cursor, **derivado** — não editar solto.
item: Onde fica a história do slug **relatório mensal**?
resp: `.claude/projetos/{slug}/` — ideia, grill, PRD, handoff, evidências, fluxo; tasks em `tasks/{slug}/`.
item: Como **gerar** um HTML desta master class?
resp: Editar `roteiros/NN.md` → `build.py` → `html/NN.html` com **`--check`** — não editar HTML à mão.
item: Ordem de leitura dos capítulos?
resp: **00** → **01** … **08**; mesmo fio **relatório mensal**; mapa orbital nos **01–08** (camadas 1–8).
item: O que **`/install-harness`** **não** faz?
resp: **Não** substitui PRD/tasks do **seu** produto; **não** copia manualmente — é o único mecanismo de propagar o canônico.
item: Os `.md` são atualizados **só** no SDD?
resp: **Pacote do slug** (ideia→retro, tasks SDD, evidências, handoff por fase) = **SDD**. **`CLAUDE` / `CONTEXT` / `AGENTS`** também no **SYNC** do **Dev** ou com **`/sync-context`** manual.
item: O **Dev Loop** atualiza quais arquivos?
resp: **`PROMPT_*`**, **`PROGRESS_*`**, logs, ledger; no fim **pode** rodar **sync** da **raiz** — **não** fecha retro SDD nem evidence-gate do slug.
item: Ordem manual segura para **`AGENTS.md`**?
resp: Editar **`CLAUDE.md`** → `sync_agents_from_claude.py --apply` ou **`/sync-context`** — **não** editar AGENTS solto.

:::linha
item: purple | Sessão 0 | Este guia | Mapa antes das camadas
item: gold | Sessões 1–8 | `html/01`–`08` | Ordem, contexto, memória … governança
item: green | Depois | HARNESS-GUIDE | Referência no projeto filho

:::leve
cor: green
frase: Próximo passo: [01 Orquestração](../html/01-orquestracao.html) — quem faz o quê, em que ordem.
