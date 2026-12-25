---
formato: guia
titulo: Internals do trio — simulação de pipeline
descricao: Internals do trio no disco; simulação medallion DE; espelho antifraude (guias 01–03); linha do tempo beat a beat no terminal.
idioma: pt-BR
dia: Sessão 8 de 8
papel: Leitor avançado
rodape: Sessão 8 · Internals e simulação
fechamento: Coordenação, costura e contrato só fazem sentido quando você consegue apontar o arquivo, o token e quem autorizou.
fontes: Sketch comparativo, roteiros 01–03, caso antifraude, leitura de outubro de 2026.
perfil: leitura-dark-factory
fonte: converge | estudo | ../01-converge.md
fonte: seamwise | estudo | ../02-seamwise.md
fonte: taskspec | estudo | ../03-task-spec.md
fonte: simulacao | estudo | _caso-estudo-antifraude.md
---

:::hero
tag: Guia de leitura · Sessão 8
eyebrow: Internals + simulação
titulo: O trio no disco
destaque: e um lakehouse real no papel.
lede: Para quem já leu as sessões 1–3: **onde** cada decisão mora, **qual comando** a materializa e **como** os três motores se encaixam. Aprofundamos o **medallion pagamentos global** e, nas seções **10–11**, espelhamos o **antifraude tempo real** (guias 01–03) — mesma mecânica, domínio diferente — com **relógio beat a beat** no terminal.
citacao: Chat redige. Terminal arbitra. Disco prova.
glosa: **Medallion** e **antifraude** · lane **FULL** nos dois · seções **10–11** = espelho + um dia no terminal.
papel: Leitor avançado
lentes: paths, CHECK_*, compose, stamp, loop
limite: Simulação narrativa — não substitui clone local de Converge/Seamwise/Task-Spec.
ritmo: purple | Mapa | Três autoridades, uma árvore cvg
ritmo: cyan | Motores | Converge, Seamwise, Task-Spec por dentro
ritmo: gold | Obra | Caso DE e passes 0–4
ritmo: green | Fábrica | Compose, selo, loop, aceite
ritmo: silver | Disco | Trechos de arquivo e transcript
ritmo: gold | Espelho | Antifraude lado a lado com medallion
ritmo: accent | Relógio | Um dia inteiro no terminal

:::secao mapa
num: 01
toc: Mapa mental
kicker: Três bins, um workspace
cor: purple
titulo: Ninguém “faz tudo” — cada um deixa recibo.
intro: Antes de abrir pastas, fixe quem responde por qual pergunta.

:::imagine
cor: purple
cena: Três inspetores num canteiro: um confere se a obra segue a sequência aprovada (Converge), outro se as frentes respeitam as divisões da planta (Seamwise), outro se cada ordem de serviço está lacrada antes do martelo (Task-Spec). Nenhum substitui o pedreiro — o agente de código continua escrevendo Spark, dbt e YAML.

:::conceito
fonte: converge
p: **Converge** responde: “qual pass vem agora?”, “a evidência do pass anterior existe?”, “a barreira humana fechou?”. Ele chama bins externos via `CVG_SEAMWISE_BIN` e `CVG_TASKSPEC_BIN` — **não** importa o código deles.
p: **Seamwise** responde: “quais costuras existem nesta iniciativa?”, “o plano foi **revisado** antes de virar folhas?”. No fluxo integrado, `cvg compose prepare|review|preview|materialize` delega ao Seamwise mantendo o workspace sob `cvg/`.
p: **Task-Spec** responde: “esta folha está **validada**?”, “está **selada**?”, “pode entrar no loop?”, “quem **aceita** depois dos evals?”. `cvg tasks gate --stamp` e `cvg tasks accept` são a face Converge do contrato.
p: A confusão clássica é tratar “eval verde” como “pode mergear”. No trio, eval alimenta **aceite**; selo alimenta **execução**. Converge só deixa a máquina assumir passes 5–8 depois de `CHECK_CONSENSUS` no pass 4.

:::caso
fonte: simulacao
p: No caso **medallion pagamentos global**, a intenção mistura **streaming** (Kafka de autorizações), **CDC** (contas legadas), **arquivos parceiros** (S3), **governança UC** (máscara PII, lineage), **quarentena SDP** e **SLA de frescor** — blast radius alto, dados sensíveis, API interna de feature store. O classificador **`cvg lane`** empurra **FULL** (passes 0→8); FAST fica fora de questão.
p: Swimlanes típicas no plano: **SL-ING** (landing e contratos bronze), **SL-STREAM** (Structured Streaming + checkpoints), **SL-MEDALLION** (silver/gold e SCD2), **SL-DQ** (expectations, quarentena, alertas), **SL-AUD-UC** (tags, grants, audit trail). Seamwise amarra cada perna à costura; Task-Spec vira uma folha `T-*` por unidade observável.

