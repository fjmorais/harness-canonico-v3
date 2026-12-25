---
formato: guia
titulo: Orquestração
descricao: Guia de leitura da master class do Agent Harness. A ordem do trabalho, da conversa inicial à entrega, e quem confere cada passo.
dia: Sessão 1 de 8
papel: Orquestração
rodape: Master class · Camada 1 · Orquestração
fechamento: Ordem não é burocracia. É o que permite saber, no fim, o que foi feito e por quem.
fontes: Capítulo da master class em sketch/harness-master-class, quadro de 15 de outubro de 2026 e plano em sketch/harness-evolution, deck de 17 de setembro de 2026. As analogias e o pedido de exemplo são deste guia.
idioma: pt-BR
perfil: leitura-dark-factory
fonte: capitulo | estudo | sketch/harness-master-class/01-orquestracao.md
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: quadro | estudo | sketch/harness-evolution/README.md
fonte: passo | estudo | sketch/harness-evolution/passo-a-passo.md
fonte: deck | estudo | slide-deck/harness-evolution-completo/outline.md
fonte: contexto | estudo | docs/context-builder-cheatsheet.md
fonte: devloop | estudo | docs/get-started/DEV-LOOP.md
fonte: evidencia | estudo | docs/evidence-gate-cheatsheet.md
fonte: fluxo | estudo | docs/fluxo-events-cheatsheet.md
fonte: guia | estudo | docs/get-started/HARNESS-GUIDE.md
fonte: como-usar | estudo | docs/get-started/COMO-USAR.md
fonte: novo-projeto | estudo | .cursor/commands/novo-projeto.md
---

:::hero
camada: 1
tag: Master class · Agent Harness
eyebrow: Guia de leitura · Camada 1 de 8
titulo: Antes de pedir rapidez,
destaque: combine a ordem.
lede: Um agente de código consegue escrever muito em pouco tempo. O problema é que ele também consegue escrever **a coisa errada** em pouco tempo. Este guia abre com **o que é harness** (tudo ao redor do modelo) e, na camada 1, responde: **quem faz o quê, em que ordem, e quem confere no fim?**
citacao: Forte não quer dizer completo. Quer dizer que a ordem funciona e se mostra.
glosa: A camada está forte no quadro de 15 de outubro. Ainda dá para pular uma etapa.
papel: Orquestração
lentes: Quem pede o trabalho e quem acompanha a entrega
limite: Sem prometer uma trava que impeça pular fase. Ela não existe.
leitura: Uma história contínua, seguindo um pedido de exemplo pelo harness. Leia na ordem. Cada capítulo usa o anterior.
ritmo: purple | O harness | palco em volta do modelo
ritmo: gold | Imagine | a cena, em linguagem de todo dia
ritmo: accent | Por dentro | a ideia, sem jargão
ritmo: cyan | Na planta | o harness de verdade
ritmo: green | Leve daqui | uma frase

:::secao historia
num: 01
toc: A pergunta
kicker: Por que existe
cor: gold
titulo: Um agente rápido sem ordem é só um erro mais rápido.
intro: O harness é tudo que fica **em volta** do modelo. Esta camada é a parte que decide a sequência do trabalho.

:::imagine
cor: gold
cena: Uma cozinha de restaurante numa sexta à noite. O pedido chega no papel. Alguém separa os ingredientes. O cozinheiro prepara. O chefe olha o prato no passe antes de ele sair. Se o garçom levasse a panela direto do fogo para a mesa, às vezes daria certo. Mas ninguém saberia dizer por que deu errado nas outras vezes.

:::conceito
fonte: capitulo
p: Orquestração é a **ordem do trabalho**. Um modelo de linguagem, sozinho, tende a fazer tudo ao mesmo tempo. Entende o pedido, decide a arquitetura, escreve o código e declara que terminou, tudo na mesma resposta. Quando algo sai errado, não há como saber em qual desses momentos o erro entrou.
p: O harness separa esses momentos. Primeiro se entende o problema. Depois se decide o que entra e o que fica de fora. Depois se escolhe a forma. Só então se constrói. E, no fim, alguém confere e fecha. Cada momento deixa um papel escrito, e o momento seguinte começa lendo esse papel, não a memória da conversa.
p: Esta camada tem uma particularidade. **Não existe um módulo chamado orquestração.** A ordem mora em três lugares. Nos agentes de cada fase, que carregam as instruções. Na prova por tarefa, que diz se o trabalho tem recibo. E no painel ao vivo, que mostra o que já correu.

:::caso
fonte: plano
p: Ao longo desta sessão vamos seguir um pedido de exemplo. Alguém pede ao agente um relatório novo num projeto que usa o harness. Sem orquestração, o agente abriria os arquivos e começaria a escrever. Com orquestração, o pedido entra por uma conversa inicial, vira um escopo com critérios que podem ser testados, ganha um desenho, é quebrado em tarefas, cada tarefa é construída e provada, e só então o fluxo fecha.
p: O pedido é inventado. O caminho que ele percorre é o caminho real do harness, o mesmo que o plano de evolução e o quadro de 15 de outubro descrevem.

:::prosa
p: Vale insistir num ponto, porque ele volta em todos os camadas. **O harness não deixa o agente mais inteligente.** Ele deixa o trabalho mais explícito. Cada fase que vira papel, cada critério que vira teste e cada entrega que vira recibo tira um pedaço do julgamento da cabeça de quem estava presente na conversa. Quando a sessão acaba, o papel fica. Quando outra pessoa, ou outro agente, chega amanhã, começa do papel e não de uma lembrança.

:::cards
item: gold | Fluxo completo | O SDD | Cinco fases para um trabalho com começo, meio e fim.
item: cyan | Tarefa pontual | O Dev Loop | Um caminho mais curto para um conserto ou ajuste.
item: green | Janela | O painel | Mostra o que estava previsto e o que de fato aconteceu.

:::leve
cor: gold
frase: O primeira camada não acelera o agente. Ele dá nome a cada momento do trabalho.

