---
formato: guia
titulo: Harness v2 versus trio — instala e usa
descricao: Como comparar o que cada lado instala no disco e como usar no dia a dia; trio com instaladores separados e força conjunta.
idioma: pt-BR
dia: Sessão 5 de 6
papel: Comparador
rodape: Sessão 5 · Comparação
fechamento: Entender as relações evita procurar uma ferramenta única para perguntas diferentes.
fontes: Sketch comparativo do harness canônico v2, leitura de 16 de outubro de 2026.
perfil: leitura-dark-factory
fonte: comparacao | estudo | ../05-comparacao.md
---

:::hero
tag: Guia de leitura · Sessão 5
eyebrow: Instala · usa · compara
titulo: Dois kits, uma pergunta por linha.
destaque: O que vai para o repo e quem manda no terminal.
lede: **Harness v2** = um `/install-harness` no **app filho** (método SDD + gates). **Converge + Seamwise + Task-Spec** = **três instaladores** no **repo produto**, força **só juntos** — Converge coordena bins que não embute. Compare coluna a coluna: **o que copia** · **como usa**.
citacao: Instalador separado não é fraqueza; autoridade duplicada seria.
glosa: Comece pela sessão 02 (instala e usa); use 01 e 03–04 para papéis; 07 para paths no disco.
papel: Comparador
lentes: instaladores, uso conjunto, fronteiras
limite: Leitura conceitual. Versões pinadas (Task-Spec 3.8 vs candidato 3.10) na sessão 05.
ritmo: accent | Instala e usa | Sessão 02 — tabela harness vs trio.
ritmo: purple | Papéis | Sessões 01 e 03–04 — verbos e autoridade.
ritmo: gold | Paths | Sessão 07 — quatro árvores no disco.
ritmo: green | Fecho | Sessão 08 — checagem.

:::secao fabrica
num: 01
toc: A fábrica
kicker: O mapa geral
cor: purple
titulo: Quatro peças ocupam andares diferentes.
intro: A comparação começa perguntando “qual problema esta peça resolve?”.

:::imagine
cor: purple
cena: Uma fábrica tem escola de treinamento, escritório de planejamento, setor de ordens de serviço e sala de controle. Todos trabalham para a mesma entrega, mas trocar as placas das portas não torna as funções iguais.

:::conceito
fonte: comparacao
p: O harness canônico é a escola e o kit do método. Ele propaga agents, skills, regras, conhecimento e gates para projetos filhos.
p: Seamwise é o escritório de decomposição. Ele encontra costuras, responsáveis e dependências, produzindo um plano revisado.
p: Task-Spec é a ordem de serviço: define escopo, prova, orçamento, autorização e aceite. Converge é a sala de controle que faz as etapas e os motores entrarem na sequência correta.

:::caso
fonte: comparacao
p: As quatro peças usam contratos versionados, intervenção humana e alguma forma de falha fechada. Também usam skills para orientar o chat.
p: Mas a semelhança não apaga o papel. O canônico não emite TaskPlan; Seamwise não sela; Task-Spec não coordena Seamwise; Converge não propaga todo o método do canônico.

:::leve
cor: purple
frase: **Compare pelo verbo principal: propagar, decompor, contratar e coordenar.**

:::secao install-uso
num: 02
toc: Instala e usa
kicker: Como comparar de verdade
cor: accent
titulo: Três portas no trio · uma porta no harness.
intro: Mesma pergunta nas **duas colunas**: o que **grava no disco** e o que **roda no terminal** no dia a dia. O trio só brilha **em conjunto** — o `install.sh` do Converge **não** vende Seamwise nem Task-Spec.

:::imagine
cor: accent
cena: Três fornecedores deixam peças na doca; a montadora liga esteira, revisão e expedição. A **escola** (harness canônico) fica em outro endereço: ela equipa **obras diferentes**, não substitui a linha Converge.

:::conceito
fonte: comparacao
p: **Comparar** não é escolher “o melhor instalador”. É alinhar **destino do repo** (produto vs filho), **artefatos no disco** e **comandos no terminal**. O trio exige **três installs + pins**; o harness exige **um Install Plan** — papéis de Converge/Seamwise/Task-Spec **não** são substituídos por copiar só o canônico.