:::leve
cor: purple
frase: **Três autoridades, uma árvore `cvg/` — coordenação sem colar implementação no Converge.**

:::secao disco
num: 02
toc: Árvore no disco
kicker: Onde olhar primeiro
cor: cyan
titulo: `.cvg/` é cerca; `cvg/` é obra.
intro: Depois de `cvg init`, a memória da fábrica fica versionável no git do produto.

:::imagine
cor: cyan
cena: Você clona `repo-lakehouse-pagamentos-global/` e vê duas raízes relacionadas: configuração mínima em `.cvg/` e o workspace narrativo em `cvg/`. O chat pode sumir; o commit no `cvg/docs/` permanece.

:::conceito
fonte: converge
p: **`.cvg/`** — metadados do kit Converge no repo (versão, hooks locais, apontadores). Não confundir com a pasta de trabalho principal.
p: **`cvg/docs/`** — BRD, tech-spec, ADRs, notas de consenso. Passes 0–2 materializam aqui; gates leem presença e forma.
p: **`cvg/swimlanes/`** — sketches e planos por faixa (SL-ING, SL-STREAM…). Pass 3 exige `CHECK_PLAN=OK` antes da barreira.
p: **`cvg/tasks/`** — folhas Task-Spec após **materialize**: existem **sem** selo até `gate --stamp`. Nomes como `T-ING-001.md`, `T-DQ-004.md`.
p: **`cvg/compose/`** (ou recibos equivalentes no bootcamp) — snapshots de compose, `dispatch_authorized: false` até o selo na folha certa.

:::caso
fonte: simulacao
p: Tabela mental path → papel (simulação medallion):

:::tabela
cabecalho: Path | Pass / fase | Papel
cor: cyan
linha: cvg/docs/BRD-medallion-pagamentos.md | Pass 0 opcional · intenção de negócio
linha: cvg/docs/tech-spec-medallion-v1.md | Pass 1 · requisitos verificáveis
linha: cvg/docs/adr/ADR-003-uc-vs-hive-legacy.md | Pass 2 · decisão irreversível registrada
linha: cvg/swimlanes/SL-ING/plan.md | Pass 3 · costura ingestão batch+landing
linha: cvg/swimlanes/SL-STREAM/plan.md | Pass 3 · costura streaming e checkpoints
linha: cvg/tasks/T-ING-001.md | Pós-compose · contrato bronze S3 parceiros
linha: cvg/tasks/T-STREAM-002.md | Pós-compose · job Structured Streaming auth
linha: cvg/tasks/T-DQ-003.md | Pós-compose · quarentena SDP + métricas
linha: cvg/recibos/compose-preview.json | Compose · dispatch_authorized false

:::codigo
codigo: |
  cvg/
  ├── docs/
  │   ├── BRD-medallion-pagamentos.md
  │   ├── tech-spec-medallion-v1.md
  │   └── adr/ADR-003-uc-vs-hive-legacy.md
  ├── swimlanes/
  │   ├── SL-ING/plan.md
  │   ├── SL-STREAM/plan.md
  │   ├── SL-MEDALLION/plan.md
  │   ├── SL-DQ/plan.md
  │   └── SL-AUD-UC/plan.md
  ├── tasks/
  │   ├── T-ING-001.md
  │   ├── T-STREAM-002.md
  │   ├── T-MED-003.md
  │   └── T-DQ-004.md
  └── recibos/compose-preview.json

:::leve
cor: cyan
frase: **Se não está em `cvg/` (ou no código do produto), não entrou na prova do pass.**

:::secao converge-in
num: 03
toc: Converge por dentro
kicker: Tokens e condutor
cor: gold
titulo: `cvg next` não adivinha — lê evidência.
intro: O condutor deriva o pass seguinte; `pre` só confirma artefato; gates emitem `CHECK_*`.

:::imagine
cor: gold
cena: Cada posto da descida FULL exige um carimbo diferente. Você não pula do mapa para o martelo: `CHECK_TECH_SPEC`, `CHECK_ADR`, `CHECK_PLAN`, `CHECK_CONSENSUS` aparecem em ordem lógica, não porque o modelo “prometeu” no chat.