:::secao harness
num: 02
toc: O que é harness
kicker: Em volta do modelo
cor: purple
titulo: Harness é o palco, não o ator.
intro: **Harness** é tudo que fica **ao redor** do modelo de linguagem: instruções, ferramentas permitidas, memória entre sessões, provas mecânicas e a ordem do trabalho. O modelo **pensa e escreve**; o harness **decide como o trabalho entra, passa de fase e fecha**.

:::imagine
cor: purple
cena: Um teatro. O ator improvisa bem — mas sem roteiro, sem cenário fixo, sem maquinista e sem bilhete na porta, cada noite vira um show diferente e ninguém audita o que mudou. O harness é roteiro + cenário + regras de bastidor + recibo de entrada.

:::conceito
fonte: guia
p: **Ideia central:** tornar o trabalho com IA **explícito, repetível e auditável** no repositório. Conversa boa some quando a sessão acaba; agents, rules, skills, KBs, commands, artefatos em `.claude/projetos/{slug}/` e kernels em `config/*_gate/` ficam no git (ou no install do projeto).

:::tabela
cabecalho: Peça | O que faz | Exemplos neste método
linha: **Agents** | Papéis com instruções de fluxo | `harness-brainstorm`, `harness-build`, `harness-ship`
linha: **Skills** | Playbooks reutilizáveis | `install-harness`, `de-conformidade`, `context-handoff`
linha: **Rules** | Invariantes do projeto | SI/LGPD, DoD, git hygiene
linha: **KBs** | Conhecimento de domínio | FastAPI, Databricks, RAG, …
linha: **Commands** | Atalhos de fluxo | `/validar`, `/nova-branch`, `/fluxo-live`
linha: **Kernels / gates** | Prova ou freio mecânico | `evidence-gate`, `eval-gate`, `agent-policies`, `memory-gate`
linha: **Hooks** | Comportamento na sessão | Cursor `beforeShellExecution`, Claude PreToolUse
linha: **Contexto por fase** | O que ler e gravar | `context-manifest.yaml`, `HANDOFF.md`

:::prosa
p: **Orquestração** (este capítulo) amarra **quando** cada peça entra. Os outras camadas da master class aprofundam memória, ferramentas, prova, custo e governança.

:::cards
item: green | Vantagem 01 | Menos “o modelo achou” | Critérios testáveis e handoff entre dias.
item: cyan | Vantagem 02 | Gates ortogonais | Prova ≠ freio de shell ≠ eval offline.
item: gold | Vantagem 03 | Propagação | `/install-harness` do canônico + espelho Claude/Cursor.

:::caso
fonte: como-usar
p: No **Agent Harness Method**, o repositório **canônico** é só o **framework** (agents, skills, rules). O produto vive no projeto filho: você roda `/install-harness` e ganha `.claude/` + `.cursor/` + seeds `.harness/` alinhados à stack (pipeline, vault, etc.).

:::par
esquerda: cyan | Nativo · Claude Code / Cursor | Harness **da ferramenta** | `CLAUDE.md`, skills, subagentes, permissões, hooks. | Cursor: rules, agents, MCP, mesma sessão no editor. | Ótimo para iterar rápido no código do dia.
direita: gold | Instalado · Agent Harness Method | Harness **do seu repo** | SDD em cinco fases + Dev Loop + painel live. | Gates: evidence, eval, policies, memory, DE. | Propaga via `/install-harness` — não troca a IDE.

:::tabela
cabecalho: Pergunta | Nativo (IDE + Claude Code) | Harness instalado (Method)
linha: Quem manda na ordem? | Você + prompts + defaults da ferramenta | Agents `harness-*` + handoff + context-builder
linha: Prova de aceite | Testes que você rodar; hooks opcionais | Manifesto por task + `/validar` + evidence-gate
linha: Memória entre sessões | Memória do produto / arquivos que você mantém | memory-gate (JSONL + MEMORY.md aprovados)
linha: Governança shell | Permissões + políticas do app | agent-policies + githooks + playbook portal
linha: Onde vive | Config da IDE / pasta `.claude` local | `.claude/` + `.cursor/` versionados no **seu** repo
linha: Melhor para | Explorar, consertar pontual, protótipo | Projeto multi-dia, time, LGPD/DE, entrega com recibo

:::conceito
fonte: capitulo
p: **São complementares?** Sim. Você continua **no** Claude Code ou **no** Cursor — eles fornecem o **motor** (modelo, tools, UI). O harness instalado fornece o **processo** e os **contratos** do **seu** domínio. Analogia: a IDE é a estrada; o harness é o GPS + checklist + diário de bordo do **seu** caminhão de entrega.
p: **Quando usar só o nativo:** spike de uma tarde, script isolado, leitura de código, quando o custo de fase + recibo não compensa.
p: **Quando instalar o Method:** feature com critério de aceite, pipeline de dados, projeto com PII, várias sessões, revisão humana ou PR, necessidade de saber *o que* shipou e *com que prova*.
p: **Quando usar os dois juntos:** quase sempre em produção de software sério — abra o projeto **com** harness no Cursor/Claude Code; invoque `/dev` ou `harness-build` dentro do runtime nativo; deixe hooks e gates rodarem na mesma sessão.

:::chamada purple | Não confundir | “Claude Code já tem harness” = harness **genérico** do produto. “Meu harness” = harness **do projeto** — fluxo, stack, compliance — versionável e instalável via canônico.

:::leve
cor: purple
frase: Modelo = talento. Harness = turno, recibo e regra de casa.

:::secao fases
num: 03
toc: Cinco fases
kicker: O caminho completo
cor: accent
titulo: Cinco fases, cada uma deixa um papel.
intro: O nome técnico é **SDD**, desenvolvimento guiado por especificação. Na prática, são cinco conversas em sequência, cada uma com um dono.