:::chamada accent | Força conjunta (trio) | Ordem típica no README: **Task-Spec 3.8** → **Seamwise 0.2** → **Converge 0.2** no repo **produto**. Runtime: `export CVG_TASKSPEC_BIN` · `CVG_SEAMWISE_BIN` · `cvg compose` / `cvg tasks` — **coordenação**, não monólito.

:::fluxo
item: hot | gold | 1 | Task-Spec | Install `task-spec/install.sh` · uso: validate, stamp, loop, accept
item: | cyan | 2 | Seamwise | Install uv tool v0.2 · uso: map, review, compile (também via `cvg compose`)
item: | accent | 3 | Converge | Install `converge/install.sh --target repo` · uso: `cvg init`, descida, compose
item: | green | 4 | Juntos | Mesmo repo produto + `CVG_*_BIN` — chat redige, `cvg` sequencia

:::fluxo
item: hot | purple | H1 | Canônico | Repo framework (não é o app) — agents e kernels Python
item: | purple | H2 | Install filho | `./install-harness meu-app` → `.claude/` + `.cursor/` + `.harness/*`
item: | cyan | H3 | Uso filho | `harness-*`, `/to-tasks` · terminal `context_builder`, evidence, `/validar`

:::tabela
cabecalho: Pergunta | Trio (repo produto) | Harness v2 (repo filho)
linha: Quantos instaladores | 3 motores + Converge (skills/CLI) | 1 `/install-harness` (foundation + stack)
linha: O que grava no repo | `.grok/.claude/.agents/skills` · `.cvg/` · `cvg/` workspace | `.cursor/agents` · `tasks/{slug}/` · seeds `.harness/`
linha: Quem conduz | `cvg next` · `cvg lane` · gates `CHECK_*` | SDD por fase · `context_builder render/write`
linha: Decomposição | Seamwise (CLI ou `cvg compose`) | `/to-tasks` · skill to-tasks (sem TaskPlan nativo hoje)
linha: Autoriza build | `taskspec gate --stamp` | evidence-gate + revisor + critérios na task
linha: Quando escolher | Bootcamp · antifraude com `cvg` (guias 01–03) | Método harness em qualquer app (guia 04)

:::par
esquerda: accent | Trio · regra de ouro | Pins | Bins absolutos no shell | Converge **não** copia motores | `dispatch_authorized: false` até stamp
direita: purple | Harness · regra de ouro | Destino | Sempre **app/pipeline**, nunca repos trio | Um Install Plan | Guia 07 evolui descida **nativa** (conceito, não merge de código)

:::codigo
titulo: Resumo · install trio no repo produto
lang: bash
codigo: |
  bash task-spec/install.sh --global --copy
  uv tool install "git+https://github.com/luanmorenommaciel/seamwise.git@v0.2.0"
  export CVG_TASKSPEC_BIN="$(command -v taskspec)"
  export CVG_SEAMWISE_BIN="$(command -v seamwise)"
  bash converge/install.sh --target /abs/meu-produto --copy
  cd /abs/meu-produto && cvg init && cvg setup

:::codigo
titulo: Resumo · install harness no filho
lang: bash
codigo: |
  /path/to/agent-harness-canonico-v2/install-harness /path/to/meu-app

:::chamada gold | Pergunta certa | Não “qual instalador único?” — sim: “preciso da **linha Converge** no produto ou do **kit harness** no meu app?” (ou roadmap 07 para aproximar conceitos).

:::caso
fonte: comparacao
p: **Antifraude:** trio nos HTML **01–03** (`cvg` · compose · stamp). **Harness** no **04** sessão 07 (`/to-tasks` · evidence). Mesma narrativa, **kits diferentes** — não misture condutores no mesmo sprint sem regra.

:::leve
cor: accent
frase: **Três installs pinados = linha; um install-harness = método no filho.**

:::secao ordem
num: 03
toc: Como cada um ordena
kicker: Próximo passo
cor: cyan
titulo: Todos falam de ordem, mas com forças diferentes.
intro: A diferença aparece quando alguém tenta pular.