:::conceito
fonte: converge
p: **`cvg lane "<texto>"`** — roteador **determinístico** (script `cvg-classify-lane.py`). Mesma intenção → mesma lane. Para medallion global: termos como migração, PII, irreversível, multi-região → **FULL**.
p: **`cvg next --lane FULL`** — avança um pass de cada vez conforme estado no disco. **`cvg next pre N --lane FULL`** — “o artefato do pass N existe?” (`PASS_PRE=OK` ou `MISSING`). Presença **não** é veredito de qualidade.
p: **Pass 4** — `cvg review --adversary codex,kimi` + `cvg review --check` → `CHECK_CONSENSUS=OK`. Último ok humano antes de compose e loop.
p: **ROUTES but never WAIVES** — lane menor não elimina gate; só encurta **quais passes** entram. Medallion complexo usa todos.

:::caso
fonte: simulacao
p: Transcript **simulado** — dia 1, terminal após chat que redigiu o BRD:

:::codigo
codigo: |
  $ cd repo-lakehouse-pagamentos-global
  $ cvg lane "Medallion pagamentos global: Kafka auth, CDC Oracle, S3 parceiros, UC, quarentena SDP, LGPD"
  LANE=FULL reason=blast_radius,sensitive_data,migration_surface
  $ cvg next pre 1 --lane FULL
  PASS_PRE=OK artifact=cvg/docs/tech-spec-medallion-v1.md
  $ cvg intent
  CHECK_TECH_SPEC=PASS
  $ cvg next pre 4 --lane FULL
  PASS_PRE=OK artifact=cvg/docs/consensus-pass4.md
  $ cvg review --check
  CHECK_CONSENSUS=OK

:::leve
cor: gold
frase: **Converge fecha passes com `CHECK_*` — conversa longa no chat não substitui o gate.**

:::secao seamwise-in
num: 04
toc: Seamwise por dentro
kicker: Compose e costura
cor: green
titulo: Materializar não é revisar nem selar.
intro: A escada Seamwise protege significado antes de nascerem folhas Task-Spec.

:::imagine
cor: green
cena: O arquiteto de dados desenha cinco faixas paralelas (ingestão, stream, medallion, DQ, auditoria UC). Só depois que o dono assina o plano por faixa é que cada faixa vira dezenas de ordens de serviço numeradas — ainda lacradas.

:::conceito
fonte: seamwise
p: Pipeline nativo Seamwise: **`init → map → plan → review → compile`**. Estado deriva de snapshot — `seamwise next` aponta o primeiro degrau incompleto.
p: No Converge integrado: **`cvg compose prepare`** levanta receita a partir da iniciativa aprovada; **`review`** registra decisão humana (`NEEDS_REVIEW` para até alguém gravar ok); **`preview`** mostra folhas **sem** autorizar execução; **`materialize`** escreve `cvg/tasks/T-*.md`.
p: **`SOURCE_CHANGED`** — se o tech-spec ou plano mudou depois do review, o Seamwise **não** sobrescreve silenciosamente. Novo review ou novo ciclo compose.
p: Cada folha carrega **linhagem**: de qual swimlane, qual perna, qual trecho do plano. Isso evita task “órfã” sem rastreio até ADR e requisito.

:::caso
fonte: simulacao
p: Simulação compose (medallion) — ordem **obrigatória**:

:::fluxo
item: hot | green | 1 | prepare | Receita lê plans SL-ING até SL-AUD-UC
item: | gold | 2 | review | Humano corrige dependência STREAM para ING
item: | cyan | 3 | preview | 14 folhas T listadas dispatch_authorized false
item: | purple | 4 | materialize | Grava cvg/tasks sem selo

:::codigo
codigo: |
  {
    "initiative": "iniciativa-medallion-pagamentos-global",
    "task_count": 14,
    "dispatch_authorized": false,
    "sample_ids": ["T-ING-001", "T-STREAM-002", "T-DQ-004"]
  }

:::leve
cor: green
frase: **Seamwise compila o plano revisado; Task-Spec contrata cada folha — papéis diferentes.**

:::secao taskspec-in
num: 05
toc: Task-Spec por dentro
kicker: Selo, loop, aceite
cor: red
titulo: Folha no disco ainda não é permissão.
intro: Validate, stamp, execute, accept — quatro verbos, quatro estados observáveis.

:::imagine
cor: red
cena: Quatorze ordens de serviço impressas na mesa. Nenhuma técnica pode abrir o loop até o supervisor carimbar **uma** folha por vez — a que tem dependências satisfeitas e eval declarado no frontmatter.

