---
formato: guia
titulo: Seamwise — dividir pelas costuras
descricao: Guia conceitual sobre decomposição, revisão e relação do Seamwise com as demais peças.
idioma: pt-BR
dia: Sessão 2 de 6
papel: Decompositor
rodape: Sessão 2 · Seamwise
fechamento: Uma boa divisão acompanha responsabilidades reais em vez de fabricar pedaços convenientes.
fontes: Sketch comparativo do harness canônico v2, leitura de 16 de outubro de 2026.
perfil: leitura-dark-factory
fonte: seamwise | estudo | ../02-seamwise.md
---

:::hero
tag: Guia de leitura · Sessão 2
eyebrow: Conceito e relações
titulo: Seamwise encontra
destaque: onde o trabalho se separa.
lede: Antes de criar tasks, ele pergunta onde estão as **costuras reais de responsabilidade** do sistema.
citacao: Seamwise decompõe. Task-Spec contrata. Converge coordena.
glosa: Três verbos, três autoridades — continua **iniciativa-antifraude-tempo-real** (sessão 1).
papel: Decompositor
lentes: costuras, dependências e revisão
limite: Leitura conceitual. Sem tutorial e sem implementação.

:::secao costura
num: 01
toc: A costura
kicker: O modelo mental
cor: purple
titulo: Reformar bem começa pelas divisões reais da casa.
intro: Cortar trabalho por conveniência pode esconder dependências e donos.

:::imagine
cor: purple
cena: Uma reforma atravessa cozinha, hidráulica e elétrica. Dividir tudo em “quebrar”, “comprar” e “pintar” parece simples, mas mistura especialistas. Dividir pelas instalações e responsabilidades mostra quem depende de quem.

:::conceito
fonte: seamwise
p: O Seamwise é um compilador de decomposição. Ele recebe uma iniciativa aprovada e procura suas costuras: fronteiras onde responsabilidade, sistema ou capacidade mudam.
p: Para cada costura, ele identifica uma swimlane dona. “Swimlane” é uma faixa de responsabilidade: um grupo coerente de trabalho sob um mesmo dono. Dentro dela surgem pernas menores, observáveis e ordenáveis.
p: O objetivo não é criar o maior número possível de tasks. É representar a topologia real do trabalho: onde ele pode avançar em paralelo, onde precisa esperar e onde uma mudança toca outro domínio.

:::caso
fonte: seamwise
p: A pergunta central do produto é direta: “como fatiar esta iniciativa nas costuras reais do sistema?”. O resultado é um `TaskPlan` revisado e uma linhagem que liga cada unidade à intenção, à costura e ao plano de origem.
p: Essa linhagem permite entender de onde uma unidade veio. Ela evita que uma lista de tasks pareça independente quando, na verdade, nasceu de decisões e dependências anteriores.

:::leve
cor: purple
frase: **Seamwise não corta o trabalho em pedaços iguais; ele segue as fronteiras de responsabilidade.**

:::secao escada
num: 02
toc: A escada
kicker: Um estágio de cada vez
cor: cyan
titulo: Mapear vem antes de planejar; revisar vem antes de compilar.
intro: A ordem protege o significado do plano.

:::imagine
cor: cyan
cena: Um engenheiro primeiro levanta a planta existente, depois desenha a reforma, apresenta o desenho ao responsável e só então emite o conjunto final. Imprimir antes da revisão congelaria um erro com aparência oficial.

:::conceito
fonte: seamwise
p: A jornada estudada segue `init → map → plan → review → compile`. Inicializar prepara o workspace. Mapear encontra costuras. Planejar organiza a entrega. Revisar registra uma decisão humana explícita. Compilar projeta o resultado portátil.
p: O comando `seamwise next` deriva a próxima ação do estado existente. Ele não adivinha pela conversa. A função de estado observa o snapshot e aponta o primeiro estágio ainda incompleto.
p: `prepare` ajuda a avançar transformações autorizadas, mas para na primeira fronteira. Ele não aceita nem compila por conta própria. Essa pausa deliberada impede que automação seja confundida com aprovação.

:::caso
fonte: seamwise
p: Se a receita de origem muda, o Seamwise sinaliza `SOURCE_CHANGED` em vez de sobrescrever silenciosamente um plano já revisado. A nova origem pede um novo percurso.
p: Os códigos de saída diferenciam falta de decisão, contrato inválido, conflito de integridade e ambiente ausente. Assim, “não avançou” deixa de ser uma mensagem vaga.