:::imagine
cor: accent
cena: A reforma de uma casa. Primeiro você conversa com o arquiteto sobre o que quer. Depois ele escreve o que cabe no orçamento. Depois desenha a planta. Depois vem a obra, cômodo a cômodo. No fim, a vistoria, a entrega das chaves e o caderno com o que foi feito. Ninguém começa a quebrar parede na primeira conversa.

:::conceito
fonte: capitulo
p: As cinco fases têm nomes em inglês, porque são os nomes dos agentes. **Brainstorm** abre o problema e registra o que foi combinado. **Define** transforma a conversa em escopo, com critérios de aceite que um teste consegue verificar. **Design** escolhe a forma antes de qualquer linha de código. **Build** constrói tarefa por tarefa. **Ship** fecha, atualiza os documentos de contexto e confere a prova de cada tarefa do fluxo.
p: Existe ainda um sexto agente, o **iterate**, para quando algo muda no meio do caminho. Ele não é uma fase a mais. É a porta para voltar e ajustar sem fingir que a mudança não aconteceu.
p: A regra que amarra tudo é simples. Cada fase começa lendo o que a anterior escreveu. Se a conversa do brainstorm não virou papel, o define não tem de onde partir.

:::caso
fonte: passo
p: No nosso pedido de exemplo, o brainstorm registra que o relatório precisa sair por mês e que ninguém quer mexer no banco de produção. O define escreve critérios como “o relatório tem uma linha por cliente”. O design decide onde o código mora. O build cria as tarefas, cada uma com sua prova. O ship confere as provas, atualiza o contexto do projeto e fecha.

:::fluxo
item: hot | gold | 0 | Brainstorm | Abre o problema. Registra o combinado.
item: | accent | 1 | Define | Escopo e critérios que um teste verifica.
item: | cyan | 2 | Design | A forma, antes do código.
item: | green | 3 | Build | Tarefa por tarefa, cada uma com prova.
item: | purple | 4 | Ship | Confere, atualiza o contexto, fecha.

:::leve
cor: accent
frase: Cada fase começa lendo o papel da anterior, não a memória da conversa.

:::secao disco
num: 04
toc: No disco
kicker: Papel, não chat
cor: gold
titulo: Cada fase grava arquivos. A seguinte abre esses arquivos.
intro: O agente **pode** esquecer a conversa. O harness assume que **não** pode esquecer o que está escrito no repositório. `{slug}` é o nome curto do projeto, o mesmo em `.claude/projetos/{slug}/` e em `tasks/{slug}/`.

:::imagine
cor: gold
cena: Turno de guarda num prédio. Quem sai não conta a história inteira de boca para quem entra. Deixa o caderno na mesa: o que aconteceu, o que ficou pendente, o que a próxima ronda precisa conferir. O turno novo começa **lendo o caderno**, não adivinhando.

:::conceito
fonte: contexto
p: **Orquestração no disco** significa isto: cada fase SDD termina com artefatos versionáveis e, quase sempre, com um **handoff** em `.claude/projetos/{slug}/HANDOFF.md`. A fase seguinte **não** “adivinha” o chat — ela monta o pacote de leitura com o kernel **context-builder** (código Python no repositório, pasta `config/context_builder/`). Você **não** cria arquivos `render.py` no seu projeto; você **roda comandos** que o agente chama no enter/exit de cada fase.
p: O mesmo `{slug}` aparece em **três famílias de pasta** no SDD (no exemplo abaixo, `{slug}` = `relatorio-mensal`). **(A) Pasta do projeto SDD:** `.claude/projetos/relatorio-mensal/` — ideia, grill, PRD, handoff, telemetria `fluxo/` (cópia espelhada em `.cursor/projetos/relatorio-mensal/` se existir). **(B) Tarefas de build:** `tasks/relatorio-mensal/01-export.md` na **raiz do repo** do produto. **(C) Provas mecânicas:** `evidencias/tasks/01.yaml` e `evidencias/logs/01/` na raiz + uma linha em `metrics/entregas.jsonl`. Dev Loop usa **outros** caminhos (sessão **O atalho**).
p: Arquivos em `.harness/` (muitos gitignored) guardam **estado da sessão** (fase ativa, seeds de gates). Sustentam hooks; **não** substituem os arquivos versionados do slug.

:::tabela
cabecalho: Comando CLI | O que faz | Onde está o código
linha: `python -m config.context_builder render --slug … --phase N` | Monta o **manifesto da fase** (lista kb, skills, tools, sources — **sem** colar o corpo dos arquivos). A partir da fase 1, **exige** `HANDOFF.md` da fase N−1. | Pacote `config/context_builder/` (`render.py`, `handoff.py`, …)
linha: `python -m config.context_builder write --slug … --phase N` | Grava ou substitui **`HANDOFF.md`** (decisões, pendências, arquivos, próximo passo) e acrescenta em **`HANDOFF-HISTORICO.md`**. | Mesmo pacote; skill `context-handoff` só roteia este write
linha: `python -m config.context_builder clear-phase` | Desliga gate de fase ativa na sessão local. | Hook + `.harness/context/` (local)

:::caso
fonte: contexto
p: Trate **`render`** como “**o que ler agora**” (enter da fase) e **`write`** como “**o que deixar escrito para o próximo**” (exit da fase). São **subcomandos da CLI**, não markdown que você nomeia à mão.

:::tabela
cabecalho: Fase | Agente | Grava (principal) | Caminho no exemplo `relatorio-mensal`
linha: 0 · Brainstorm | harness-brainstorm | Ideia + status + início telemetria | `.claude/projetos/relatorio-mensal/00-ideia.md`, `STATUS.md`, `fluxo/events.jsonl`
linha: 1 · Define | harness-define | Grill (+ judge opcional) | `.claude/projetos/relatorio-mensal/01-grill.md`
linha: 2 · Design | harness-design | PRD + desenho do harness do produto | `.claude/projetos/relatorio-mensal/02-prd.md`, `03-harness.md` — **ainda sem** pasta `tasks/…`
linha: 3 · Build (1º passo) | **`/to-tasks`** (skill/comando) | **Cria** os arquivos de task a partir do PRD | `tasks/relatorio-mensal/01-export.md`, `02-validacao.md`, … (fatias verticais + critérios)
linha: 3 · Build (por task) | **harness-build** | **Executa** uma task de cada vez | código do produto + prova (`evidencias/…`) + linha em `metrics/entregas.jsonl`
linha: 4 · Ship | harness-ship | Retro + fechamento | `.claude/projetos/relatorio-mensal/05-retro.md`, `STATUS.md` atualizado, `evidence_gate check` em todas as tasks

