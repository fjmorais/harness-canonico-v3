---
formato: guia
titulo: Converge — o coordenador
descricao: Guia de leitura conceitual sobre o papel do Converge e sua relação com Seamwise e Task-Spec.
idioma: pt-BR
dia: Sessão 1 de 6
papel: Coordenador
rodape: Sessão 1 · Converge
fechamento: Coordenar bem é fazer cada autoridade agir na hora certa, sem tomar o lugar dela.
fontes: Sketch comparativo do harness canônico v2, leitura de 16 de outubro de 2026.
perfil: leitura-dark-factory
fonte: converge | estudo | ../01-converge.md
---

:::hero
tag: Guia de leitura · Sessão 1
eyebrow: Conceito e relações
titulo: Converge não faz tudo.
destaque: Ele faz tudo chegar na ordem.
lede: Pense num regente que não toca cada instrumento. Seu trabalho é indicar **quem entra, quando entra e qual sinal permite continuar**.
citacao: Capacidade repetida pode existir. Autoridade repetida cria conflito.
glosa: Coordenar sem roubar papéis — fio **iniciativa-antifraude-tempo-real** nas sessões 1–3.
papel: Coordenador
lentes: sequência, fronteiras e evidência
limite: Leitura conceitual. Sem tutorial e sem implementação.
ritmo: purple | Imagine | Veja o coordenador antes dos comandos.
ritmo: cyan | Por dentro | Entenda sequência, gates e barreira.
ritmo: gold | Na planta | Relacione Converge, Seamwise e Task-Spec.
ritmo: green | Leve daqui | Guarde uma frase por seção.

:::secao regente
num: 01
toc: O papel
kicker: O modelo mental
cor: purple
titulo: Um regente não toca todos os instrumentos.
intro: A melhor forma de entender o Converge é separar coordenação de execução.

:::imagine
cor: purple
cena: Uma orquestra tem cordas, sopros e percussão. Cada grupo domina seu instrumento. Se o regente largasse a batuta para tocar todos eles, a música perderia direção. Se dois regentes dessem ordens diferentes, ninguém saberia qual seguir.

:::conceito
fonte: converge
p: O Converge é um **coordenador fino**. Ele organiza uma jornada que começa com uma intenção, passa pelo desenho do trabalho e termina em execução e aceite. “Fino” significa que ele não tenta absorver as especialidades dos outros motores.
p: O Seamwise continua sendo a autoridade para decompor uma iniciativa nas costuras reais do sistema. O Task-Spec continua sendo a autoridade para transformar uma unidade de trabalho em contrato, autorizar sua execução e registrar o aceite. O Converge liga essas etapas e verifica se cada fronteira foi respeitada.
p: Essa separação resolve um problema comum em conversas com agentes: o mesmo texto parece planejar, autorizar, executar e declarar sucesso. No Converge, esses verbos pertencem a papéis diferentes. A fala do modelo pode explicar, mas não substitui a evidência deixada no disco.

:::caso
fonte: converge
rotulo: Na planta
p: Na versão estudada, o Converge chama os binários públicos do Seamwise e do Task-Spec. Ele não importa nem copia a implementação desses produtos. Variáveis como `CVG_SEAMWISE_BIN` e `CVG_TASKSPEC_BIN` apontam para ferramentas instaladas à parte.
p: O recibo de composição registra `dispatch_authorized: false`. Em linguagem simples: “o plano foi composto, mas ainda não está autorizado a sair executando”. Só o gate do Task-Spec pode mudar essa condição. O coordenador prepara a passagem; a autoridade correta abre a porta.

:::leve
cor: purple
frase: **Converge coordena; não substitui quem decompõe, autoriza, executa ou aceita.**

:::secao descida
num: 02
toc: A descida
kicker: Da intenção ao trabalho
cor: cyan
titulo: O caminho tem etapas porque cada pergunta muda.
intro: Antes de construir, o sistema precisa saber o que deseja, o que é verdade e como o trabalho será dividido.