:::leve
cor: cyan
frase: **A escada não é burocracia: cada degrau responde uma pergunta que o próximo pressupõe resolvida.**

:::secao digest
num: 03
toc: Revisão e digest
kicker: Aceite preso ao conteúdo
cor: gold
titulo: Revisar uma versão não aprova todas as versões futuras.
intro: O aceite vale para o plano exato que a pessoa examinou.

:::imagine
cor: gold
cena: Você assina a planta de uma casa. Depois alguém move uma parede. A assinatura antiga continua no papel, mas não deveria autorizar o desenho novo. A aparência é parecida; o conteúdo aprovado não é.

:::conceito
fonte: seamwise
p: Um digest é uma impressão digital do conteúdo. O recibo de revisão fica preso ao digest exato do plano. Se o plano muda, o recibo se torna obsoleto.
p: O compile chama uma verificação antes de produzir os arquivos finais. Plano ausente, plano ainda não pronto ou revisão ausente bloqueiam a passagem. `review` sem aceite explícito também não grava aprovação.
p: Esse desenho separa “o arquivo existe” de “uma pessoa aceitou esta versão”. É uma relação importante em todo o trio: presença, validade e autorização são fatos diferentes.

:::caso
fonte: seamwise
p: O compile escreve `task-plan.json` e `task-plan-lineage.json` de forma transacional, com lock. Repetir a operação com as mesmas entradas produz os mesmos bytes.
p: O status reconstrói o que deveria existir a partir das entradas revisadas. Artefato alterado, parcial, extra ou antigo falha fechado. Não basta o nome do arquivo estar no lugar.

:::leve
cor: gold
frase: **A revisão acompanha o conteúdo; mudou o plano, mudou o que precisa ser aceito.**

:::secao limite
num: 04
toc: O limite
kicker: Decompor não é despachar
cor: accent
titulo: Um bom plano ainda não é uma ordem de execução.
intro: O Seamwise termina justamente onde outra autoridade começa.

:::imagine
cor: accent
cena: O arquiteto entrega uma planta revisada. Isso não dá automaticamente ao empreiteiro permissão para entrar no imóvel. O desenho e a autorização da obra se relacionam, mas não são a mesma decisão.

:::conceito
fonte: seamwise
p: O Seamwise declara duas negativas importantes: não materializa tasks e não tem autoridade de despacho. Ele produz um plano portátil; não escreve o contrato final de execução.
p: Também não executa trabalho nem aceita entrega. O Task-Spec valida e contrata as unidades. O Converge coordena a passagem entre motores. O humano aceita a topologia.
p: Na versão 0.2.0, funções antigas que aproximavam o Seamwise da materialização foram removidas. A orientação é instalar o Task-Spec separadamente e não restaurar um gate local.

:::caso
fonte: seamwise
p: A interoperabilidade pode ser conferida entregando o manifesto do Seamwise ao Task-Spec. Mesmo nesse encontro, validar continua sendo autoridade do Task-Spec.
p: Existe uma intenção futura de possível aposentadoria do Seamwise em um patch não aplicado do outro repositório. O estudo não trata intenção como realidade: a versão lida continua viva e dona da decomposição.

:::leve
cor: accent
frase: **O Seamwise entrega o mapa do trabalho; não entrega a chave para executá-lo.**

:::secao aprofundamento
num: 05
toc: Aprofundamento
kicker: Leitura lenta
cor: silver
titulo: Por que “cortar em tasks” cedo demais engana.
intro: Task pequena demais ou no lugar errado esconde dependência e dono.

:::imagine
cor: silver
cena: Alguém lista dez tarefas genéricas: “criar API”, “ajustar banco”, “atualizar front”. Parece organizado. Mas ninguém sabe qual costura do sistema cada item toca, quem aprova o desenho, nem o que precisa terminar antes.

:::conceito
fonte: seamwise
p: O Seamwise atrasa a forma final de task de propósito. Primeiro ele pergunta **onde o sistema se parte em responsabilidades**. Só depois projeta unidades menores ligadas a essas partes.
p: Swimlane não é “equipe bonita no slide”. É um dono coerente de um pedaço de entrega. Perna é um degrau observável dentro dessa faixa. Dependência entre pernas vira ordem explícita, não suposição no stand-up.
p: A revisão humana no meio não é cerimônia. É o momento em que alguém diz: “sim, esta topologia reflete o sistema que temos”. Sem isso, o compile produziria um JSON bonito, mas semanticamente frágil.
p: `status` que reconstrói projeções protege contra “arquivo no lugar certo com conteúdo errado”. Integridade não é só presença de arquivo; é correspondência entre o revisado e o que está no disco.
p: Skills de chat associadas ao Seamwise **propõem**; não **revisam**. Essa frase pequena evita que o modelo se trate como aprovador.