:::tabela
cabecalho: Fase | Agente | Entrada da fase seguinte
linha: 0 · Brainstorm | Ideia + checklist; handoff fase 0
linha: 1 · Define | Lê `00-ideia.md` → produz grill
linha: 2 · Design | Lê `01-grill.md` → PRD e harness — **sem tasks ainda**
linha: 3 · Build | PRD pronto → **`/to-tasks`** gera `tasks/{slug}/` → **`harness-build`** por task
linha: 4 · Ship | Recibos de **todas** as tasks do fluxo

:::conceito
fonte: guia
p: **Onde nascem as tasks?** Na **fase 3 (Build)**, mas **antes** do primeiro `harness-build`. O **Design (fase 2)** termina com o PRD e o desenho do harness do produto — não com arquivos em `tasks/`. Quem **quebra** o PRD em tickets locais é o **`/to-tasks`** (skill `to-tasks`): cria `tasks/relatorio-mensal/01-….md`, `02-….md`, …, com status, bloqueios e critérios de aceite. Costuma haver uma conversa curta (granularidade ok?) antes de gravar os arquivos.
p: **`harness-build` não dispara `/to-tasks` como subagente.** No agente versionado (`harness-build.md`), a delegação via `Task(...)` documentada é para papéis como **`revisor-codigo`** — não para `to-tasks`. O build **assume** que `tasks/{slug}/NN-*.md` **já existem**; lê uma task, implementa, `/validar`, revisor, evidence-gate, marca **done** e para (próxima task = nova invocação ou “continua a 02”).
p: **Quem chama `/to-tasks`?** No fluxo oficial (`HARNESS-GUIDE`, `/novo-projeto`), é um **passo 7 explícito** entre design e build — você digita **`/to-tasks`** ou pede “quebra o PRD em tasks”. Não está embutido no enter do `harness-build`. Se o agente fizer o breakdown na mesma conversa **antes** de buildar, está seguindo a **skill** `to-tasks`, não um hook automático do build.
p: Resumo: **Design** = o quê e a forma · **`/to-tasks`** = plano fatiado em disco (passo **próprio**) · **`harness-build`** = executar **uma** fatia com prova.

:::chamada green | Entre 2 e 3 | Design fechou → **`/to-tasks`** (passo separado) → **`harness-build`** na task 01. Se `tasks/` já existir, vá direto ao build.

:::fluxo
item: hot | gold | 0 | Brainstorm | **Onde:** `.claude/projetos/relatorio-mensal/` · **Grava:** `00-ideia.md`, `STATUS.md`, começa `fluxo/` · **Exit:** `write` → `HANDOFF.md` (fase 0)
item: | accent | 1 | Define | **Enter:** `render --phase 1` (lê handoff 0) · **Grava:** `01-grill.md` · **Exit:** handoff fase 1
item: | cyan | 2 | Design | **Enter:** `render --phase 2` · **Grava:** `02-prd.md`, `03-harness.md` · **Sem** `tasks/` ainda · **Exit:** handoff fase 2
item: | gold | →3 | /to-tasks | **Lê:** `02-prd.md` · **Grava:** `tasks/relatorio-mensal/01-export.md`, `02-….md`, … · **Passo separado** (`/to-tasks`) — **não** é subagente do harness-build
item: | green | 3 | harness-build | **Enter:** `render --phase 3 --task tasks/…/01-export.md` · **Executa só a task 01** (código + evidencias) · Repete para 02, 03… · **Exit:** handoff quando fechar lote ou task
item: | purple | 4 | Ship | **Enter:** `render --phase 4` · **Confere:** evidence-gate em **todas** as tasks · **Grava:** `05-retro.md`, fecha `STATUS.md`

:::trilho
item: A | Pasta slug (SDD) | Tudo que é “papel do fluxo” vive em `.claude/projetos/relatorio-mensal/` — inclusive `HANDOFF.md` e `context-manifest.yaml`.
item: B | Raiz do repo (produto) | **`/to-tasks`** cria `tasks/relatorio-mensal/*.md`; **`harness-build`** altera código e provas; entrega em `metrics/entregas.jsonl`.
item: C | Entre fases | Quem entra roda **`render`**; quem sai roda **`write`**. O próximo agente abre o handoff, não o histórico do chat.

:::prosa
p: Em **todas** as fases, no exit, o **`write`** grava quatro seções fixas no handoff. O **`render`** da fase seguinte valida que esse handoff existe e que a fase bate (ex.: saiu define → handoff deve estar em fase 1 antes do design). Na fase 3, `context-manifest.yaml` no slug lista o que cada task pode estreitar.

:::conceito
fonte: novo-projeto
p: **SDD de ponta a ponta no chat** — ordem que o `/novo-projeto` documenta. Você **invoca agentes/comandos** na janela do Cursor ou Claude Code; o agente **grava arquivos** e, em muitos exits, roda **`context_builder write`**. Comandos **`python -m config.*`** abaixo são o que o **agente** executa no terminal integrado (você pode rodar à mão para debug).