:::imagine
cor: cyan
cena: Uma escola entrega um cronograma; uma linha industrial usa sensores que travam a esteira. Ambos indicam sequência, mas apenas um impede fisicamente a próxima estação.

:::conceito
fonte: comparacao
p: Converge deriva o próximo pass das evidências e oferece uma porta `PRE=OK` ou `MISSING`. Seamwise deriva o próximo estágio de um snapshot e impede compile sem revisão válida.
p: Task-Spec separa revisão, materialização, selo e execução. O mesh só entra depois do selo. O harness canônico exige handoff anterior quando o context-builder renderiza a fase.
p: O limite do canônico é importante: se ninguém chama o render, o hook de tools não fica armado. Boa parte da ordem também vive nas instruções dos agents.

:::caso
fonte: comparacao
p: Fluxo-events mostra o que aconteceu, mas não bloqueia. Evidence-gate prova critérios de uma task, mas não conduz brainstorm, define e design.
p: No trio, “qual é o próximo comando?” aparece mais diretamente como saída de máquina. No canônico, “qual é a próxima fase?” combina instrução, handoff e uso correto do render.

:::leve
cor: cyan
frase: **Documentar a sequência orienta; derivar a sequência de evidência também bloqueia atalhos.**

:::secao autoridade
num: 04
toc: Autoridade
kicker: Quem pode dizer sim?
cor: gold
titulo: A fronteira decisiva não é capacidade; é autoridade.
intro: Ferramentas podem compreender o mesmo objeto sem possuir a mesma decisão.

:::imagine
cor: gold
cena: Médico, laboratório e plano de saúde leem o mesmo exame. Um produz o resultado, outro interpreta e outro autoriza cobertura. Conhecer o documento não transfere automaticamente a decisão.

:::conceito
fonte: comparacao
p: Seamwise reivindica autoridade sobre costuras, swimlanes, pernas, revisão e linhagem. Task-Spec reivindica validação, materialização, selo, eval e aceite.
p: Converge reivindica sequência, bind e settlement. O harness reivindica instalação do método, fases SDD, prova por task e freios de shell.
p: Essa tabela evita um erro sedutor: usar um recibo de planejamento como autorização de execução, ou uma telemetria como prova de aceite.

:::caso
fonte: comparacao
p: O Converge grava `dispatch_authorized: false` após compor. O Seamwise anuncia `materializes_tasks: false`. O Task-Spec mantém a folha sem selo até um gate explícito.
p: As negativas são parte do desenho. Elas dizem com clareza o que cada peça não pode decidir.

:::leve
cor: gold
frase: **Uma arquitetura confiável publica tanto seus poderes quanto suas recusas.**

:::secao versoes
num: 05
toc: Versões pinadas
kicker: Não misture fotografias
cor: accent
titulo: Task-Spec 3.8 (Converge) ≠ candidato 3.10 (clone local).
intro: Install/uso do trio está na **sessão 02**. Aqui só o alerta de **versão** — pins diferentes = contratos diferentes.

:::imagine
cor: accent
cena: Duas plantas do mesmo prédio, anos diferentes. Sobrepor corredores inventa rotas que nunca existiram juntas.

:::conceito
fonte: comparacao
p: Converge **0.2.0** exige Task-Spec **3.8.x** no install. Clone estudado **3.10.0** traz decomposição nativa — **não** substitua 3.8 na comparação com Converge sem ADR.
p: Seamwise **0.2.0** permanece motor de compose/decompose na linha pinada. Converge continua recusando **autoridade dupla** (motores embutidos).

:::chamada accent | Voltar ao install | Tabela **Instala e usa** · sessão **02** · ordem Task-Spec → Seamwise → Converge.

:::caso
fonte: comparacao
p: Comparar “instalador único” só faz sentido **dentro** de cada kit: harness = um Install Plan; trio = três portas + coordenador.

:::leve
cor: accent
frase: **Versão pinada faz parte da comparação — não troque 3.8 por 3.10 por conveniência.**

:::secao aprofundamento
num: 06
toc: Aprofundamento
kicker: Leitura lenta
cor: silver
titulo: Tabela mental para conversas difíceis.
intro: Use estas linhas quando alguém pedir “só unificar tudo num pacote”.

