---
formato: guia
titulo: Harness canônico v2 — o método propagável
descricao: Guia conceitual sobre o harness canônico, seus projetos filhos, fases e gates separados.
idioma: pt-BR
dia: Sessão 4 de 6
papel: Estruturador
rodape: Sessão 4 · Harness canônico v2
fechamento: O canônico equipa projetos para trabalhar com agentes; ele não vira o produto desses projetos.
fontes: Sketch comparativo do harness canônico v2, leitura de 16 de outubro de 2026.
perfil: leitura-dark-factory
fonte: harness | estudo | ../04-harness-canonico-v2.md
---

:::hero
tag: Guia de leitura · Sessão 4
eyebrow: Conceito e relações
titulo: O canônico é uma escola de método,
destaque: não uma fábrica de produto.
lede: Ele reúne agents, skills, regras, conhecimento e gates, depois os propaga para projetos filhos.
citacao: O filho executa o método. O canônico não vira o código do filho.
glosa: Fonte de verdade de comportamento, não de funcionalidade de negócio.
papel: Estruturador
lentes: catálogo, instalação, fases e gates
limite: Leitura conceitual. Sem tutorial e sem implementação.

:::secao escola
num: 01
toc: O papel
kicker: O modelo mental
cor: purple
titulo: Uma escola prepara equipes diferentes com o mesmo método.
intro: O conteúdo é reutilizável; o produto final pertence a cada projeto.

:::imagine
cor: purple
cena: Uma escola de ofícios mantém currículos, instrutores, regras de segurança e instrumentos de avaliação. Cada turma depois trabalha numa obra diferente. A escola não se transforma em prédio, ponte ou fábrica.

:::conceito
fonte: harness
p: O harness canônico v2 é a fonte de verdade de agents, skills, bases de conhecimento, regras e comandos. Ele não é uma aplicação de negócio.
p: Agents representam papéis de trabalho. Skills ensinam procedimentos reutilizáveis. KBs guardam conhecimento de domínio. Rules mantêm invariantes. Commands oferecem entradas reconhecíveis para o fluxo.
p: A exigência de generalidade protege o canônico: uma peça criada aqui precisa servir a vários projetos, sem carregar o código particular de um filho.

:::caso
fonte: harness
p: O mesmo catálogo cobre fluxo de trabalho, arquitetura, desenvolvimento e engenharia de dados. O conteúdo é mantido em árvores para Claude e Cursor.
p: Quando uma peça de agent, skill, rule, KB ou command muda, os dois runtimes precisam permanecer espelhados. Isso mantém o método reconhecível nas duas interfaces.

:::leve
cor: purple
frase: **O canônico guarda como trabalhar; cada filho decide o que construir.**

:::secao instalador
num: 02
toc: O instalador
kicker: Uma porta de propagação
cor: cyan
titulo: `/install-harness` leva o método até o filho.
intro: Uma porta única distribui componentes diferentes conforme o contexto.

:::imagine
cor: cyan
cena: Uma escola envia um kit para cada turma. Todos recebem segurança e fundamentos; algumas turmas recebem ferramentas de dados, outras de API. O kit preserva anotações locais em vez de apagá-las numa atualização.

:::conceito
fonte: harness
p: O instalador mostra um Install Plan e espera confirmação humana. A foundation sempre presente convive com categorias escolhidas pela stack detectada.
p: A tabela de mapeamento decide quais artefatos copiar, gerar ou ignorar. Estados como `KEEP`, `UP_TO_DATE` e `CONFLICT` tornam a atualização explícita.
p: Seeds de estado ficam preservados no reinstall. O instalador propaga o framework; exemplos especializados podem continuar fora dele.

:::caso
fonte: harness
p: Projetos de engenharia de dados podem receber contratos e checks específicos. Projetos sem esse perfil não precisam carregar tudo por reflexo.
p: Essa seletividade explica por que “um instalador” não significa “um pacote monolítico”. A porta é única; o conteúdo continua modular.