:::imagine
cor: cyan
cena: Imagine uma viagem por uma serra com postos de controle. No primeiro, você confirma o destino. No seguinte, confere o mapa. Depois, verifica o veículo. Nenhum posto substitui o outro, e um atalho não elimina a necessidade de estar seguro para o trecho seguinte.

:::conceito
fonte: converge
p: **Quem classifica a lane?** Não é o modelo de chat “decidindo sozinho”. O comando **`cvg lane "<intenção>"`** chama o script **`cvg-classify-lane.py`**: heurísticas **determinísticas e offline** (palavras-chave + forma do pedido + opcionalmente `--files` / `--paths`). Mesma entrada → mesma lane; **sem chamada de LLM**. O texto do próprio script diz: *advisory to a human, hard-floored against a machine* — a sugestão orienta; pisos duros (auth, migração, costura nova…) **não** são negociáveis por argumento.
p: O agente **pode e deve** rodar `cvg lane` quando o humano descreve o trabalho, e repassar o resultado para `cvg next --lane FAST|NORMAL|FULL`. A skill `evidence-to-next-pass` proíbe **inventar** lane no lugar do comando: *`cvg lane` owns that*.
p: O Converge descreve uma “descida”: a ideia ampla vai ficando cada vez mais concreta. Nos primeiros passes, um humano conduz o desenho. A intenção vira requisitos verificáveis, decisões arquiteturais e planos pelas costuras do sistema.
p: O pass 4 é uma barreira humana. Nele, objeções são examinadas e o dono decide. Se uma objeção continua aberta e sem decisão, o trabalho depois da barreira não pode ser despachado. Isso evita que velocidade seja confundida com acordo.
p: Depois da barreira começa a construção conduzida pela máquina: surgem tasks atômicas, contratos de runtime e loops limitados por avaliação. “Atômica” quer dizer pequena o bastante para ter um resultado, um limite e uma prova claros.

:::caso
fonte: converge
p: O comando `cvg lane` **classifica** o trabalho numa rota FAST, NORMAL ou FULL. Não é um pass da descida — é um **roteador** que o condutor `cvg next` usa junto com a evidência no disco.
p: **FAST** — passes **5 → 7 → 8** (tasking, contrato de runtime, loop até eval verde). Pensado para mudança **pequena e reversível**, quando o classificador permite pular o desenho longo.
p: **NORMAL** — passes **1 → 2 → 5 → 7 → 8** (tech-spec, ADRs, depois a mesma construção). Meio-termo: parte do desenho, sem descida completa 0–4.
p: **FULL** — passes **0 → 8** (capture opcional incluído na ordem). Costura nova, blast radius alto ou sinais de risco (auth, dinheiro, migração, segredos, API pública, irreversível) **empurram para FULL**; esses contextos **nunca** entram em FAST.
p: A regra de ouro na referência de CLI: **ROUTES but never WAIVES** — roteia, mas **nenhuma lane dispensa gate**, despacha spec não selada ou ignora o path guard. Todo percurso ainda termina em eval verde na fronteira que couber.
p: Assim, “rápido” não significa “sem prova”. O percurso pode ser menor, mas cada pass que **permanece** na lane continua exigindo artefato e token (`CHECK_*`, selo, eval).