:::conceito
fonte: taskspec
p: **`taskspec validate`** (via `cvg tasks validate`) — formato, outcome, paths permitidos, evals declarados. **`signed_off: false`** permanece.
p: **`cvg tasks gate --stamp cvg/tasks/T-ING-001.md`** — autorização criptográfica **presa à revisão exata**. Um byte mudou → selo inválido.
p: **`cvg bind`** — associa runtime/agente ao workspace; **`cvg loop --agent codex`** (ou claude/kimi) executa **dentro** do escopo selado, com evals como prova intermediária.
p: **`cvg tasks accept`** — supervisor (humano ou gate configurado) registra aceite **depois** de eval verde. Executor não auto-aceita.

:::caso
fonte: simulacao
p: Trecho **simulado** de folha `T-STREAM-002.md` (Structured Streaming — autorização cartão):

:::codigo
codigo: |
  ---
  task_id: T-STREAM-002
  swimlane: SL-STREAM
  outcome: Job streaming bronze→silver auth_events com checkpoint UC
  allowed_paths:
    - src/streaming/auth_events/
    - resources/dlt/bronze_auth.yml
  dependencies: [T-ING-001]
  evals:
    - name: unit_streaming_transform
    - name: integration_mock_kafka
  budget:
    max_iterations: 12
  signed_off: false
  ---

:::codigo
codigo: |
  $ cvg tasks gate --stamp cvg/tasks/T-ING-001.md
  STAMP=OK task=T-ING-001 revision=sha256:abc…
  $ cvg loop --agent codex --task cvg/tasks/T-ING-001.md
  EVAL unit_landing_contract=PASS
  $ cvg tasks accept cvg/tasks/T-ING-001.md
  ACCEPT=OK supervisor=owner-data-platform

:::leve
cor: red
frase: **Materialize cria contrato; stamp autoriza; loop executa; accept fecha — nunca inverta.**

:::secao caso-de
num: 06
toc: Caso DE
kicker: Por que FULL
cor: silver
titulo: Lakehouse medallion pagamentos global.
intro: Um enunciado denso o bastante para stressar costuras, dependências e provas.

:::imagine
cor: silver
cena: O banco processa pagamentos em três regiões. Autorizações chegam em tempo quase real; contas históricas ainda vivem em Oracle; parceiros depositam CSV cifrado no S3. Compliance exige mascaramento, lineage no Unity Catalog e rollback de regras de DQ sem redeploy completo.

:::conceito
fonte: simulacao
p: **Objetivos de negócio (BRD):** frescor &lt; 15 min para métricas antifraude downstream; trilha LGPD; RPO/RTO documentados para pipeline crítico.
p: **Tech-spec (pass 1):** tabelas bronze por fonte; contrato de evento `auth_decision_v2`; silver unificada; gold para feature store interna; quarentena SDP com tabela `_quarantine` e alerta PagerDuty **placeholder**.
p: **ADRs (pass 2):** UC como fonte de verdade de grants; DLT vs jobs Spark clássicos por domínio; idempotência CDC com `MERGE` e watermark.
p: **Planos (pass 3):** SL-ING fecha landing S3 + tópico Kafka raw; SL-STREAM depende de schema registry; SL-MEDALLION depende de bronze estável; SL-DQ cruza expectations com SL-MEDALLION; SL-AUD-UC tags PII e audit logs.

:::caso
fonte: simulacao
p: Dependências **entre swimlanes** (simulação):

:::trilho
kicker: Dependências · medallion
cor: silver
item: SL-ING | landing S3 + registro schema Kafka | nenhuma
item: SL-STREAM | bronze→silver streaming | SL-ING schema ok
item: SL-MEDALLION | gold + SCD2 contas | SL-STREAM + CDC batch
item: SL-DQ | expectations + quarentena | SL-MEDALLION silver
item: SL-AUD-UC | tags + lineage | paralelo após pass 2 ADR UC

:::leve
cor: silver
frase: **Complexidade DE aparece nas dependências — Seamwise existe para torná-las explícitas antes das folhas.**

:::secao sim-desenho
num: 07
toc: Simulação · desenho
kicker: Passes 0–4
cor: accent
titulo: Três dias de descida (narrativa).
intro: Chat redige; terminal carimba; dono assina pass 4.

:::imagine
cor: accent
cena: **Dia 1:** product owner cola requisitos no chat; agente usa skill `idea-to-brd` e grava BRD. **Dia 2:** tech lead iterates tech-spec e ADRs; `cvg structure` e gates 2. **Dia 3:** chapter leads fecham planos por swimlane; adversarial review; consenso.