:::leve
cor: cyan
frase: **Uma porta única simplifica a distribuição sem obrigar todos os filhos a receberem tudo.**

:::secao fases
num: 03
toc: O fluxo SDD
kicker: Cinco momentos
cor: gold
titulo: A ideia amadurece antes de virar implementação.
intro: Cada fase responde perguntas diferentes e deixa um handoff.

:::imagine
cor: gold
cena: Um curso começa entendendo o problema, transforma dúvidas em requisitos, desenha a solução, pratica por tarefas e fecha com revisão. Pular diretamente para a prática pode produzir movimento sem aprendizado.

:::conceito
fonte: harness
p: O fluxo SDD tem cinco fases: brainstorm, define, design, build e ship. Elas capturam ideia e segurança, estruturam requisitos, desenham o harness do filho, implementam tasks e fecham contexto e evidências.
p: O `context-builder` mantém um handoff entre fases. Para entrar na fase N pelo render, precisa existir o handoff da fase N−1 com a fase correta.
p: Há também um Dev Loop separado para tarefas pontuais. Ele não substitui a descida completa de um projeto pelo SDD.

:::caso
fonte: harness
p: O brainstorm pergunta por dados sensíveis e tipo de projeto. Em pipelines, exige runtime declarado; em Databricks, existe uma fronteira humana adicional.
p: Esses hard-stops vivem nas instruções dos agents. O context-builder oferece uma trava mecânica parcial, mas ainda depende de o render da fase ser chamado.

:::leve
cor: gold
frase: **As fases organizam o amadurecimento; o handoff reduz saltos, mas não sela todo o conteúdo.**

:::secao kernels
num: 04
toc: Gates separados
kicker: Cada freio tem uma pergunta
cor: accent
titulo: Telemetria, prova, memória e segurança não são a mesma coisa.
intro: Os kernels são ortogonais: cooperam sem virar um gate universal.

:::imagine
cor: accent
cena: Num prédio, câmera, alarme, livro de ocorrências, catraca e inspeção têm funções diferentes. A câmera mostra movimento, mas não concede acesso. A inspeção prova qualidade, mas não substitui o alarme.

:::conceito
fonte: harness
p: Nove kernels **foundation** no canônico — cada um com **uma pergunta**. A tabela agrupa por **função**; a seção **No disco** (06) traz contrato, CLI e cheatsheet.

:::tabela
cabecalho: Camada | Kernel | Pergunta (só esta)
linha: Segurança | `agent-policies` | Este comando shell é destrutivo demais?
linha: Prova · task | `evidence-gate` | Esta task cumpriu critérios com manifesto e log?
linha: Prova · franquia | `eval-gate` | O resultado bate com o `expect` pinado (ship)?
linha: Observação | `fluxo-events` | O que entrou/saiu no SDD ou Dev Loop (`live.html`)?
linha: Observação | `budget-gate` | Turnos e minutos ainda dentro do teto (soft aviso)?
linha: Contexto | `memory-gate` | Lições aprovadas para a próxima sessão?
linha: Contexto | `context-builder` | Handoff e pacote certos para a fase N?
linha: Ferramentas | `tool-registry` | Esta chamada de tool respeita schema e efeito?
linha: Dev Loop | `reliability-gate` | Algum passo ficou `pending` no meio do fluxo?

:::chamada accent | Regra de ouro | Nenhum kernel substitui outro. **`live.html` ≠ aceite de task.** **`agent-policies` ≠ fase SDD completa.** **`eval-gate` ≠ evidence-gate por task.**

:::caso
fonte: harness
p: Um evento no `live.html` mostra que um agent entrou ou saiu. Isso não prova que a task passou. Um manifesto do evidence-gate prova evidência, mas não é autorização HMAC.
p: Da mesma forma, bloquear um shell destrutivo não garante que a pessoa seguiu todas as fases do método.

:::leve
cor: accent
frase: **Um gate forte é forte na pergunta que foi desenhado para responder — e só nela.**