:::tabela
cabecalho: # | Fase SDD | O que digitar no chat | Principal no disco (`relatorio-mensal`)
linha: 1 | 0 · Brainstorm | `harness-brainstorm` ou `/novo-projeto` | `.claude/projetos/relatorio-mensal/00-ideia.md`, `STATUS.md`
linha: 2 | 1 · Define | `/grill-me` → depois `harness-define` | `01-grill.md` + `HANDOFF.md`
linha: 3 | 2 · Design | `harness-design` (inside: `/to-prd`, `/harness-architect`) | `02-prd.md`, `03-harness.md`
linha: 4 | 3 · Build (quebra) | **`/to-tasks`** — passo **antes** do build | `tasks/relatorio-mensal/01-export.md`, …
linha: 5 | 3 · Build (exec) | `harness-build` — **uma task por vez** (“implementa task 01”) | código + `evidencias/` + `metrics/entregas.jsonl`
linha: 6 | 4 · Ship | `harness-ship` | `05-retro.md`, STATUS fechado, evidence check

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
titulo: Simulação · terminal (trecho que o agente repete por fase)
lang: bash
codigo: |
  # slug fixo do exemplo
  SLUG=relatorio-mensal

  # --- Fase 1 enter (define) — idem padrão nas fases 2–4 no enter ---
  python -m config.context_builder render --slug "$SLUG" --phase 1

  # --- Fase 1 exit (define) ---
  python -m config.context_builder write --slug "$SLUG" --phase 1 \
    --decisoes "…" --pendencias "…" --arquivos "01-grill.md" --proximo "harness-design"

  # --- Fase 3 enter (build task 01) ---
  python -m config.memory_gate prefetch --slug "$SLUG" || true
  python -m config.context_builder render --slug "$SLUG" --phase 3 \
    --task tasks/relatorio-mensal/01-export.md

  # --- Durante build task 01 (gates) ---
  /validar
  python -m config.evidence_gate collect --root .claude/projetos/$SLUG/evidencias \
    --task 01 --criterion ac1 --command "python3 -m pytest -q tests/test_export.py" \
    --test-path tests/test_export.py
  python -m config.evidence_gate check --root .claude/projetos/$SLUG/evidencias --task 01

  # --- Telemetria (fail-soft, enter/exit build) ---
  python -m config.fluxo_events render --slug "$SLUG"
  # Abrir: .claude/projetos/$SLUG/fluxo/live.html  (ou /fluxo-live)

  # --- Fase 4 ship (fechamento) ---
  python -m config.evidence_gate check --root .claude/projetos/$SLUG/evidencias \
    --task 01 --entregas metrics/entregas.jsonl --issue 01
  python -m config.eval_gate run
  python -m config.eval_gate ship-gate

:::chamada cyan | Dois lugares | **Chat** = você escolhe o agente/comando. **Terminal** = CLIs `config.*` que o agente roda (e você pode repetir para conferir).

:::codigo
titulo: Trecho · ideia após o brainstorm
lang: markdown
codigo: |
  # Relatório mensal por cliente
  ## Ideia
  Export CSV por mês, somente leitura no warehouse de dev.
  ## SI Assessment
  Nível: **b** — sem PII no relatório de exemplo.

:::codigo
titulo: Trecho · handoff após o define (fictício)
lang: markdown
codigo: |
  ## Decisões tomadas
  - Uma linha por cliente por mês; sem escrita em produção.
  ## Próximo passo
  Abrir `02-prd.md` no harness-design.

:::codigo
titulo: Trecho · manifesto de evidência (forma real, ids fictícios)
lang: yaml
codigo: |
  # evidencias/tasks/01.yaml (raiz do repo do produto)
  task_id: "01"
  criteria:
    ac1:
      command: "python3 -m pytest -q tests/test_export.py"
      log_path: "logs/01/ac1.log"
      exit_code: 0

:::codigo
titulo: CLI · render e write (copie o padrão)
lang: bash
codigo: |
  python -m config.context_builder render --slug relatorio-mensal --phase 1
  python -m config.context_builder write --slug relatorio-mensal --phase 1 \
    --decisoes "…" --pendencias "…" --arquivos "01-grill.md" --proximo "harness-design"

:::chamada accent | Regra prática | Perdido? Abra `.claude/projetos/relatorio-mensal/HANDOFF.md` e o path da trilha **fluxo** acima — não reabra o chat do zero.

:::leve
cor: gold
frase: A ordem vive nos arquivos do slug — o chat só ajuda a escrevê-los.

:::secao devloop
num: 05
toc: O atalho
kicker: Tarefa pontual
cor: cyan
titulo: Nem toda tarefa merece uma reforma inteira.
intro: Para um ajuste pequeno, cinco fases seriam cerimônia demais. O harness tem um caminho curto, o **Dev Loop**.

:::imagine
cor: cyan
cena: Trocar a torneira da cozinha não exige arquiteto. Exige saber qual torneira, ter a ferramenta certa, fechar o registro antes e conferir que não ficou pingando. É curto, mas ainda tem ordem.

:::conceito
fonte: capitulo
p: O Dev Loop é a execução ágil de uma tarefa pontual. Ele não é uma sexta fase do SDD. É outro caminho, com outro mapa. Tem um arquivo de progresso, um registro do que foi tentado e um agente executor que segue a tarefa até ela passar na validação.
p: Se a sessão cai no meio, o Dev Loop sabe retomar de onde parou, lendo o progresso. Isso será assunto da camada de confiabilidade. Aqui basta saber que o atalho também deixa rastro, e que o rastro dele mora num lugar diferente das tarefas do SDD.

:::caso
fonte: quadro
p: No harness, o atalho tem sua própria pasta de progresso e de registros. As tarefas do fluxo completo ficam em outra pasta, separadas por projeto. Os dois não se misturam. O painel também sabe a diferença. Quando o nome do trabalho começa com dev-loop, ele desenha o mapa curto em vez do mapa das cinco fases.

:::cards
item: cyan | Tarefa | `.claude/dev/tasks/PROMPT_{NOME}.md` | O prompt-crafter gera; o dev-loop-executor segue.
item: green | Retomada | `.claude/dev/progress/PROGRESS_{NOME}.md` | Memory bridge entre sessões (`--resume`).
item: purple | Painel | `.claude/projetos/dev-loop-{nome}/fluxo/` | Telemetria do mapa curto (0–6), como no SDD.