:::caso
fonte: seamwise
p: Se a receita muda, o token `SOURCE_CHANGED` impede que um plano antigo continue valendo como se nada tivesse acontecido. Em projetos reais, requisitos mudam o tempo todo; o mecanismo evita autorização fantasma.
p: Códigos de saída diferentes (falta decisão, contrato inválido, conflito) ajudam quem opera a resposta certa: pedir revisão, corrigir entrada ou parar por integridade — em vez de “tentar de novo no chat”.
p: Quando o Converge chama o Seamwise de fora, a interoperabilidade fica explícita: decomposição é um serviço com contrato, não um bloco interno opaco.
p: A nota sobre patch de aposentadoria no outro repositório serve de alerta: **intenção futura no código não muda o papel vigente** que você estuda hoje.

:::leve
cor: silver
frase: **Boa decomposição descreve o sistema; má decomposição descreve apenas uma lista de desejos.**

:::secao estudo-caso
num: 06
toc: Estudo de caso · Seamwise
kicker: Antifraude · decomposição
cor: accent
titulo: Passo a passo Seamwise — recipe até TaskPlan.
intro: **Entrada:** passes 1–4 do Converge já gravaram spec/ADRs/swimlane sketches + `CHECK_CONSENSUS=OK`. Seamwise roda **dentro** de `cvg compose prepare` ou **standalone** no mesmo repo. **Não** despacha código.

:::imagine
cor: accent
cena: Quatro squads olham o mesmo desenho. O Seamwise desenha faixas na mesa: ingestão, features, API, auditoria. Dentro de cada faixa, pernas numeradas com dependência explícita — não dez bullets genéricos “fazer API”.

:::conceito
fonte: seamwise
p: **Pipeline CLI (README 0.2.0):** `seamwise init` → **`map --source recipe.yaml`** → **`plan`** → **`review --accept --reviewer … --reason …`** (humano **fora** do chat) → **`compile`** → **`status`**. Token típico: `STATUS=READY`, `dispatch_authorized: false` no JSON.
p: **Via Converge (fábrica integrada):** `cvg compose prepare --source recipes/antifraude-tempo-real.yaml` chama Seamwise e para em **`COMPOSE=NEEDS_REVIEW`**. Dono: **`cvg compose review`**. **`compose preview`** = compile + validação Task-Spec plan. **`materialize`** = folhas markdown — sessão 3.
p: **Quatro swimlanes:** SL-ING, SL-FEAT, SL-DAPI, SL-AUD — pernas com **`depends_on`** (API só depois de feature online + tópico Kafka).

:::tabela
cabecalho: Swimlane | Dono | Pernas (ordem) | Folha Task-Spec (exemplo)
linha: SL-ING | squad-ingestão | tópico → schema → produtor canário | `T-ING-001-kafka-topic-auth-decision-events`
linha: SL-FEAT | squad-features | job Flink → store online → contrato leitura | `T-FEAT-002-flink-velocity-window`
linha: SL-DAPI | squad-plataforma | proto → handler gRPC → SLO p95 | `T-DAPI-003-expor-grpc-score-decision`
linha: SL-AUD | squad-compliance | store append-only → export auditoria | `T-AUD-004-audit-append-only-store`

:::codigo
titulo: Trecho · TaskPlan/v1 (JSON ilustrativo — 1 swimlane expandida)
lang: json
codigo: |
  {
    "schema": "TaskPlan/v1",
    "initiative": "iniciativa-antifraude-tempo-real",
    "digest_sha256": "a1b2c3…",
    "swimlanes": [
      {
        "id": "SL-DAPI",
        "owner": "squad-plataforma",
        "legs": [
          {"id": "L1", "title": "Protobuf ScoreDecision + breaking change policy"},
          {"id": "L2", "title": "Handler gRPC + mTLS + deadline 180ms"},
          {"id": "L3", "title": "Client feature store + fallback regra estática"},
          {"id": "L4", "title": "k6 local p95<200ms com fixture PII mascarada"}
        ],
        "depends_on": ["SL-FEAT:L3", "SL-ING:L2"]
      }
    ]
  }