:::secao aprofundamento
num: 05
toc: Aprofundamento
kicker: Leitura lenta
cor: silver
titulo: O canônico é um ecossistema de freios complementares.
intro: Nenhum kernel sozinho responde “está tudo certo?”.

:::imagine
cor: silver
cena: Uma cidade tem semáforo, placa, câmera, fiscalização e processo de licença. Nenhum substitui o outro. Motorista que só obedece placa quando vê câmera ainda pode ser multado por outro mecanismo.

:::chamada silver | Reforço da sessão 04 | Volte à **tabela Camada × Kernel × Pergunta** (#kernels) quando precisar do mapa rápido. **Aqui** a mesma matéria, em **frases completas** e **confusões típicas** — leitura lenta de fixação.

:::conceito
fonte: harness
p: **agent-policies** pergunta: “este comando shell é destrutivo demais?”. **evidence-gate** pergunta: “esta task cumpriu critérios com log e manifesto?”. **fluxo-events** pergunta: “o que aconteceu no fluxo, para ver depois?”.
p: **memory-gate** guarda lições aprovadas para a próxima sessão. **context-builder** entrega o pacote certo para a fase. **eval-gate** compara expectativa pinada. **budget-gate** avisa sobre tempo e turnos.
p: **reliability-gate** pergunta se um passo ficou pendente no Dev Loop ou no fluxo. **canonical_data_check** entra quando o perfil de engenharia de dados pede. Cada um tem escopo; misturar escopos cria falsa sensação de segurança.

:::trilho
item: A | Segurança e observação | policies · evidence · fluxo · budget — quatro perguntas, quatro kernels
item: B | Contexto e prova | memory · context-builder · eval · tool-registry
item: C | Dev Loop e DE | reliability-gate · canonical_data_check quando marker DE pede

:::cards
item: red | Armadilha | Telemetria ≠ aceite | `fluxo-events` / `live.html` registra trilha — **não** substitui `evidence_gate check`
item: gold | Armadilha | Duas provas | **evidence-gate** = critério da **task** · **eval-gate** = expectativa do **ship** do canônico
item: cyan | Armadilha | Freio ≠ fase | **agent-policies** segura o shell — **não** prova que você passou por define/design

:::prosa
p: O SDD organiza **quando** pensar em ideia, requisito, desenho, build e ship. Dev Loop organiza **tarefa pontual** sem substituir o slug inteiro. Confundir os dois circuitos gera método incompleto ou burocracia no lugar errado.
p: Handoff entre fases é texto estruturado. Útil, mas diferente de digest de artefato ou selo HMAC. Essa diferença importa na comparação com o trio.

:::par
esquerda: gold | Circuito SDD | Slug completo | brainstorm → define → design → build → ship | `context-builder` + agents `harness-*` · handoff entre fases
direita: cyan | Dev Loop | Tarefa pontual | `/dev` · `dev-loop-executor` · `reliability-gate` | **Complementa** o filho — **não** substitui o slug SDD inteiro

:::chamada silver | Handoff ≠ selo | Handoff = texto para **render** da fase seguinte. **Digest** Seamwise e **selo HMAC** Task-Spec são outras autoridades — compare com o trio sem fundir vocabulário.

:::caso
fonte: harness
p: Brainstorm no tronco git é hard-stop: método SDD nasce isolado em branch. Isso é governança humana + instrução de agent, não token `PRE=MISSING`.
p: Install Plan confirmado evita copiar harness no escuro. `KEEP` em seed preserva estado local do filho — respeito a quem já rodou gates uma vez.
p: Adversarial judge e eval-judge são consultivos no desenho atual: ajudam a pensar, não substituem aceite mecânico de task ou selo de revisão.
p: Espelho Claude/Cursor mantém o método reconhecível onde a pessoa trabalha. Propagação dupla reduz “funciona só num IDE”.

:::linha
item: purple | Na planta | Branch | Brainstorm no tronco = hard-stop — governança humana, não token Converge
item: accent | Na planta | Install Plan | Confirmação antes de copiar; `KEEP` respeita quem já rodou gates
item: green | Na planta | Juízes | adversarial-judge · eval-judge — consultivos, não aceite mecânico
item: gold | Na planta | Espelho | `.claude/` + `.cursor/` — mesmo método nos dois runtimes

:::leve
cor: silver
frase: **Harness forte é rede de perguntas especializadas, não um botão único de “aprovar tudo”.**

:::secao disco
num: 06
toc: No disco (canônico)
kicker: Onde mora cada peça
cor: gold
titulo: Mapa de pastas no repositório framework.
intro: Mesma linha da **master class** (`sketch/harness-master-class/`): estude pelo HTML sem abrir o repo a cada parágrafo. Paths relativos à **raiz do canônico**.

:::imagine
cor: gold
cena: Um mapa na parede da oficina mostra onde ficam extintor, chaves e registro — não substitui treinar, mas evita procurar no escuro.

:::conceito
fonte: harness
p: Três endereços no mapa: **orquestração** (agents SDD), **kernels** (contrato + engine no canônico) e **filho** (cópia após `/install-harness`). A **tabela** abaixo lista mecanismo a mecanismo; o **fluxo** fixa a ordem de leitura.

:::fluxo
item: hot | gold | 1 | Agents SDD | `.claude/agents/workflow/harness-*.md` · espelho `.cursor/agents/…`
item: | accent | 2 | Install | `.claude/skills/install-harness/` · `scripts/stack_map.json` · `./install-harness`
item: | cyan | 3 | Kernels | `config/contracts/<nome>.yaml` + `config/<nome>_gate/` (ex.: `context_builder/`)
item: | green | 4 | Projeto filho | `.claude/` · `.cursor/` · `.harness/*` · `tasks/{slug}/` · `projetos/{slug}/`

:::par
esquerda: gold | Repositório canônico | Onde o framework vive | Agents, skills, rules, KBs, commands | Contratos + engines Python em `config/` | Cheatsheets `docs/*-cheatsheet.md`
direita: cyan | Repositório filho | Onde o produto vive | Mesma árvore `.claude/` + espelho `.cursor/` | Seeds locais `.harness/*` (policies, evidence, memory, fluxo) | **Sem** código Converge/Seamwise/Task-Spec embutido

:::trilho
item: → | Padrão de kernel | Um YAML em `config/contracts/` + pacote em `config/<nome>_gate/` — CLI `python -m config.*`
item: → | SDD fase a fase | Master class [01-orquestracao.html](../../harness-master-class/html/01-orquestracao.html) · seção **No disco**

:::chamada gold | Regra de pastas | Canônico = **código dos gates** · filho = **código do app** + artefatos propagados pelo Install Plan.

:::tabela
cabecalho: Mecanismo | Contrato | Engine / CLI | Cheatsheet
linha: Orquestração SDD | (agents) | `.claude/agents/workflow/harness-*.md` | `docs/get-started/HARNESS-GUIDE.md`
linha: Contexto por fase | `config/contracts/context-builder.yaml` | `python -m config.context_builder` | `docs/context-builder-cheatsheet.md`
linha: Memória | `config/contracts/memory-gate.yaml` | `python -m config.memory_gate` | `docs/memory-gate-cheatsheet.md`
linha: Prova por task | `config/contracts/evidence-gate.yaml` | `python -m config.evidence_gate` | `docs/evidence-gate-cheatsheet.md`
linha: Eval franquia | `config/contracts/eval-gate.yaml` | `python -m config.eval_gate` | `docs/eval-gate-cheatsheet.md`
linha: Freio shell | `config/contracts/agent-policies.yaml` | `python -m config.agent_policies` | `docs/agent-policies-cheatsheet.md`
linha: Telemetria | `config/contracts/fluxo-events.yaml` | `python -m config.fluxo_events` | `docs/fluxo-events-cheatsheet.md`
linha: Custo | `config/contracts/budget-gate.yaml` | `python -m config.budget_gate` | (CLAUDE.md)
linha: Dev Loop | (agents) | `.claude/agents/dev/dev-loop-executor.md` | `docs/get-started/DEV-LOOP.md`
linha: Install | schema skill | `./install-harness` → `stack_map.json` | `.claude/skills/install-harness/SKILL.md`

:::codigo
titulo: Exemplo · propagar para o projeto filho
lang: bash
codigo: |
  # Na raiz do SEU app (não no repo Converge/Seamwise/Task-Spec):
  /path/to/agent-harness-canonico-v2/install-harness /path/to/meu-app

  # Gates que o agente repete no build (filho):
  python -m config.context_builder render --slug meu-slug --phase 3
  python -m config.evidence_gate collect --root evidencias --task 01 \
    --criterion ac1 --command "pytest -q tests/test_export.py"
  python -m config.evidence_gate check --root evidencias --task 01

:::caso
fonte: harness
p: Pacote **descida nativo** (guia 07) ainda **evolui** no canônico: `descent_gate`, `authorization-gate`, template `descent/` — quando existirem, entram na mesma tabela via `stack_map`.

:::leve
cor: gold
frase: **Canônico concentra código dos gates; filho concentra código do produto.**

:::secao sdd-sim
num: 07
toc: SDD · chat e terminal
kicker: Como a master class
cor: cyan
titulo: Orquestração no filho — transcript + CLI.
intro: Mesmo exemplo `relatorio-mensal` da [master class 01-orquestracao](../../harness-master-class/html/01-orquestracao.html). Aqui o foco é **onde** cada passo toca disco no **projeto filho** (não no repo Converge).

:::imagine
cor: cyan
cena: Você assiste a uma peça pelo corredor com janelas: vê o chat numa sala e o terminal na outra — o harness liga as duas gravando arquivos entre cenas.

:::conceito
fonte: harness
p: O SDD no filho alterna **chat** (agente por fase) e **terminal** (kernels). O **fluxo** abaixo é o esqueleto; as simulações longas vêm em seguida. Exemplo fixo: slug **`relatorio-mensal`**.

:::fluxo
item: hot | cyan | Enter | Abrir fase | Terminal: `context_builder render` — manifesto do que ler agora
item: | gold | Exit | Fechar fase | Terminal: `context_builder write` — grava `HANDOFF.md` para a próxima
item: | accent | Build | Uma task | Código · `/validar` · `evidence_gate collect/check` · revisor-codigo
item: | green | Ship | Retro | Evidence de todas as tasks · sync-context · scorecard

:::par
esquerda: purple | Janela chat | Por fase SDD | `harness-brainstorm` → define → design → build → ship | Skills `/grill-me`, `/to-tasks`, `/to-prd` | Redige markdown em `projetos/{slug}/`
direita: cyan | Terminal | Por gate | `python -m config.context_builder` · `memory_gate prefetch` | `/validar` · `evidence_gate` · `fluxo_events emit` | Exit code verde — chat não substitui

:::tabela
cabecalho: Artefato | Onde no filho (relatorio-mensal)
linha: Slug SDD | `.claude/projetos/relatorio-mensal/` — ideia, grill, PRD, harness, handoff, fluxo
linha: Tasks | `tasks/relatorio-mensal/` — `01-export.md`, … (fatias verticais)
linha: Prova por task | `evidencias/` — manifesto + logs por task id
linha: Registro de entrega | `metrics/entregas.jsonl` — uma linha JSON por task (com `evidencias_ref`)

:::chamada silver | Analogia trio (só leitura) | `/to-tasks` ≈ plano fatiado (Seamwise) · evidence-gate + revisor ≈ prova antes de “aceite” · pacote **descida nativo** (guia implementação HTML) ≈ pre/barreira/selo **sem** instalar `cvg` no filho

:::codigo
titulo: Simulação · janela do chat (Cursor / Claude Code)
lang: transcript
codigo: |
  ┌─ Você ─────────────────────────────────────────────────────────────
  │ harness-brainstorm
  │ Quero um CSV mensal por cliente. Slug: relatorio-mensal. Só leitura em dev.
  └────────────────────────────────────────────────────────────────────
  ┌─ Agente · harness-brainstorm ──────────────────────────────────────
  │ Gravou .claude/projetos/relatorio-mensal/00-ideia.md e STATUS.md
  │ (exit) context_builder write --phase 0 …
  └────────────────────────────────────────────────────────────────────

  ┌─ Você ─────────────────────────────────────────────────────────────
  │ /grill-me   … entrevista …   harness-define
  └────────────────────────────────────────────────────────────────────
  ┌─ Agente · harness-define ───────────────────────────────────────────
  │ 01-grill.md · render --phase 1 no enter · write --phase 1 no exit
  └────────────────────────────────────────────────────────────────────

  ┌─ Você ─────────────────────────────────────────────────────────────
  │ harness-design
  └────────────────────────────────────────────────────────────────────
  ┌─ Agente · harness-design ───────────────────────────────────────────
  │ /to-prd → 02-prd.md · /harness-architect → 03-harness.md · write fase 2
  └────────────────────────────────────────────────────────────────────

  ┌─ Você ─────────────────────────────────────────────────────────────
  │ /to-tasks
  │ Quebra o PRD em fatias verticais para tasks/relatorio-mensal/
  └────────────────────────────────────────────────────────────────────
  ┌─ Agente · skill to-tasks ───────────────────────────────────────────
  │ Criou tasks/relatorio-mensal/01-export.md, 02-validacao.md, …
  └────────────────────────────────────────────────────────────────────

  ┌─ Você ─────────────────────────────────────────────────────────────
  │ harness-build — implementa a task 01-export
  └────────────────────────────────────────────────────────────────────
  ┌─ Agente · harness-build ────────────────────────────────────────────
  │ render --phase 3 --task tasks/…/01-export.md · código · /validar
  │ revisor-codigo · evidence_gate collect/check · task 01 = done
  └────────────────────────────────────────────────────────────────────

  ┌─ Você ─────────────────────────────────────────────────────────────
  │ harness-ship
  └────────────────────────────────────────────────────────────────────
  ┌─ Agente · harness-ship ─────────────────────────────────────────────
  │ evidence_gate check (todas) · sync-context · 05-retro.md · scorecard
  └────────────────────────────────────────────────────────────────────

:::codigo
titulo: Simulação · terminal (trecho por fase — no repo filho)
lang: bash
codigo: |
  SLUG=relatorio-mensal

  # Fase 1 enter (define) — padrão nas fases 2–4 no enter
  python -m config.context_builder render --slug "$SLUG" --phase 1

  # Fase 1 exit (define)
  python -m config.context_builder write --slug "$SLUG" --phase 1 \
    --decisoes "…" --pendencias "…" --arquivos "01-grill.md" --proximo "harness-design"

  # Fase 3 enter (build task 01)
  python -m config.memory_gate prefetch --slug "$SLUG" || true
  python -m config.context_builder render --slug "$SLUG" --phase 3 \
    --task tasks/relatorio-mensal/01-export.md

  # Durante build task 01
  /validar
  python -m config.evidence_gate collect --root evidencias --task 01 \
    --criterion ac1 --command "pytest -q tests/test_export.py" \
    --test-path tests/test_export.py
  python -m config.evidence_gate check --root evidencias --task 01

  # Telemetria (fail-soft)
  python -m config.fluxo_events emit --slug "$SLUG" --event task_exit --task-id 01

:::caso
fonte: harness
p: Se você rodar `render` sem `HANDOFF.md` da fase anterior, o kernel sai **1** — o SDD **falha fechado** em papel, não no chat. Isso é o equivalente cultural de `PASS_PRE=MISSING`, implementado hoje via context-builder, não via Converge no filho.
p: **Mesmo antifraude (sessões 1–3) no filho harness:** slug `iniciativa-antifraude-tempo-real`, PRD com quatro squads, `/to-tasks` → `tasks/iniciativa-antifraude-tempo-real/T-DAPI-003-….md`, build com evidence-gate — **sem** `cvg`/`seamwise`/`taskspec` instalados; pacote descida nativo (guia 07) aproxima selo e compose.

:::chamada cyan | Dois condutores · antifraude | **Esta sessão = caminho B** (Cursor + `/install-harness`). **Caminho A** = Grok Build + `cvg` nos guias HTML **01–03**. Mesma ideia de produto, **instalações diferentes**.

:::par
esquerda: accent | Caminho A | Trio bootcamp | Repo **produto** com `converge/install.sh` | Host **Grok Build** · skills em `.grok/skills/` | Terminal **`cvg`** + bins Seamwise/Task-Spec
direita: cyan | Caminho B | Harness filho | **Seu app** após `/install-harness` | Host **Cursor** · agents `harness-*` em `.cursor/` | Terminal **`python -m config.*`** · **`/validar`** — **sem** Converge no app

:::tabela
cabecalho: Pergunta | A · Trio (sessões 1–3) | B · Harness (esta sessão 07)
linha: O que instala no repo | Converge `install.sh` + motores externos | `/install-harness` → `.claude/` + `.cursor/` + seeds
linha: Chat típico | Grok + skills Converge | `@harness-brainstorm` · `/to-tasks` · `harness-build`
linha: Terminal típico | `cvg lane` · `cvg next` · compose · stamp | `context_builder` · `evidence_gate` · ruff/mypy/pytest
linha: Onde estudar | `html-leitura/01`–`03` | Este guia **04** sessão 07 + master class orquestração

:::chamada red | Não misturar sem regra | **Grok conduz `cvg`** e **Cursor SDD** no **mesmo** repositório sem combinar condutores = **duas sequências** competindo. Use **um** galpão por sprint ou documente exceção explícita.

:::par
esquerda: purple | Chat (A ou B) | Papel | Invocar agente por fase · redigir · escolher skill | **Não** fecha gate sozinho
direita: cyan | Terminal (A ou B) | Papel | Gates mecânicos · exit code verde ou pare | Mesma regra no trio: **chat não substitui gate**

:::leve
cor: cyan
frase: **Chat invoca agentes; terminal grava prova; HANDOFF liga uma fase à seguinte.**

:::secao revisao
num: 08
toc: Revisão
kicker: O mapa mental
cor: green
ritmo: fecho
titulo: Compare método, produto e linha de produção.
intro: Essa distinção prepara a relação com Converge, Seamwise e Task-Spec.

:::cards
item: purple | Canônico | Método | Fonte propagável de agents, skills, regras, KBs e gates.
item: cyan | Filho | Produto | Repositório que recebe o método e constrói sua solução.
item: gold | SDD | Jornada | Sequência de ideia, requisitos, desenho, build e fechamento.
item: green | Kernels | Controles | Freios e provas especializados, sem um árbitro universal.

:::checagem
item: Consigo explicar por que o canônico não deve receber código de produto?
resp: Ele é **framework**: agents, skills, kernels, contratos. Código do app **vive no filho** instalado — senão confunde método com entrega e quebra `/install-harness`.
item: Consigo explicar como um instalador único continua modular?
resp: **`stack_map.json`**: foundation + categorias condicionais (`COPY`, `SKIP_STACK`, `KEEP`). Uma porta humana; **blocos** ligados pela stack — não um monólito de tudo sempre.
item: Consigo diferenciar o fluxo SDD do Dev Loop?
resp: **SDD** = fases 0–4, slug, PRD/tasks, DoD, ship. **Dev Loop** = `PROMPT.md`, 1–4h, loop com exit code — **pontual**, sem substituir projeto inteiro.
item: Consigo dizer por que fluxo-events não substitui evidence-gate?
resp: **`live.html`** observa telemetria (fail-soft). **Evidence-gate** prova critério de aceite da task com manifesto — ortogonais; observar ≠ aceitar.
chamada: green | Em uma frase | O harness v2 é **o método e o instalador do método**; não é a mesma coisa que a linha de produção do trio.

:::leve
cor: green
frase: **O canônico ensina e equipa; o projeto filho constrói e entrega.**