:::codigo
titulo: Trecho · cabeçalho de PROMPT (ilustrativo)
lang: markdown
codigo: |
  # PROMPT_EXPORT_CSV
  ## Objetivo
  Corrigir export mensal já decidido — sem PRD novo.

:::chamada purple | Painel real (demo Dev Loop) | Mapa curto 0–6 com eventos fictícios: [dev-loop-export-csv](../demo-fluxo/dev-loop-export-csv/fluxo/live.html).

:::prosa
p: Como escolher entre os dois? Uma pergunta resolve quase sempre. **Existe alguma decisão aqui que outra pessoa precisa aprovar antes de construir?** Se existe, é SDD, porque as fases servem justamente para que essa decisão vire papel antes do código. Se a tarefa já está decidida e só falta executar, como corrigir um teste quebrado ou renomear uma função, é Dev Loop. Errar para o lado do SDD custa algum tempo. Errar para o lado do Dev Loop custa uma decisão que ninguém aprovou.

:::par
esquerda: gold | SDD | Um trabalho com escopo. | Cinco fases com dono. | Tarefas por projeto. | Fecha com o ship.
direita: cyan | Dev Loop | Uma tarefa pontual. | Um executor e um progresso. | Retoma de onde parou. | Fecha quando valida.

:::leve
cor: cyan
frase: O atalho é mais curto, não é sem ordem.

:::secao prova
num: 06
toc: Duas autoridades
kicker: Quem confere
cor: green
titulo: O recibo segura a entrega. O painel só mostra.
intro: Dois mecanismos acompanham o fluxo. Um deles pode dizer **não**. O outro só conta o que aconteceu.

:::imagine
cor: green
cena: Você comprou um móvel. No aplicativo da loja, o rastreio mostra o caminhão saindo, chegando ao bairro, parando na sua porta. Isso é útil. Mas o que vale, se houver problema, é o comprovante de entrega assinado. O rastreio pode falhar e o móvel chegar. O comprovante é que prova.

:::conceito
fonte: capitulo
p: A primeira autoridade é a **prova por tarefa**. Para dizer pronto, a tarefa precisa de um recibo no disco: o que foi rodado, o que saiu na tela e a referência na linha de entregas. Sem recibo, a tarefa não está pronta, mesmo que o agente diga que terminou.
p: A segunda autoridade é a **telemetria**, o painel ao vivo. Cada fase, cada tarefa e cada ajudante chamado deixa um rastro. Esse rastro ajuda a enxergar o que aconteceu. Mas a telemetria é **branda**. Se um evento deixar de ser registrado, o trabalho não para e a entrega não é reprovada. O painel é o rastreio do aplicativo. O recibo é o comprovante assinado.

:::caso
fonte: passo
p: No pedido de exemplo, enquanto o relatório é construído, o painel mostra duas camadas. Por baixo, esmaecido, o mapa do que estava previsto. Por cima, a trilha real: quem entrou, quais tarefas abriram e fecharam, quem foi chamado para revisar. Dá para ver que o build abriu três tarefas e que a segunda chamou um revisor.
p: Os recibos ficam em outro lugar, um por tarefa, na pasta de evidências do projeto. O fechamento lê esses recibos antes de carimbar o fim. Não lê o painel.

:::prosa
p: O **painel ao vivo** é um único arquivo HTML por slug, gerado a partir dos eventos no disco. Você abre no browser — não precisa estar na conversa para ver o fluxo. O comando **`/fluxo-live`** aponta para esse arquivo; no canônico também dá para servir a pasta com um HTTP simples na raiz do projeto.

:::tabela
cabecalho: Fluxo | Pasta no disco (Claude) | Arquivos principais
linha: SDD · slug `relatorio-mensal` | `.claude/projetos/relatorio-mensal/fluxo/` | `events.jsonl` (rastro) + **`live.html`** (painel)
linha: SDD · espelho Cursor | `.cursor/projetos/relatorio-mensal/fluxo/` | Mesma cópia, se a pasta existir
linha: Dev Loop | `.claude/projetos/dev-loop-{nome}/fluxo/` | Mesmo par; mapa **0–6** em vez de fases 0–4
linha: Auxiliar local | `projetos/{slug}/fluxo/stack.json` | Pilha de delegação; gitignored, fail-soft

:::prosa
p: Layout **Opção C** do painel (três camadas na mesma página). **Mapa previsto**, esmaecido: todas as fases e agentes possíveis do SDD ou do Dev Loop. **Trilha de execução**: só o que de fato entrou — agentes, `task_enter` / `task_exit`, subagentes ligados por `parent_event_id`. **Timeline** humana, em ordem. À direita (ou abaixo no mobile), **resumo** com contagem de agentes e tasks.

:::embed
arquivo: demo-fluxo/relatorio-mensal/fluxo/live.html
inline: sim
alt: Painel live Opção C — demo relatorio-mensal
legenda: O **`live.html`** do demo vai **dentro deste guia** no build (mesmo painel que `/fluxo-live`). Regenere eventos com `python3 sketch/harness-master-class/scripts/seed_demo_fluxo.py` e rode o `build.py` de novo.

:::fluxo
item: | gold | 0 | Brainstorm | Previsto · ideia
item: | accent | 1 | Define | Previsto · grill
item: | cyan | 2 | Design | Previsto · PRD
item: hot | green | 3 | Build | **Aqui** · tasks abertas
item: | purple | 4 | Ship | Previsto · fecho

:::linha
item: green | Trilha real | harness-build entrou | Fase 3 · build do relatório mensal
item: cyan | Trilha real | task_enter · 01-export | Task de export CSV
item: gold | Trilha real | revisor-codigo | Subagente · parent_event_id
item: green | Trilha real | task_exit · 01-export | Task fechou · painel atualiza

:::codigo
titulo: Trecho · linha em events.jsonl (forma real, ids fictícios)
lang: json
codigo: |
  {"event_type":"task_enter","slug":"relatorio-mensal","phase":3,
   "agent":"harness-build","task_id":"01-export","event_id":"…"}