:::conceito
fonte: converge
p: **Pass 0 (opcional):** se não há BRD, `cvg capture` após skill — senão pula direto para intent com spec existente.
p: **Pass 1:** `cvg intent` valida tech-spec — requisitos numerados (ex.: REQ-ING-01…), NFR de latência, lista de fontes **sem** PII real no repo.
p: **Pass 2:** ADRs mínimos: UC, estratégia CDC, política quarentena. `CHECK_ADR=PASS` quando conjunto obrigatório presente.
p: **Pass 3:** cada `cvg/swimlanes/SL-*/plan.md` com entregáveis, riscos, teste de integração proposto. Token `CHECK_PLAN=OK`.
p: **Pass 4:** objeções registradas; dono data platform assina; `CHECK_CONSENSUS=OK` destrava compose.

:::caso
fonte: simulacao
p: Chat **simulado** (dia 2): agente propõe seção Fontes com Kafka, CDC, S3 — exemplos mascarados; humano pede ADR DLT vs batch CDC; agente grava `cvg/docs/tech-spec-medallion-v1.md` **sem** rodar gate sozinho.
p: Terminal **simulado** (dia 2): `cvg next pre 1 --lane FULL` → PASS_PRE=OK; `cvg intent` → CHECK_TECH_SPEC=PASS; `cvg next pre 2` → PASS_PRE=OK; `cvg structure` → CHECK_ADR=PASS.

:::par
esquerda: accent | Chat · dia 2 | Redação tech-spec | Seção Fontes com payloads sintéticos | ADR DLT vs batch pedido pelo humano | Arquivo gravado — gate no terminal
direita: cyan | Terminal · dia 2 | Gates 1–2 | pre 1 OK · intent PASS | pre 2 OK · structure PASS | Chat não substitui CHECK_*

:::leve
cor: accent
frase: **Descida FULL parece lenta — é o preço de não materializar quatorze folhas sobre ambiguidade.**

:::secao sim-fabrica
num: 08
toc: Simulação · fábrica
kicker: Compose até accept
cor: purple
titulo: Quatorze folhas, uma de cada vez no loop.
intro: Depois do consenso, a máquina assume — ainda dentro de selo e eval.

:::imagine
cor: purple
cena: **Dia 4–7:** compose materializa 14 tasks. Platform selam T-ING-001; loop implementa landing; accept libera T-STREAM-002. DQ e UC entram quando dependências no frontmatter estão `ACCEPT=OK`.

:::conceito
fonte: taskspec
p: Ordem **simulada** de execução em cinco ondas: (1) T-ING-001 e T-ING-002 landing; (2) T-STREAM-002 streaming; (3) T-MED-003/004 medallion; (4) T-DQ-004/005 qualidade; (5) T-AUD-005 auditoria UC.
p: Cada onda: **stamp → bind → loop → evals → accept**. Tentar loop sem stamp falha fechado — equivalente a TaskMesh recusando ordem sem lacre.
p: **`dispatch_authorized: false`** no preview compose significa: folhas existem como **rascunho contratual**; o runtime de loop **ignora** folhas não seladas mesmo que o código pareça pronto no chat.

:::tabela
cabecalho: Onda | Folhas | Entrega simulada
cor: purple
linha: Onda 1 | T-ING-001, T-ING-002 | Landing S3 + registro Avro Kafka
linha: Onda 2 | T-STREAM-002 | Streaming bronze/silver auth
linha: Onda 3 | T-MED-003, T-MED-004 | CDC merge + gold feature store
linha: Onda 4 | T-DQ-004, T-DQ-005 | Expectations + quarentena
linha: Onda 5 | T-AUD-005 | Tags PII + audit UC

:::caso
fonte: simulacao
p: Transcript **simulado** dia 5:

:::codigo
codigo: |
  $ cvg compose prepare && cvg compose review && cvg compose preview
  TASKS=14 dispatch_authorized=false
  $ cvg compose materialize
  WROTE cvg/tasks/T-ING-001.md … T-AUD-005.md
  $ cvg tasks gate --stamp cvg/tasks/T-ING-001.md
  STAMP=OK
  $ cvg loop --agent codex --task cvg/tasks/T-ING-001.md
  … agente edita src/ingest/partner_s3/ …
  EVAL unit_landing_contract=PASS
  $ cvg tasks accept cvg/tasks/T-ING-001.md
  ACCEPT=OK

:::leve
cor: purple
frase: **A simulação real é sequencial: selo uma folha, prova, aceite — depois a próxima onda.**