:::imagine
cor: silver
cena: Quatro especialistas entram numa reunião. Cada um traz um tipo de evidência: currículo, planta, ordem de serviço, cronograma integrado. Unificar os papéis numa pessoa só parece mais rápido — até o primeiro erro caro.

:::conceito
fonte: comparacao
p: Na reunião difícil, **uma pergunta por linha** — **um dono** por resposta. A tabela abaixo substitui o parágrafo corrido; os cards **Na planta** fecham com flags reais do sketch.

:::tabela
cabecalho: Pergunta | Dono | Resposta curta
linha: Quem decompõe? | Seamwise (opt-in 3.10*) | map · plan · review · compile — *versão sessão 05
linha: Quem autoriza execução? | Task-Spec | stamp · selo HMAC na folha
linha: Quem sequencia motores? | Converge | `cvg next` · passes · compose
linha: Quem propaga método? | Harness canônico | `/install-harness` no filho
linha: Prova task no filho harness? | evidence-gate + `/validar` | manifesto + testes por critério
linha: Aceite no Task-Spec? | AcceptanceRecord | supervisor — **objeto ≠** evidence-gate
linha: O que mostra fluxo? | fluxo-events · Cockpit | telemetria — **não** aceite
linha: O que bloqueia shell? | agent-policies | deny/ask — **não** fase SDD

:::chamada silver | Observar · bloquear · aceitar | Três verbos, três kernels no harness; no trio, **prova** e **selo** também não se misturam. Mesma palavra “prova” no café ≠ mesmo recibo no disco.

:::par
esquerda: purple | Pergunta A | Instalador harness | Distribuir método no filho | Install Plan · stack_map · seeds KEEP
direita: accent | Pergunta B | Instaladores trio | Pin de motor no produto | Task-Spec · Seamwise · Converge — **perguntas diferentes**

:::chamada accent | Versões | **3.8.0** (Converge pinado) vs candidato **3.10** — duas fotografias. Detalhe na sessão **05**; não planeje como se 3.10 já fosse a linha Converge.

:::cards
item: gold | Na planta | `dispatch_authorized: false` | Compose admite: folhas existem, despacho ainda não
item: cyan | Na planta | `materializes_tasks: false` | Seamwise recusa compile disfarçado de dispatch
item: purple | Na planta | Canônico sem TaskPlan/HMAC | Outro produto e objetivo — não “falta feature”
item: silver | Escopo | Só estudo | Entender relações — não mandar implementar kernel amanhã

:::caso
fonte: comparacao
p: Pediu “unificar tudo num pacote”? Volte à sessão **02** (install/uso) + tabela acima. Unificar **autoridade** no código (guia 07 roadmap) ≠ colar os três repos num `install.sh` único.

:::leve
cor: silver
frase: **Comparação boa alinha pergunta, autoridade e evidência — na mesma linha.**

:::secao disco
num: 07
toc: No disco · quatro árvores
kicker: Pergunta → path
cor: gold
titulo: Onde cada resposta mora no repositório certo.
intro: Use esta tabela quando a conversa misturar **motores** (trio) com **método** (canônico + filho). Paths relativos à raiz de **cada** clone.

:::imagine
cor: gold
cena: Quatro pastas de arquivo, cada uma com etiqueta de cor. A pergunta certa abre a gaveta certa — não misture selo Task-Spec com evidence-gate do filho.

:::conceito
fonte: comparacao
p: **Uma linha, um dono de path.** “Próximo passo” no Converge ≠ `context_builder render` no filho — objetivos parecidos, árvores diferentes. “Prova” no Task-Spec (accept) ≠ evidence-gate (critério de task SDD).

:::tabela
cabecalho: Pergunta | Converge | Seamwise | Task-Spec | Canônico / filho
linha: Quem sequencia motores? | `bin/cvg`, `skills/evidence-to-next-pass/` | — | — | `fluxo-events` + agents (observação); roadmap `descent_gate`
linha: Quem decompõe? | compose chama motor | `skills/`, CLI compile | `docs/guides/toolkit/decomposition.md` (3.10) | `/to-tasks`, skill `to-tasks` no filho
linha: Quem autoriza execução? | barreira pass 4 · compose | — (sem dispatch) | `taskspec gate --stamp` | roadmap `authorization_gate`; hoje critérios na task
linha: Quem prova entrega? | settlement tier-2 (FULL) | digest / status | accept + supervisor | `evidence_gate`, `/validar`, revisor
linha: Quem propaga método? | — | — | — | `install-harness`, `stack_map.json` → `.claude/` no filho
linha: Quem freia shell? | — | — | — | `config/agent_policies/` + hooks