:::codigo
titulo: Abrir o painel no browser (exemplo SDD)
lang: bash
codigo: |
  # a partir da raiz do projeto:
  python3 -m http.server 8765 \
    --directory .claude/projetos/relatorio-mensal/fluxo
  # abra http://localhost:8765/live.html

:::chamada cyan | O que você vê | Esmaecido = roteiro. Colorido = o que já correu. Se `live.html` estiver velho, rode `python -m config.fluxo_events render --slug relatorio-mensal`.

:::prosa
p: Por que a telemetria é branda? Porque ela é o tipo de coisa que falha por motivos bobos. Um arquivo que não abriu, uma pasta que não existia, um evento que ficou grande demais. Se cada falha dessas travasse o trabalho, a pessoa passaria a tarde consertando o painel em vez de entregar o relatório. O harness escolheu o contrário. **O painel pode falhar em silêncio. O recibo não.** O arquivo de eventos tem um teto de tamanho e, quando chega nele, descarta os mais antigos e avisa. No fechamento, guarda só os cem últimos e redesenha o painel.

:::chamada green | A regra desta camada | O painel pode estar bonito e a entrega estar sem prova. O contrário também acontece. **Quem fecha o fluxo é o recibo, não o desenho.**

:::leve
cor: green
frase: Telemetria ajuda a enxergar. Só o recibo autoriza dizer pronto.

:::secao antes
num: 07
toc: Setembro
kicker: Como era antes
cor: purple
titulo: Em setembro, este já era a camada mais forte.
intro: A história da evolução não começa do zero. Começa de um núcleo que já funcionava e de duas faltas que ninguém escondeu.

:::imagine
cor: purple
cena: Uma casa já de pé, com cozinha e sala funcionando. A família mora nela. A reforma planejada é nos outros cômodos. Mas na porta da frente há um bilhete. Ainda falta uma tranca que impeça entrar pela janela.

:::conceito
fonte: deck
p: O deck de 17 de setembro de 2026 tratava a orquestração como o núcleo forte do harness. Já existiam as cinco fases, o Dev Loop, cerca de trinta e três agentes, o freio contra comandos perigosos, a prova por tarefa, a telemetria e a checagem de dados. O painel e o fluxo funcionavam.
p: As outras seis camadas daquele deck eram o salto seguinte. Contexto, memória, ferramentas, confiabilidade, avaliação e custo estavam incompletos. A orquestração não estava. Mas o deck registrava duas faltas nesta camada. Não havia um mecanismo que impedisse pular uma etapa. E não havia uma revisão em paralelo no fechamento.

:::caso
fonte: plano
p: As duas peças que sustentam esta camada nasceram no mesmo dia, 13 de agosto de 2026. Uma decisão fixou a prova por tarefa. A outra fixou a telemetria do painel. Quem abrir o deck de setembro procurando uma camada fraco com este nome não encontra. Encontra um núcleo e uma lista curta do que ainda não era trava.

:::leve
cor: purple
frase: Em setembro a ordem já existia. A trava contra pular etapa, não.

:::secao hoje
num: 08
toc: Hoje
kicker: Quadro de 15 de outubro
cor: red
titulo: Forte, com duas portas ainda sem tranca.
intro: O quadro de 15 de outubro marca a camada como **forte**. As duas faltas de setembro continuam lá, e o texto diz isso.

:::imagine
cor: red
cena: Um prédio com portaria que funciona. Todo visitante é anunciado, assina o livro e recebe crachá. Mas a porta da garagem não tem tranca. Quase ninguém entra por ali. Só que, se alguém entrar, a portaria não fica sabendo.

:::conceito
fonte: quadro
p: Forte, aqui, significa que o fluxo de cinco fases, o Dev Loop e o painel funcionam de verdade. Não significa que é impossível pular uma etapa. Se a pessoa, ou o próprio agente, simplesmente não chamar a fase seguinte, nada a obriga. A ordem é sustentada por instruções escritas nos agentes, não por uma trava mecânica.
p: A segunda falta também continua. No fechamento, um revisor olha o trabalho, mas não há uma revisão paralela, com mais de um olhar independente ao mesmo tempo.
p: Existe uma ajuda que vem de outra camada. O módulo de contexto se recusa a montar o pacote de uma fase se a fase anterior não deixou seu papel de passagem. Isso ajuda a ordem, mas pertence à camada de contexto. Não é uma trava desta camada.

:::caso
fonte: capitulo
p: No nosso pedido de exemplo, nada impediria alguém de chamar o build direto, sem passar pelo define. O módulo de contexto reclamaria da passagem ausente, e o ship cobraria o recibo de cada tarefa. Mas a fase pulada não dispararia um alarme próprio.

:::prosa
p: Por que isso ainda é forte, então? Porque a classificação mede se a camada funciona no dia a dia, não se ele é à prova de sabotagem. Na prática, quem usa o harness passa pelas fases, porque cada agente pede o papel da fase anterior e o fechamento cobra recibo. A porta da garagem existe e está documentada. **Esconder a porta seria pior do que deixá-la sem tranca.** O texto honesto diz as duas coisas na mesma frase, e é assim que esta sessão deve ser contada.

:::par
esquerda: green | Como contar | Forte, com ressalva. | O fluxo funciona e se mostra. | A prova por tarefa é dura. | Pular etapa ainda é possível. | Revisão paralela ainda não existe.
direita: red | Como não contar | Forte, sem ressalva. | O harness impede pular fase. | O painel garante a entrega. | A telemetria reprova o trabalho. | A recusa do contexto é desta camada.

:::leve
cor: red
frase: Forte é o fluxo que corre e se mostra. A tranca da garagem ainda falta.

:::secao construcao
num: 09
toc: Como foi feito
kicker: A construção
cor: silver
titulo: Uma orquestra sem maestro, só com partitura.
intro: Os outras camadas ganharam um módulo próprio. Este foi construído **espalhado**, de propósito.