:::painel
kicker: Para aprofundar · lanes
cor: cyan
p: **Guia da descida (Converge):** seção *Lane routing* em [docs/guides/descent.md](https://github.com/luanmorenommaciel/converge/blob/main/docs/guides/descent.md) — diagrama da descida e papel do roteador ao lado do pass 5.
p: **Referência de CLI:** comando `cvg lane` em [docs/reference/cli.md](https://github.com/luanmorenommaciel/converge/blob/main/docs/reference/cli.md) — tabela FAST/NORMAL/FULL por número de pass e regras de classificação determinística.
p: **Ordem por lane no condutor:** [skills/evidence-to-next-pass/references/folder-map.md](https://github.com/luanmorenommaciel/converge/blob/main/skills/evidence-to-next-pass/references/folder-map.md) — sequências FAST (5→7→8), NORMAL e FULL (0→8).
p: **Nota técnica deste sketch (mesma sessão 1):** [../01-converge.md](../01-converge.md) — seção *Lane routing* com passes e links locais se você tiver o clone do bootcamp em disco.
p: **Implementação do classificador (clone local):** `bin/cvg-classify-lane.py` no repositório Converge — comentário de cabeçalho e função `classify()` listam listas de termos (sensitive, irreversible, greenfield, trivial, feature).

:::leve
cor: cyan
frase: **A descida reduz a ambiguidade; a barreira impede que ambiguidade restante vire execução.**

:::secao ordem
num: 03
toc: Como a ordem aparece
kicker: Evidência antes do próximo passo
cor: gold
titulo: O próximo passo nasce do que existe no disco.
intro: O Converge não depende apenas de alguém lembrar a sequência correta.

:::imagine
cor: gold
cena: Num aeroporto, o painel não libera o embarque porque alguém disse “acho que está tudo pronto”. Ele consulta portão, aeronave, equipe e autorização. Se uma condição falta, o estado visível continua sendo “aguarde”.

:::conceito
fonte: converge
p: O comando conceitualmente mais importante é `cvg next`. Ele observa as evidências já produzidas no workspace e informa o próximo pass. Antes de começar um alvo, `cvg next pre N` responde `PASS_PRE=OK` ou `PASS_PRE=MISSING`.
p: `MISSING` não é opinião: é a indicação de que uma evidência anterior não está presente. O comando sai com erro e o alvo não deveria começar. Essa porta simples transforma uma sequência escrita em documentação numa sequência conferida por máquina.
p: Ainda assim, presença não é qualidade. O `next` responde “há evidência suficiente para perguntar pelo próximo passo?”. O gate de cada pass responde “a evidência passou no critério?”. Sequenciar e julgar são responsabilidades diferentes.

:::caso
fonte: converge
p: Os passes fecham com sinais estáveis, como `CHECK_BRD`, `CHECK_ADR` e `CHECK_CONSENSUS`. Conversar longamente com o agente não produz esses sinais por si só. Um artefato precisa existir e o gate apropriado precisa avaliá-lo.
p: O modo guiado oferece escolhas como continuar, explicar, inspecionar ou pausar. Ele ajuda a pessoa a navegar, mas não inventa outro fluxo nem usa o estado da conversa como autorização.

:::leve
cor: gold
frase: **O disco mostra onde você está; o gate decide se você pode seguir.**

:::secao fronteiras
num: 04
toc: Autoridade
kicker: Uma dona por decisão
cor: accent
titulo: Colaborar não é compartilhar a mesma caneta.
intro: As ferramentas podem conhecer conceitos parecidos sem possuir a mesma autoridade.

:::imagine
cor: accent
cena: Numa obra, arquiteto, engenheiro, fiscal e cliente observam a mesma construção. Todos podem perceber um problema. Mas desenhar, liberar execução e aceitar a entrega continuam sendo decisões formalmente separadas.

:::conceito
fonte: converge
p: O Converge tolera capacidade sobreposta, mas recusa autoridade sobreposta. Dois componentes podem entender tasks; isso não significa que ambos possam selá-las. Dois componentes podem mostrar o plano; isso não significa que ambos possam aprová-lo.
p: A tabela de autoridade coloca o Seamwise como dono das costuras, swimlanes, pernas e do `TaskPlan`. O Task-Spec é dono da validação, materialização, selo, avaliação e aceite. O Converge é dono da sequência entre motores, do contrato de runtime e do recibo.
p: O humano permanece responsável por aceitar a topologia. O Cockpit observa o estado, mas não autoriza. O executor altera o produto dentro do contrato, mas não aceita o próprio trabalho.

:::caso
fonte: converge
p: Durante a composição, o Converge consulta as capacidades do Seamwise e recusa um motor que diga possuir `materializes_tasks` ou `dispatch_authority`. Essa recusa protege a fronteira: decompor não pode virar autorização por acidente.
p: O pacote do Converge também evita embarcar uma implementação local do Seamwise ou a skill do Task-Spec. A separação existe no desenho e na distribuição.

:::leve
cor: accent
frase: **Uma relação saudável permite cooperação sem duplicar a autoridade.**

:::secao aprofundamento
num: 05
toc: Aprofundamento
kicker: Leitura lenta
cor: silver
titulo: Três confusões que o Converge existe para evitar.
intro: Vale pausar aqui. Estas confusões aparecem em qualquer time que usa agente sem fronteiras.

:::imagine
cor: silver
cena: Três pessoas olham a mesma conversa. Uma acha que o plano já foi aprovado porque “ficou bonito”. Outra acha que pode codar porque “o agente disse que entendeu”. A terceira acha que está tudo fechado porque “passou num teste”. Nenhuma das três conferiu o recibo certo.

:::conceito
fonte: converge
p: **Confusão 1 — conversa vira contrato.** O Converge parte do princípio de que texto persuasivo não substitui artefato. Por isso existem gates com nomes estáveis e recibos no workspace. Quando você lê sobre `CHECK_CONSENSUS` ou `PASS_PRE=MISSING`, pense: “isso é um estado que outra pessoa ou outro comando pode verificar sem reler o chat”.
p: **Confusão 2 — planejar vira autorizar.** O Seamwise pode entregar um plano revisado. Isso não significa que cada folha de trabalho já pode ser executada. O Converge registra explicitamente que a composição não autorizou despacho. A passagem seguinte pertence ao Task-Spec e ao selo humano.
p: **Confusão 3 — executar vira aceitar.** Um loop de issue pode terminar com eval verde e pull request. Settlement e aceite formal continuam sendo categorias diferentes. O coordenador organiza a jornada; não declara sucesso de negócio sozinho.
p: Por isso o Cockpit é só leitura: observar ajuda, mas observação não deve ser confundida com permissão. O humano continua dono de aceitar a topologia antes de a máquina descer demais.
p: Quando você comparar o Converge com o harness canônico, lembre: o Converge nasceu para **orquestrar motores que já existem**. O harness nasceu para **propagar um método de trabalho**. Os dois podem inspirar um ao outro sem ocupar o mesmo lugar.

:::caso
fonte: converge
p: Na jornada composta, materializar tasks deixa folhas ainda sem `signed_off`. Só o carimbo do Task-Spec muda isso. Se você esquecer essa ordem, vai achar que “já existem tasks” quando na verdade ainda faltam autorizações.
p: A barreira do pass 4 existe porque depois dela a máquina ganha ritmo. Objeção sem dono é um estado válido: significa “ainda não fechamos o desenho”. Pular essa conversa transforma velocidade em risco.
p: O modo guiado (`CONTINUE`, `EXPLAIN`, `INSPECT`, `PAUSE`) existe para humanos que aprendem enquanto descem. Ele não cria um atalho que dispense gate. Ensinar e sequenciar andam juntos.
p: Instalar Converge, Seamwise e Task-Spec em portas separadas reforça a lição: você monta a linha de produção peça a peça, com versões pinadas, em vez de baixar um pacote opaco que mistura papéis.

:::leve
cor: silver
frase: **Coordenar bem é tornar visível qual decisão ainda falta — antes de alguém chamar isso de “pronto”.**

:::secao estudo-caso
num: 06
toc: Estudo de caso · Converge
kicker: Antifraude · fábrica
cor: accent
titulo: Do pedido no chat à fábrica — passo a passo explicado.
intro: Exemplo **antifraude em tempo real** (projeto complexo). Objetivo desta seção: qualquer pessoa entender **o gatilho**, **quem faz o quê**, e a diferença entre **janela de chat** e **terminal** — sem decorar CLI.

:::imagine
cor: accent
cena: Você abre o **Grok Build** (app de código) com a pasta **`repo-antifraude-tempo-real/`** como workspace — a mesma raiz onde rodou `install.sh` e `cvg init`. Não é um “time de Groks” na web: é **uma sessão de chat** ligada ao **git no disco**, com **onze skills** em `.grok/skills/` e um **terminal** onde `cvg`, `seamwise` e `taskspec` respondem. A fábrica liga quando chat + terminal + `cvg/` passam a trabalhar no **mesmo repositório**.

:::conceito
fonte: converge
p: Leia nesta ordem: **fluxo** (visão) → **trilho** (passos) → **tabela** (detalhe por fase). O exemplo é **antifraude tempo real** no repo `repo-antifraude-tempo-real/`.
p: **Gatilho:** repo com Converge + **sua mensagem** no chat com a ideia. **Um** assistente, **onze skills** — não vários bots. **`cvg init`** monta a fábrica; **pass 0** só se faltar BRD.

:::chamada cyan | Três atores | **Chat** redige · **Terminal** (`cvg`) julga · **Você** assina barreira 4 e carimba folha.

:::fluxo
item: hot | accent | A | Montar cerca | **Terminal:** `cvg init` · setup · signing — uma vez por repo
item: | gold | B | Gatilho | **Chat:** ideia antifraude · **Terminal:** `cvg lane` → FULL
item: | cyan | C | Desenho | **Passes 0–4:** chat + skills · gates `capture` … `review --check`
item: | red | D | Barreira | **Pass 4** CHECK_CONSENSUS — último ok humano antes da máquina
item: | purple | E | Compose | **Terminal:** prepare → review → materialize (Seamwise + Task-Spec)
item: | green | F | Autonomia | **Uma folha:** stamp → bind → `cvg loop --agent codex`

:::trilho
item: 💬 | Chat | Entrevista e markdown em `cvg/docs/` — **não** fecha pass sozinho
item: ⌘ | Terminal | `cvg next`, gates, compose, stamp, loop — tokens verdes ou pare
item: 💾 | Disco | Git + `cvg/` = memória; chat pode ser apagado
item: 👤 | Você | Assina topologia (pass 4) · carimba folha · aceite supervisor

:::trilho
item: 1 | Cerca | Terminal: init, setup, signing
item: 2 | Ideia | Chat: “antifraude p95 200 ms LGPD”
item: 3 | Rota | Terminal: `cvg lane` → FULL
item: 4 | Condutor | Terminal: `cvg next --guided` · skill maestro no chat
item: 5 | Passes 0–4 | Chat redige · terminal valida cada gate
item: 6 | Barreira | Adversário no terminal · você assina consenso
item: 7 | Folhas | Terminal: compose materialize (muitas T-*, sem selo)
item: 8 | Selo | Terminal: `tasks gate --stamp` na folha escolhida
item: 9 | Loop | Terminal: `cvg loop` — executor Codex/Claude/Kimi
item: 10 | Aceite | Terminal: `tasks accept` — supervisor, não o chat

:::tabela
cabecalho: Fase | 💬 Chat (exemplo) | ⌘ Terminal (comando-chave)
linha: Preparar | “Prepare Converge neste repo.” | `cvg init` · `cvg setup`
linha: Abrir | “Guie descida FULL antifraude.” | `cvg lane "…"` · `cvg next --guided`
linha: Pass 1 | “Tech-spec com SLO p95.” | `cvg intent`
linha: Pass 4 | “Registre minha assinatura.” | `cvg review --check`
linha: Compose | “Pare em NEEDS_REVIEW.” | `cvg compose prepare` → `review`
linha: Build | “Só T-DAPI-003 após meu ok.” | `gate --stamp` · `loop`

:::codigo
titulo: Amostra · mesma hora no chat e no terminal
lang: transcript
codigo: |
  💬 Você:     “Antifraude tempo real, p95 200 ms, LGPD.”
  💬 Agente:   “Classifico a rota e vejo o pass atual.”
  ⌘ Terminal:  cvg lane "…"  →  LANE=FULL
  ⌘ Terminal:  cvg next pre 1 --lane FULL && cvg intent  →  CHECK_TECH_SPEC=PASS
  💬 Agente:   “Spec gravada — pass 4 precisa da sua assinatura.”
  ⌘ Terminal:  cvg review --check  →  CHECK_CONSENSUS=OK

:::chamada cyan | Grok Bot (web) vs Grok Build (repo) | O trio Converge documenta **Grok Build** abrindo a **pasta do produto**. O “time de agentes” no **Grok Bot** (web, botdirector.ai) é **estudo do bootcamp** — não substitui `install.sh`, `.grok/skills/` nem `cvg` no seu git. Este guia é **configuração local**: motores no host + projeto + workspace no Grok Build.

:::fluxo
item: hot | accent | 1 | Host | Task-Spec 3.8 + Seamwise 0.2 + CLI `cvg` no PATH
item: | gold | 2 | Projeto | `install.sh --target repo-antifraude-tempo-real` → `.grok/skills/` (11 skills)
item: | cyan | 3 | Cerca | `cvg init` · setup · `export CVG_*_BIN` absolutos
item: | purple | 4 | Grok Build | Abrir **raiz do repo** · terminal com mesmo PATH/env
item: | green | 5 | Chat | Nova sessão · primeiro prompt Converge · trilho A–F acima

:::trilho
item: H1 | Task-Spec | `bash task-spec/install.sh --global --copy` → `taskspec` 3.8.x no PATH
item: H2 | Seamwise | `pip install` ou `uv tool install` Seamwise **0.2.0** → `seamwise` no PATH
item: H3 | Pins | `export CVG_TASKSPEC_BIN=/abs/.../taskspec` e `CVG_SEAMWISE_BIN=/abs/.../seamwise`
item: P1 | Converge no repo | `bash converge/install.sh --target /abs/repo-antifraude-tempo-real --copy`
item: P2 | O que aparece | `.grok/skills/*` (Converge) · `.cvg/` após init · `cvg/` workspace
item: P3 | Opcional Task-Spec chat | `task-spec/install.sh --target repo` → `.grok/skills/task-spec/` (folhas/loop)
item: P4 | Prontidão | `cd repo && cvg init && cvg setup && cvg doctor host` → verde
item: G1 | Abrir workspace | Grok Build → **Open Folder** = raiz do repo (onde está `.grok/`)
item: G2 | Terminal integrado | Mesmo shell: `which cvg taskspec seamwise` · vars `CVG_*` visíveis
item: G3 | Nova sessão | Feche chat antigo se mudou skills; Grok carrega `.grok/skills/` do projeto
item: G4 | Primeira mensagem | “Guie Converge FULL antifraude: rode `cvg lane` e `cvg next --guided`; só avance com token verde.”

:::codigo
titulo: Ordem de install (máquina + repo produto)
lang: bash
codigo: |
  # 1 — Host (uma vez)
  bash task-spec/install.sh --global --copy
  uv tool install "git+https://github.com/luanmorenommaciel/seamwise.git@v0.2.0"
  export CVG_TASKSPEC_BIN="$(command -v taskspec)"
  export CVG_SEAMWISE_BIN="$(command -v seamwise)"

  # 2 — Projeto antifraude (skills + cvg pinados no consumer)
  bash /path/to/converge/install.sh --target /abs/repo-antifraude-tempo-real --copy

  # 3 — Cerca Converge dentro do produto
  cd /abs/repo-antifraude-tempo-real
  cvg init && cvg setup && cvg doctor host

:::codigo
titulo: Depois de abrir o repo no Grok Build (sanidade)
lang: bash
codigo: |
  pwd                    # deve ser a raiz do repo-antifraude-tempo-real
  ls .grok/skills        # onze pastas Converge (evidence-to-next-pass, …)
  cvg version && cvg doctor host
  cvg lane "antifraude tempo real p95 LGPD" --files 12

:::tabela
cabecalho: Peça | Onde mora | Quem usa no Grok Build
linha: Converge (11 skills) | `repo/.grok/skills/` | Chat Grok — condutor, passes 0–4
linha: CLI `cvg` | PATH (`~/.local/bin` ou install) | Terminal integrado — gates, compose, loop
linha: Seamwise | bin `seamwise` via `CVG_SEAMWISE_BIN` | Terminal — `cvg compose *` delega
linha: Task-Spec | bin `taskspec` via `CVG_TASKSPEC_BIN` | Terminal — validate, stamp, accept
linha: Loop de código | `cvg loop --agent codex` etc. | Terminal — executor **≠** Grok por padrão

:::chamada green | Terminal completo | Auditors: `bootcamp-dark-factory/app/converge/converge/docs/getting-started/installation.md`, `docs/guides/chat.md`, `docs/reference/cli.md` e seção **Na planta** abaixo neste HTML.

:::chamada silver | O que não é “configurar Grok” | Não existe painel mágico que “aponta” o trio sem git local. Seamwise **0.2** instala skills Codex/Claude no repo (`seamwise install`); **compose** no antifraude passa pelo **`cvg`**, não por um segundo Grok. Cursor: use `.claude/` / `.agents/` do mesmo `install.sh` — Grok Build usa **só** `.grok/`.

:::caso
fonte: converge
p: Bootcamp **dia4**: eval é comando; packet prova tentativa; **uma** leaf assinada gira por vez — a narrativa acima é a mesma regra com vocabulário antifraude. **dia5**: `cvg lane` e consenso adversarial antes de confiar na máquina.
p: Guia oficial chat: `bootcamp-dark-factory/app/converge/converge/docs/guides/chat.md` — regra de ouro: **presença de arquivo não é veredito**; o chat sequencia redação, o terminal julga.
p: **Cursor** não recebe skills pelo `install.sh` do Converge (só `.agents/`, `.claude/`, `.grok/`). Caminho paralelo: abrir o **mesmo repo** no Cursor e usar `.cursor/` do **harness canônico** (sessão 4) — outro condutor, **mesmo git** só se você escolher **um** por vez.

:::leve
cor: accent
frase: **Grok Build = pasta do produto aberta + `.grok/skills/` + terminal com `cvg` e `CVG_*_BIN`; fábrica = repo, não fila de bots na web.**

:::secao disco
num: 07
toc: Na planta (repo Converge)
kicker: Onde mora cada peça
cor: gold
titulo: Mapa no repositório Converge 0.2.0.
intro: Paths relativos à **raiz do clone Converge** (ex.: `bootcamp-dark-factory/app/converge/converge`). Mesma abordagem da master class: conceito primeiro, pasta depois.

:::imagine
cor: gold
cena: Você entra na cabine de controle e vê etiquetas nas portas: condutor, skills, guias — não precisa adivinhar qual arquivo abrir primeiro.

:::conceito
fonte: converge
p: **Na planta** ancora o que você já leu: `bin/` sequencia, `skills/` orienta o chat, `docs/guides/descent.md` explica a barreira. Tabela e comando abaixo são atalhos de navegação no clone.

:::tabela
cabecalho: Papel | Path típico | Nota
linha: CLI condutor | `bin/cvg`, `bin/cvg-classify-lane.py` | Lane **determinística** — não substituir por opinião do chat
linha: Onze skills instaladas | `skills/` | Projeta para `.agents/`, `.claude/`, `.grok/`
linha: Próximo pass | `skills/evidence-to-next-pass/` | `next-pass.sh` + `references/folder-map.md`
linha: Descida em duas fases | `docs/guides/descent.md` | Barreira pass 4 · ordem FAST/NORMAL/FULL
linha: Autoridade entre motores | `docs/concepts/authority.md` | Compose recusa motor com dispatch próprio
linha: Compose / settlement | `docs/concepts/compose-and-settlement.md` | FULL liga tier-2

:::codigo
titulo: Exemplo · classificar lane (terminal)
lang: bash
codigo: |
  # Na raiz do repo Converge:
  ./bin/cvg lane "corrigir bug no export CSV" --files 2
  # Saída esperada: token LANE=… + passes + reasons (script, não LLM)

:::caso
fonte: converge
p: Se você procurar “lane” só no chat, vai reinventar FAST/NORMAL/FULL. O path útil é `bin/cvg-classify-lane.py` + `docs/guides/descent.md` — o agente **executa** o binário e lê o token.

:::leve
cor: gold
frase: **Converge coordena; Seamwise e Task-Spec moram em outros repos — o Converge só os chama.**

:::secao revisao
num: 08
toc: Revisão
kicker: O mapa mental
cor: green
ritmo: fecho
titulo: Explique o Converge sem falar de comandos.
intro: Se as relações abaixo estiverem claras, o conceito principal ficou.

:::cards
item: purple | Papel | Coordenar | Faz a intenção atravessar etapas e motores sem assumir o trabalho especializado deles.
item: cyan | Ordem | Evidência | O próximo passo é derivado do que existe no disco, não da memória da conversa.
item: gold | Limite | Gate | Estar na etapa certa não prova qualidade; o gate ainda precisa julgar o artefato.
item: green | Relação | Autoridade | Seamwise decompõe, Task-Spec contrata e Converge coordena.

:::checagem
item: Como configuro o Grok para acessar Converge + Seamwise + Task-Spec?
resp: **No host:** instale Task-Spec 3.8, Seamwise 0.2, `cvg`; exporte **`CVG_TASKSPEC_BIN`** e **`CVG_SEAMWISE_BIN`**. **No repo produto:** `converge/install.sh --target …` (cria `.grok/skills/`), depois **`cvg init`**. **No Grok Build:** abra a **raiz desse repo**, terminal com os bins no PATH, **nova sessão** de chat. Compose/stamp/loop são **terminal**, não outro bot.
item: Grok Bot web com “time de agentes” substitui isso?
resp: **Não** para o trio documentado. O install Converge projeta skills para **Grok Build** no disco. Time no Grok Bot (bootcamp) é **orquestração de estudo** — sem `.grok/skills/` do seu git nem gates `cvg` automáticos.
item: Qual o gatilho da “fábrica” — um bot por fase?
resp: **Uma conversa** na IDE + skills Converge; **`cvg next`** diz a fase. **Não** são vários bots independentes — são **skills diferentes** na mesma sessão, com **terminal** fechando cada pass.
item: O que fica no chat e o que fica no terminal?
resp: **Chat:** entrevista, redação, explicação. **Terminal:** `cvg lane/next/pre`, gates (`capture`, `intent`, `review --check`), compose, stamp, **loop** — o agente roda, você pode repetir.
item: Qual comando “liga” o Converge no repo — pass 0?
resp: **`cvg init`** (+ `cvg setup`). Pass 0 é **`cvg capture`** só se **não** existir BRD — Capture opcional, não o bootstrap.
item: No antifraude, por que a lane foi FULL e não FAST?
resp: **Auth + dinheiro/fraude + PII + costuras novas** (stream, API, audit) — regras da CLI: irreversível/sensível **nunca** FAST; costura nova **força** FULL.
item: O que `dispatch_authorized: false` significa no compose do antifraude?
resp: Folhas `T-ING-001`…`T-AUD-004` **existem**, mas **nenhuma** pode executar em loop até **`taskspec gate --stamp`** na folha certa.
item: Consigo explicar por que coordenar não é executar?
resp: **Sim** se você separar verbos: Converge **sequencia** e emite recibos; Seamwise **decompõe**; Task-Spec **autoriza e aceita**; o executor **muda código** dentro do contrato — o regente não toca todos os instrumentos.
item: Consigo distinguir evidência presente de evidência aprovada?
resp: **`cvg next` / `pre`** só confirma que o artefato **existe** (`PASS_PRE=OK`). O **gate** do pass (`CHECK_*`, selo, eval) decide se **passa**. O README repete: presença não é veredito.
item: Consigo explicar por que a barreira humana vem antes da construção?
resp: **Pass 4** (`CHECK_CONSENSUS`) é o **último sign-off humano** antes da máquina assumir passes 5–8. Objeção aberta sem dono mantém a barreira fechada — nada despachável depois.
item: Consigo dizer por que o Converge não instala os outros motores dentro de si?
resp: O `install.sh` projeta **onze skills**, não o código Seamwise/Task-Spec. Bins vêm de **fora** (`CVG_*_BIN`). Embutir motor = **autoridade dupla**, o que o Converge recusa de propósito.
chamada: green | Em uma frase | Converge é a camada que mantém **sequência, fronteiras e recibos** coerentes entre autoridades diferentes.

:::leve
cor: green
frase: **O valor do Converge está menos no que ele faz sozinho e mais no que impede os outros de confundirem.**