:::secao trechos
num: 09
toc: Trechos de arquivo
kicker: O que ler no HTML
cor: cyan
titulo: Exemplos colados do “disco simulado”.
intro: Use estes blocos para treinar o olho — frontmatter, plano, recibo.

:::imagine
cor: cyan
cena: Você abre o guia HTML no browser e expande os blocos de código como se fossem arquivos reais no IDE — paths absolutos do clone ficam em `repo-lakehouse-pagamentos-global/` na raiz do produto.

:::conceito
fonte: seamwise
p: Plano **simulado** `cvg/swimlanes/SL-DQ/plan.md` lista entregáveis (expectations, quarentena), dependência de T-STREAM-002 aceito e eval de integração — ver bloco de código abaixo.

:::codigo
codigo: |
  ## Entregáveis (SL-DQ/plan.md)
  - Pacote expectations dq/auth_events.yml
  - Pipeline quarentena → _quarantine + métrica dq_quarantine_rows
  ## Dependências
  - Silver auth_events estável (T-STREAM-002 ACCEPT)
  ## Prova
  - Eval integration_dq_quarantine com fixture sintético

:::caso
fonte: taskspec
p: Recibo compose **simulado** trava execução até stamp por folha; tech-spec traz REQ-STREAM-01 verificável — ambos no bloco abaixo.

:::codigo
codigo: |
  {
    "compose_revision": "rev-2026-10-27-medallion",
    "dispatch_authorized": false,
    "blocked_reason": "awaiting taskspec gate --stamp per task"
  }
  ---
  ### REQ-STREAM-01 (tech-spec)
  Checkpoint UC (ADR-003); restart idempotente por event_id UUID.

:::leve
cor: cyan
frase: **Internals = saber qual arquivo cada gate procura — e qual campo do frontmatter muda com o selo.**

:::secao espelho
num: 10
toc: Dois casos
kicker: Mesma fábrica
cor: gold
titulo: Antifraude e medallion — mecânica idêntica.
intro: O bootcamp usa **antifraude** nos guias 01–03; este guia aprofundou **medallion**. A diferença é domínio e costuras — não a ordem Converge → Seamwise → Task-Spec.

:::imagine
cor: gold
cena: Dois canteiros de obra com a mesma planta de segurança: postos de inspeção nos mesmos lugares, ordens de serviço no mesmo formato. Num terreno constrói-se scoring em milissegundos; no outro, toneladas de eventos em camadas bronze e silver. O inspetor pergunta as mesmas coisas em cada posto.

:::conceito
fonte: simulacao
p: **Antifraude** (`repo-antifraude-tempo-real/`): latência p95 na autorização, regras com rollback sem redeploy, trilha LGPD. Swimlanes **SL-ING · SL-FEAT · SL-DAPI · SL-AUD** — ingestão de eventos, features, API de decisão, auditoria.
p: **Medallion** (`repo-lakehouse-pagamentos-global/`): frescor para métricas downstream, multi-fonte (Kafka, CDC, S3), UC, quarentena SDP. Swimlanes **SL-ING · SL-STREAM · SL-MEDALLION · SL-DQ · SL-AUD-UC**.
p: Nos **dois**, o classificador responde **FULL** por motivos distintos (fraude sensível vs migração e blast radius DE). Nos **dois**, compose materializa folhas **sem** selo; nos **dois**, `dispatch_authorized: false` até stamp; nos **dois**, chat redige em `cvg/docs/` e `cvg/swimlanes/` enquanto o terminal emite `CHECK_*`.

:::caso
fonte: simulacao
p: Tabela **lado a lado** — compare paths e folhas típicas (simulação alinhada ao `_caso-estudo-antifraude.md` e às seções 1–9 deste guia):

:::tabela
cabecalho: Aspecto | Antifraude tempo real | Medallion pagamentos global
cor: gold
linha: Slug iniciativa | iniciativa-antifraude-tempo-real | iniciativa-medallion-pagamentos-global
linha: Repo produto | repo-antifraude-tempo-real | repo-lakehouse-pagamentos-global
linha: Lane típica | FULL (auth, PII, dinheiro) | FULL (CDC, UC, sensível)
linha: Tech-spec | cvg/docs/tech-spec-antifraude-v1.md | cvg/docs/tech-spec-medallion-v1.md
linha: Swimlanes | SL-ING, SL-FEAT, SL-DAPI, SL-AUD | SL-ING, SL-STREAM, SL-MEDALLION, SL-DQ, SL-AUD-UC
linha: Folhas compose (ex.) | T-ING-001 … T-AUD-004 (4 costuras) | T-ING-001 … T-AUD-005 (14 folhas simuladas)
linha: Primeira folha selada | T-ING-001 ingestão eventos | T-ING-001 landing S3 parceiros
linha: Código produto | src/scoring/, api/decision/ | src/streaming/, src/ingest/, resources/dlt/
linha: Prova de domínio | eval latência p95, mock autorização | eval streaming, expectations DQ