:::imagine
cor: silver
cena: Uma orquestra de câmara sem regente. Cada músico tem a partitura, sabe quando entra e escuta o colega do lado. Não há uma pessoa no centro dando o tempo. A ordem está escrita no papel que cada um carrega.

:::conceito
fonte: plano
p: Não houve um ciclo de construção chamado orquestração. A ordem está escrita nas instruções de cada agente de fase. O agente de build sabe que deve emitir um evento ao começar e ao terminar cada tarefa. O agente de ship sabe que deve conferir os recibos e atualizar o contexto. Cada um carrega sua parte da partitura.
p: As duas peças com módulo próprio são a prova por tarefa e a telemetria. Ambas são copiadas para todo projeto que instala o harness, junto com um arquivo inicial que a reinstalação **não apaga**. Se o projeto ajustou esse arquivo, o ajuste fica.

:::caso
fonte: capitulo
p: No disco, a partitura mora nas instruções de cada agente de fase, com cópia idêntica para o outro editor. A prova e a telemetria têm contratos escritos e decisões de agosto que explicam por que uma é dura e a outra é branda. Não existe um papel de “responsável pelo fluxo”. Ninguém ocupa o centro da orquestra.

:::painel
kicker: E se eu quiser abrir no disco?
cor: silver
p: A tabela da seção **No disco** é o mapa de estudo. Depois, quatro paradas no canônico: instruções do harness-build (eventos por task), contrato fluxo-events (mapa 0–4), contrato evidence-gate (recibo), ADRs 004 e 005 (dura vs branda).
p: Painel ao vivo: `.claude/projetos/{slug}/fluxo/live.html` — comando `/fluxo-live`. Complementa STATUS e recibos; não substitui.

:::trilho
item: 01 | Partitura | As instruções escritas em cada agente de fase.
item: 02 | Recibo | A prova por tarefa, que pode dizer não.
item: 03 | Rastreio | A telemetria, que só mostra.
item: 04 | Painel | O mapa previsto e a trilha real, lado a lado.

:::leve
cor: silver
frase: A ordem desta camada não tem dono único. Está escrita em cada agente.

:::secao revisao
ritmo: fecho
num: 10
toc: Revisão
kicker: Três frases
cor: green
titulo: Se você explica cada uma com o pedido de exemplo, a sessão valeu.
intro: Não decore nomes de arquivo. Guarde as três ideias e a linha do tempo.

:::cards
item: gold | Verdade 01 | A ordem tem nome. | Brainstorm, define, design, build e ship. Cada fase lê o papel da anterior.
item: green | Verdade 02 | O recibo fecha. | A prova por tarefa é dura. O painel é só rastreio e nunca reprova.
item: red | Verdade 03 | Forte com ressalva. | Ainda dá para pular uma etapa. Ainda não há revisão paralela.

:::chamada purple | Desenhe de memória | Um pedido entra pelo brainstorm, atravessa as cinco fases e sai pelo ship. Ao lado, um atalho curto chamado Dev Loop. Por cima de tudo, o painel. Embaixo, os recibos. Se o desenho tiver uma trava entre as fases, ele está adiantado.

:::checagem
item: Dizer em uma frase **o que é harness** e nomear **três componentes** (ex.: agents, rules, gates).
resp: **Harness** é tudo ao redor do modelo (instruções, tools, provas, ordem do trabalho). Três peças: **agents** (papéis como `harness-build`), **rules** (invariantes SI/DoD) e **kernels/gates** (ex.: `evidence-gate`, `agent-policies`).
item: Comparar **harness nativo** (Claude Code / Cursor) vs **harness instalado** — e por que são **complementares**.
resp: **Nativo** = motor da IDE (skills, rules, MCP, hooks). **Instalado** = processo do **seu** repo (SDD, tasks, recibos, `/install-harness`). **Complementares:** mesma sessão — IDE executa; harness do projeto define fases, handoff e prova.
item: Explicar, com a cozinha do restaurante, **por que um agente rápido precisa de ordem**.
resp: Sem ordem, o “prato” sai rápido mas **ninguém sabe em qual passo falhou** — pedido, prep, cozinha e passe misturados. Ordem = **momento nomeado** + papel escrito para o próximo turno.
item: Dizer o que **cada uma das cinco fases** deixa escrito e **em qual pasta** (slug SDD vs Dev Loop).
resp: **0–4 SDD** em `.claude/projetos/{slug}/` (`00-ideia`, `01-grill`, `02-prd`, `03-harness`, `05-retro`, `HANDOFF.md`); **tasks** em `tasks/{slug}/`; **provas** em `evidencias/`. **Dev Loop** usa `.claude/dev/progress/` e slug `dev-loop-*` — não o mesmo pacote de fases 0–4.
item: Separar o **SDD** do **Dev Loop** com um exemplo de cada.
resp: **SDD:** slug `relatorio-mensal` — brainstorm → … → ship, PRD + `/to-tasks` + build por task. **Dev Loop:** ex. `dev-loop-export-csv` — conserto pontual, progresso + ledger, mapa 0–6, sem as cinco fases completas.
item: Explicar por que o **recibo** fecha e o **painel** não.
resp: **Recibo** = `evidence-gate` (manifesto, logs, `entregas.jsonl`) — **hard**, bloqueia “done”/ship sem prova. **Painel** = `fluxo-events` / `live.html` — **fail-soft**, só orienta; falha de emit não trava build nem ship.
item: Dizer quais **duas faltas** continuam desde setembro.
resp: (1) **Nenhum mecanismo** que **impeça de fato** pular uma fase SDD. (2) **Nenhuma revisão em paralelo** no fechamento — ship segue sequencial, sem segundo trilho de review automático.

:::linha
item: cyan | 13 de agosto | Prova e telemetria | Nascem as decisões 004 e 005.
item: purple | 17 de setembro | O deck | Orquestração já é o núcleo forte.
item: green | 15 de outubro | O quadro | Forte, com as duas faltas registradas.

:::leve
cor: green
frase: Na próxima sessão, o que cada fase recebe para trabalhar.