:::codigo
titulo: A · Standalone no repo antifraude (espelha o compose)
lang: bash
codigo: |
  cd repo-antifraude-tempo-real
  seamwise init
  seamwise map --source recipes/antifraude-tempo-real.yaml
  seamwise plan
  seamwise review --accept --reviewer "Maria Platform" \
    --reason "Quatro costuras; p95 200ms; PII só mascarado na UI"
  seamwise compile
  seamwise status
  # task_plan: true · dispatch_authorized: false · task_specs: 0

:::codigo
titulo: B · Mesmo plano via Converge (coordenador chama os bins)
lang: bash
codigo: |
  cvg compose prepare --source recipes/antifraude-tempo-real.yaml
  cvg compose review --reviewer "Maria Platform" --reason "Digest alinhado ao review Seamwise"
  cvg compose preview
  cvg compose status

:::codigo
titulo: C · Trecho recipe (YAML ilustrativo — entrada do map)
lang: yaml
codigo: |
  initiative: iniciativa-antifraude-tempo-real
  source_docs:
    - cvg/docs/tech-spec-antifraude-tempo-real.md
    - cvg/docs/adrs/004-stream-ingest-vs-batch.md
  seams:
    - id: SL-ING
      owner: squad-ingestao
      scope: "Kafka → auth.decision.events"
    - id: SL-FEAT
      owner: squad-features
      scope: "Flink velocity + online feature store"
    - id: SL-DAPI
      owner: squad-plataforma
      scope: "gRPC ScoreDecision mTLS p95 200ms"
    - id: SL-AUD
      owner: squad-compliance
      scope: "Audit append-only LGPD"

:::caso
fonte: seamwise
p: Bootcamp **dia5**: decomposição Seamwise usa **ADRs** já no disco — sem paper, o modelo inventa raia. Se o tech-spec mudar após review → **`SOURCE_CHANGED`** no `seamwise status`.
p: **Sessão 3:** `compose materialize` / Task-Spec transforma pernas em folhas `T-*` com evals.

:::painel
kicker: Grok Build · Seamwise na prática
cor: cyan
p: **Skills Seamwise no chat:** o install do **Seamwise** projeta skills (`seamwise`, `to-seam-map`, `to-delivery-plan`, …) para hosts compatíveis — o chat **propõe** mapas e planos. **Compile e review** são **CLI** (`seamwise review --accept`, `seamwise compile`, `seamwise status`). Grok **não** “vira outro bot” por swimlane; você **ou** o Grok rodam os bins.
p: **Caminho usual com Grok após sessão 1:** no chat peça “prepare compose antifraude”; no terminal (Grok executa se tiver shell): `cvg compose prepare --source recipes/antifraude-tempo-real.yaml` → pare em **NEEDS_REVIEW**. **Você** assina no terminal: `cvg compose review --reviewer …`. Grok pode redigir o `reason`, mas **review gravado = decisão humana registrada**, não mensagem de chat.
p: **Chat vs terminal (compose):** chat = ajustar recipe, explicar SL-ING…AUD; terminal = `prepare` / `preview` / `materialize` / tokens `COMPOSE=*`.

:::codigo
titulo: Grok · mensagem + resposta esperada (antifraude)
lang: transcript
codigo: |
  ══ CHAT (você → Grok) ════════════════════════════════════════════════
  “CHECK_CONSENSUS já está OK. Rode cvg compose prepare com
   recipes/antifraude-tempo-real.yaml. Mostre o token COMPOSE. Pare
   antes de review — eu assino a topologia.”

  ══ TERMINAL (Grok ou você) ═════════════════════════════════════════
  $ cvg compose prepare --source recipes/antifraude-tempo-real.yaml
  COMPOSE=NEEDS_REVIEW
  $ cvg compose review --reviewer "Maria Platform" \
      --reason "Quatro costuras SL-ING FEAT DAPI AUD aceitas"
  $ cvg compose preview && cvg compose materialize

:::leve
cor: accent
frase: **Seamwise = map → plan → review humano → compile; Grok redige, terminal compose grava TaskPlan e folhas.**

:::secao disco
num: 07
toc: Na planta (repo Seamwise)
kicker: Onde mora cada peça
cor: gold
titulo: Mapa no repositório Seamwise 0.2.0.
intro: Paths relativos à **raiz do clone Seamwise**. O chat **propõe** via skills; revisão e compile são **CLI**.