:::par
esquerda: accent | Antifraude · guias 01–03 | Domínio | Decisão em ms na borda | API e features | Menos folhas, costura SL-DAPI central
direita: purple | Medallion · este guia | Domínio | Toneladas e frescor batch+stream | UC e quarentena | Mais folhas, dependências entre ondas DE

:::leve
cor: gold
frase: **Domínio muda paths e swimlanes; tokens CHECK, compose e stamp não mudam de significado.**

:::secao relogio
num: 11
toc: Um dia no terminal
kicker: Beat a beat
cor: accent
titulo: Quatorze horas, dois repos, mesma sequência.
intro: Simulação **narrativa** de um dia intenso: coluna esquerda antifraude, direita medallion. Horários fictícios; comandos reais do bootcamp. `cvg init` e `cvg setup` já rodaram em dias anteriores.

:::imagine
cor: accent
cena: Duas abas de terminal lado a lado na mesma máquina — ou dois monitores no war room de dados. O relógio avança; cada batida é um comando que **grava estado**, não uma promessa no chat.

:::conceito
fonte: converge
p: A tabela abaixo é o **relógio** da simulação: coluna **Horário** ordena o dia; **Antifraude** e **Medallion** mostram o **mesmo tipo de passo** com paths diferentes. Onde só uma coluna tem texto, o outro repo está em pausa humana (review, almoço, assinatura).
p: Depois da tabela, o bloco **transcript** detalha a **coluna medallion** entre 14:00 e 17:30 (compose + primeira onda de selo) — o trecho que mais confunde quem começa nos internals.

:::caso
fonte: simulacao
p: Linha do tempo paralela (simulação):

:::tabela
cabecalho: Horário | Terminal · antifraude | Terminal · medallion
cor: accent
linha: 08:15 | cvg lane → FULL | cvg lane → FULL
linha: 08:40 | cvg intent → CHECK_TECH_SPEC=PASS | cvg intent → CHECK_TECH_SPEC=PASS
linha: 09:30 | cvg structure → CHECK_ADR=PASS | cvg structure → CHECK_ADR=PASS
linha: 10:45 | CHECK_PLAN=OK (4 swimlanes) | CHECK_PLAN=OK (5 swimlanes)
linha: 11:20 | cvg review --check → CHECK_CONSENSUS=OK | cvg review --check → CHECK_CONSENSUS=OK
linha: 13:00 | compose prepare + review | compose prepare + review
linha: 13:45 | preview: 8 folhas dispatch false | preview: 14 folhas dispatch false
linha: 14:00 | materialize T-ING-001…T-AUD-004 | materialize T-ING-001…T-AUD-005
linha: 14:20 | gate --stamp T-ING-001 | gate --stamp T-ING-001
linha: 14:25 | loop --agent codex T-ING-001 | loop --agent codex T-ING-001
linha: 16:00 | accept T-ING-001 | accept T-ING-001
linha: 16:15 | stamp T-DAPI-003 (API decisão) | stamp T-STREAM-002 (depende ING aceito)
linha: 17:45 | eval verde API mock | eval unit_streaming_transform=PASS
linha: 18:10 | accept T-DAPI-003 | accept T-STREAM-002

:::codigo
codigo: |
  # Simulação · medallion · tarde do dia (repo-lakehouse-pagamentos-global)
  14:00  $ cvg compose materialize
         WROTE 14 files under cvg/tasks/
  14:02  $ jq .dispatch_authorized cvg/recibos/compose-preview.json
         false
  14:20  $ cvg tasks gate --stamp cvg/tasks/T-ING-001.md
         STAMP=OK revision=sha256:7f2a…
  14:21  $ cvg bind
  14:22  $ cvg loop --agent codex --task cvg/tasks/T-ING-001.md
         … edits src/ingest/partner_s3/ …
  15:58  EVAL unit_landing_contract=PASS
  16:00  $ cvg tasks accept cvg/tasks/T-ING-001.md
         ACCEPT=OK
  16:15  $ cvg tasks gate --stamp cvg/tasks/T-STREAM-002.md
         STAMP=OK
  16:16  $ cvg loop --agent codex --task cvg/tasks/T-STREAM-002.md
  17:45  EVAL unit_streaming_transform=PASS
  18:10  $ cvg tasks accept cvg/tasks/T-STREAM-002.md
         ACCEPT=OK
  ---
  # Mesmo instante · antifraude (repo-antifraude-tempo-real) — beat equivalente
  16:15  $ cvg tasks gate --stamp cvg/tasks/T-DAPI-003.md
         STAMP=OK
  16:16  $ cvg loop --agent codex --task cvg/tasks/T-DAPI-003.md
         … edits src/api/decision/ …
  17:45  EVAL integration_decision_p95_mock=PASS
  18:10  $ cvg tasks accept cvg/tasks/T-DAPI-003.md
         ACCEPT=OK