:::caso
fonte: comparacao
p: **Fio único:** `iniciativa-antifraude-tempo-real` — sessão **1** (passes Converge + compose), **2** (TaskPlan SL-ING…SL-AUD), **3** (folha `T-DAPI-003`). Compare a mesma pergunta “quem autoriza API?”: Converge só materializa; Task-Spec carimba; harness filho (sessão 4) usaria evidence + roadmap authorization_gate.
p: Detalhe por peça: guias **01–03** (estudo de caso + Na planta) e **04** (kernels + SDD sim). Master class [01-orquestracao](../../harness-master-class/html/01-orquestracao.html) para fase a fase só no harness.

:::chamada cyan | Grok na matriz | **Grok Build** = host chat do **trio** (`.grok/skills/`). **Cursor + install-harness** = coluna **harness** — sem `.grok/` automático. Detalhe: guia **04** sessão 07.

:::par
esquerda: accent | Coluna trio | Grok Build + repo produto | Chat + `.grok/skills/` | Terminal `cvg` · compose · stamp · loop
direita: cyan | Coluna harness | Cursor + filho | `@harness-*` · `/to-tasks` | `context_builder` · evidence · `/validar`

:::leve
cor: gold
frase: **Compare autoridades — não copie paths de um repo para outro.**

:::secao revisao
num: 08
toc: Revisão
kicker: O mapa completo
cor: green
ritmo: fecho
titulo: Quatro frases bastam para reconstruir a relação.
intro: Use este quadro como teste de compreensão.

:::cards
item: purple | Harness v2 | Propaga o método | Equipa projetos filhos com catálogo e gates.
item: cyan | Seamwise | Decompõe | Encontra costuras e entrega um TaskPlan revisado.
item: gold | Task-Spec | Contrata | Sela uma unidade, controla execução e registra aceite.
item: green | Converge | Coordena | Sequencia motores e preserva as fronteiras.

:::checagem
item: Consigo comparar o que cada lado instala e como usa?
resp: **Trio:** 3 bins + `install.sh` Converge no **produto** · terminal **`cvg`**. **Harness:** 1 **`/install-harness`** no **filho** · agents + **`python -m config.*`** + **`/validar`**. Tabela sessão **02**.
item: Por que o trio tem três instaladores e ainda assim “funciona junto”?
resp: Converge **só coordena** — `CVG_*_BIN` apontam motores **já** instalados · compose/stamp/loop **encadeiam** papéis sem embutir código alheio.
item: Consigo dizer o verbo principal de cada peça?
resp: **Converge** sequencia · **Seamwise** decompõe/revisa plano · **Task-Spec** contrata/sela/aceita · **Harness v2** **instala** método e gates no filho.
item: Consigo diferenciar um handoff, um TaskPlan e uma task selada?
resp: **Handoff** = contexto de fase SDD (`HANDOFF.md`). **TaskPlan** = topologia reviewada (Seamwise). **Task selada** = revisão autorizada (`signed_off` / stamp) pronta para execução.
item: Consigo explicar por que telemetria não é aceite?
resp: **`agent_enter`** ou timeline não prova critério de aceite nem autorização. Aceite exige **recibo** (evidence-gate, AcceptanceRecord, revisor) — não narrativa nem painel.
item: Consigo explicar por que 3.8.0 e 3.10.0 não podem ser tratados como a mesma release?
resp: Converge **pina 3.8.x**; clone 3.10 é **candidato** com decomposição nativa diferente. Mesmo nome “Task-Spec” com **pins distintos** = contratos e comportamentos **não intercambiáveis**.
chamada: green | Em uma frase | O trio é uma linha de produção com autoridades executáveis; o canônico é **o método que equipa projetos**.

:::leve
cor: green
frase: **Relações ficam simples quando cada “sim” tem um único dono.**