:::imagine
cor: gold
cena: A cozinha tem mesa de preparo (chat) e forno com termômetro (CLI). Só o forno registra a receita aprovada.

:::conceito
fonte: seamwise
p: **Na planta:** cinco skills em `skills/` **propõem** mapas e planos; o binário e o runbook de digest **revisam e gravam**. Confundir os dois é o erro clássico que esta seção evita.

:::tabela
cabecalho: Papel | Path típico | Nota
linha: CLI | `bin/seamwise` (ou entry documentado no README) | Saídas com códigos distintos (decisão, contrato, conflito)
linha: Skills de chat | `skills/` | `seamwise`, `to-seam-map`, `to-task-graph`, `to-delivery-plan`, `to-task-specs`
linha: TaskPlan / compile | schemas e comandos no README | `status` reconstrói projeções — integridade ≠ arquivo presente
linha: Revisão humana | fluxo digest no runbook | Aceite amarra à versão exata do plano

:::codigo
titulo: Exemplo · mental model (sem colar chat como revisão)
lang: transcript
codigo: |
  ┌─ Agente (skill to-delivery-plan) ── propõe swimlanes/pernas
  └─ Humano revisa digest ── só então compile grava TaskPlan/v1
  └─ Converge compose lê o plano — ainda sem dispatch_authority

:::caso
fonte: seamwise
p: Procurar “task graph” só no histórico do chat ignora `SOURCE_CHANGED` e o `status` de integridade. Os paths úteis estão na tabela — o README do clone lista o comando exato de compile.

:::leve
cor: gold
frase: **Plano bonito no chat ≠ TaskPlan revisado no disco.**

:::secao revisao
num: 08
toc: Revisão
kicker: O mapa mental
cor: green
ritmo: fecho
titulo: Entenda o Seamwise por seus limites.
intro: Saber onde ele para é tão importante quanto saber o que produz.

:::cards
item: purple | Entrada | Iniciativa aprovada | Algo amplo demais para virar diretamente uma task segura.
item: cyan | Método | Costuras e swimlanes | O trabalho acompanha donos, fronteiras e dependências reais.
item: gold | Garantia | Revisão por digest | O aceite vale para a versão exata do plano.
item: green | Saída | TaskPlan e linhagem | Um plano portátil, ainda sem autorização de execução.

:::checagem
item: Grok pode “assinar” o TaskPlan sozinho no chat?
resp: **Não substitui** `seamwise review --accept` ou **`cvg compose review`** — review é **recibo no disco**; chat só ajuda a redigir `--reason`.
item: Por que SL-DAPI depende de SL-FEAT e SL-ING no antifraude?
resp: Handler gRPC **precisa** de feature online (L3 FEAT) e tópico/evento estável (L2 ING) — dependência no TaskPlan evita API “verde” com backend fictício.
item: O que muda se o tech-spec mudar depois do digest `a1b2c3…`?
resp: **`SOURCE_CHANGED`** — status invalida projeções; Converge **não** trata o plano v3 como autorizado até **novo** review/compile.
item: Consigo explicar “costura” sem recorrer a código?
resp: **Costura** = fronteira de responsabilidade **com evidência** no sistema (módulo, domínio, API). Não é pasta de código nem nome de squad — é **onde o desenho naturalmente parte**.
item: Consigo dizer por que mapear, planejar, revisar e compilar são etapas diferentes?
resp: **`init→map→plan→review→compile`**: cada passo produz artefato distinto; **review** grava decisão humana; **compile** projeta TaskPlan **só depois** do review — pular etapa quebra linhagem.
item: Consigo explicar por que mudar o plano invalida a revisão anterior?
resp: O review amarra ao **digest** do plano atual. Plano alterado = digest novo = **review de novo** — senão o recibo mente sobre o que foi aceito.
item: Consigo dizer por que um TaskPlan não é uma task autorizada?
resp: Seamwise **não** materializa Task-Spec markdown nem despacha. TaskPlan revisado diz **como fatiar**; **selo e execução** são só Task-Spec (ou equivalente downstream).
chamada: green | Em uma frase | Seamwise transforma uma iniciativa em **topologia revisada de trabalho**, sem materializar nem despachar.

:::leve
cor: green
frase: **Decompor bem é revelar relações; autorizar é outra conversa.**