:::linha
item: purple | Depois das 18:10 | Próximo beat | Ondas restantes: DQ e AUD no medallion · FEAT e AUD no antifraude — mesmo ritual stamp, loop, accept
item: cyan | Regra | Chat | Entre 14:22 e 15:58 o chat pode explicar diff — mas só EVAL+accept fecham T-ING-001
item: gold | Regra | Paralelo | Dois repos não compartilham cvg/tasks — cada git tem sua árvore; a **mecânica** é que se repete

:::leve
cor: accent
frase: **Beat a beat: o terminal marca o relógio; o domínio só muda paths e nomes das folhas.**

:::secao revisao
num: 12
toc: Checagem
kicker: Você absorveu?
cor: green
ritmo: fecho
titulo: Perguntas de internals e simulação.
intro: Clique no **+** para revelar. Respostas longas de propósito.

:::checagem
item: Por que medallion pagamentos global cai em lane FULL e não FAST?
resp: Mistura **dados sensíveis**, **superfície de migração** (CDC, UC), **múltiplas costuras** e **blast radius** alto. O classificador determinístico trata sinais desse tipo como pisos duros — FAST só couberia em mudança pequena, reversível e sem costura nova. Medallion multi-fonte viola esses critérios.
item: O que muda no disco entre compose preview e materialize?
resp: **Preview** lista folhas e recibos com `dispatch_authorized: false` **sem** necessariamente gravar todos os `T-*.md` finais. **Materialize** escreve as folhas Task-Spec em `cvg/tasks/` — ainda **sem** selo. Execução no loop só após `gate --stamp`.
item: Qual a diferença entre PASS_PRE=OK e CHECK_TECH_SPEC=PASS?
resp: **`pre`** responde se o artefato **existe** no path. **Gate do pass** responde se o conteúdo **passou** na validação. Presença não é veredito — arquivo vazio pode falhar no gate.
item: Por que T-STREAM-002 depende de T-ING-001 na simulação?
resp: Streaming pressupõe **schema/registry** e landing na costura SL-ING. Seamwise materializa isso em `dependencies` — selar STREAM antes de ING aceito viola o plano revisado.
item: Onde Converge termina e Task-Spec começa?
resp: Converge **coordena** passes e chama bins; Task-Spec é autoridade de **formato, selo, execução contratada e aceite**. `cvg tasks *` delega a `CVG_TASKSPEC_BIN`.
item: Este guia implementou código Spark no canônico?
resp: **Não** — simulação narrativa alinhada aos guias 01–03. Código de produto ficaria em `repo-lakehouse-pagamentos-global/src/` ou `repo-antifraude-tempo-real/src/` após loops selados.
item: O que prova que antifraude e medallion usam a mesma fábrica?
resp: **Mesma sequência** de tokens: lane FULL, passes 1–4 com CHECK_*, compose com dispatch_authorized false, stamp por folha, loop com eval, accept supervisor. Só mudam **repo**, **swimlanes**, **quantidade de T-*** e **paths de código** — ver tabela sessão **10** e relógio sessão **11**.
item: Por que o relógio mostra T-DAPI-003 no antifraude e T-STREAM-002 no medallion às 16:15?
resp: **Segunda onda** após ING aceito: no antifraude a costura crítica é **API de decisão** (SL-DAPI); no medallion é **streaming** que dependia de landing ING. Seamwise materializa dependências diferentes; o **ritual** stamp→loop às 16:15 é o mesmo.
chamada: green | Próximo | Guia **07** se o destino for harness nativo; guias **01–03** se quiser o trio literal no produto

:::leve
cor: green
frase: **Internals maduros: você aponta path, token e autoridade — não só “o agente disse que fez”.**
