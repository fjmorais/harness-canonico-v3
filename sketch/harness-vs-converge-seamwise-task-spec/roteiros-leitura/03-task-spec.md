---
formato: guia
titulo: Task-Spec — trabalho sob contrato
descricao: Guia conceitual sobre autorização, execução, evidência e aceite no Task-Spec.
idioma: pt-BR
dia: Sessão 3 de 6
papel: Contratante
rodape: Sessão 3 · Task-Spec
fechamento: Trabalho seguro separa o que deve ser feito, quem autorizou, o que aconteceu e quem aceitou.
fontes: Sketch comparativo do harness canônico v2, leitura de 16 de outubro de 2026.
perfil: leitura-dark-factory
fonte: taskspec | estudo | ../03-task-spec.md
---

:::hero
tag: Guia de leitura · Sessão 3
eyebrow: Conceito e relações
titulo: Task-Spec transforma uma tarefa
destaque: em compromisso verificável.
lede: Não basta descrever o trabalho. É preciso separar **validar, autorizar, executar e aceitar**.
citacao: Teste verde não é autorização. Autorização não é aceite.
glosa: Cada decisão deixa recibo — folha **T-DAPI-003** (sessões 1–2).
papel: Contratante
lentes: escopo, selo, prova e aceite
limite: Leitura conceitual. Sem tutorial e sem implementação.

:::secao ordem
num: 01
toc: A ordem de serviço
kicker: O modelo mental
cor: purple
titulo: Uma ordem de serviço diz mais que “faça isso”.
intro: Ela registra resultado, limites, prova e autorização.

:::imagine
cor: purple
cena: Um técnico recebe uma ordem lacrada: qual equipamento reparar, quais áreas pode acessar, que teste demonstra o conserto e quanto tempo pode usar. A ordem não conserta a máquina; ela torna o trabalho delegável e julgável.

:::conceito
fonte: taskspec
p: O Task-Spec é um contrato atômico entre autorização e aceite. “Atômico” significa que a unidade tem um resultado claro, caminhos graváveis, dependências, avaliações e orçamento.
p: O agente de código continua escrevendo o produto. O Task-Spec registra o que foi autorizado, o que pode mudar, qual evidência conta e qual revisão recebeu o selo.
p: Isso enfrenta três confusões comuns: “pronto” definido pelo próprio executor, escopo aumentado durante a execução e sucesso declarado apenas em conversa.

:::caso
fonte: taskspec
p: O formato de task carrega outcome, caminhos permitidos, dependências, evals e orçamento. A autorização é presa à revisão exata por um selo criptográfico.
p: Se um byte relevante muda, trata-se de outra revisão. A autorização antiga não cobre silenciosamente o novo conteúdo.

:::leve
cor: purple
frase: **Task-Spec não faz o trabalho; torna explícito qual trabalho pode ser feito e como será julgado.**

:::secao quatroverbos
num: 02
toc: Quatro verbos
kicker: Decisões diferentes
cor: cyan
titulo: Validar, autorizar, executar e aceitar não são sinônimos.
intro: A separação impede que uma verificação técnica vire permissão por acidente.

:::imagine
cor: cyan
cena: Um formulário pode estar corretamente preenchido, mas ainda sem assinatura. Depois de assinado, alguém realiza o serviço. Mesmo concluído, o cliente ainda precisa conferir e aceitar. São quatro estados visíveis.

:::conceito
fonte: taskspec
p: **Validar** confere se a task respeita o formato e contém o necessário. **Autorizar** grava o selo que permite delegá-la. **Executar** realiza mudanças dentro do escopo e orçamento. **Aceitar** é a decisão posterior do supervisor.
p: O validate não é o gate. Depois de validar, `signed_off` continua falso. Escrever `signed_off: true` manualmente também não vale sem os metadados e o selo corretos.
p: Avaliações verdes não fecham o ciclo sozinhas. Elas produzem evidência para o supervisor, que continua sendo outra autoridade.

:::caso
fonte: taskspec
p: `taskspec gate --stamp` é a passagem que autoriza a folha. O TaskMesh só executa uma task com selo válido e dependências prontas.
p: Depois da execução e dos evals, `mesh accept` registra o aceite do supervisor. O executor não aceita o próprio trabalho.

:::leve
cor: cyan
frase: **Formato válido diz “está bem escrito”; selo diz “pode executar”; aceite diz “foi entregue”.**

:::secao mesh
num: 03
toc: Execução controlada
kicker: Liberdade dentro da cerca
cor: gold
titulo: O TaskMesh executa sem alargar a autorização.
intro: Automação ganha autonomia dentro de limites previamente assinados.

:::imagine
cor: gold
cena: Uma equipe recebe uma área cercada da obra, ferramentas permitidas, prazo e critério de inspeção. Ela pode trabalhar sem pedir licença a cada movimento, mas não pode mover a cerca.

:::conceito
fonte: taskspec
p: TaskMesh é um plano de controle local e opcional. Ele agenda trabalho, controla tentativas, leases e worktrees, e guarda evidência das rodadas.
p: O mesh não muda o escopo do selo. Escape de caminho, selo obsoleto ou enforcement indisponível fazem a execução parar.
p: Duas rodadas sem progresso ou orçamento esgotado estacionam o trabalho. A autonomia tem condição de parada; insistência infinita não é tratada como resiliência.

:::caso
fonte: taskspec
p: Receitas de execução são resolvidas antes do selo. Assim, uma atualização posterior na biblioteca não modifica uma task já autorizada.
p: Reparo rotineiro pode seguir dentro da receita assinada. Mudanças relevantes em fonte, dependência, prova ou receita pedem nova autorização.

:::leve
cor: gold
frase: **Autonomia segura significa liberdade operacional sem liberdade para reescrever o contrato.**

:::secao relacoes
num: 04
toc: Relações e versões
kicker: Onde o Task-Spec se encaixa
cor: accent
titulo: O mesmo nome aparece em versões com capacidades diferentes.
intro: Comparar sem observar a versão cria conclusões falsas.

:::imagine
cor: accent
cena: Duas edições de um manual têm a mesma capa, mas capítulos diferentes. Citar apenas o título mistura regras antigas e novas.

:::conceito
fonte: taskspec
p: O Converge 0.2.0 estudado fixa Task-Spec 3.8.0. O clone local do Task-Spec se apresenta como candidato 3.10.0 e inclui decomposição nativa opcional.
p: Essa decomposição nova usa vocabulário parecido com o Seamwise: costuras, swimlanes, revisão e TaskPlan. Isso é sobreposição de capacidade, não prova de que a autoridade foi oficialmente unificada.
p: O patch de possível aposentadoria do Seamwise está não aplicado. Portanto, o estudo mantém a relação vigente: Seamwise decompõe, Task-Spec contrata e Converge coordena.

:::caso
fonte: taskspec
p: Na jornada do candidato 3.10, decompor, revisar e compilar ainda não sela execução. O plano gera folhas sem autorização; o gate continua separado.
p: A release qualificada mencionada no README e o candidato local também não devem ser achatados numa única versão. Cada afirmação precisa carregar seu contexto.

:::leve
cor: accent
frase: **Versão é parte do significado: capacidade nova não apaga automaticamente a fronteira antiga.**

:::secao aprofundamento
num: 05
toc: Aprofundamento
kicker: Leitura lenta
cor: silver
titulo: O contrato protege quando ninguém está olhando o chat.
intro: Execução autônoma só é segura com cerca explícita e aceite separado.

:::imagine
cor: silver
cena: Um robô de limpeza recebe um mapa da sala, tempo máximo e checklist de “sala limpa”. Ele não decide entrar no escritório vizinho só porque viu poeira lá. O contrato limita onde pode ir e como provar que terminou.

:::conceito
fonte: taskspec
p: Task-Spec existe porque **delegação sem limite vira surpresa**. Outcome diz o que muda no mundo. Paths graváveis dizem onde pode escrever. Dependências dizem o que precisa estar pronto. Evals dizem como testar. Orçamento diz quando parar.
p: O selo liga autorização à revisão exata. Alterou texto relevante, alterou contrato. Isso impede o clássico “mas era só um detalhe” depois que algo quebrou em produção.
p: Supervisor no aceite não é burocracia: é reconhecer que quem executa tem incentivo para declarar vitória cedo. Terceira pessoa olha evidência com outro incentivo.
p: TaskMesh dá autonomia operacional **dentro** da cerca. Paradas por selo obsoleto, escape de escopo ou falta de enforcement são features, não bugs — significam que o contrato foi respeitado mesmo sob pressão.
p: Decomposição nativa no candidato 3.10 mostra convergência de vocabulário com Seamwise, mas **vocabulário igual não funde autoridade**. Converge 0.2.0 ainda pina 3.8.0; o estudo trata versões como fatos distintos.

:::caso
fonte: taskspec
p: Objeção aberta no caminho de decomposição é resultado válido. Forçar “aceite” só para destravar prepare corrompe o contrato downstream.
p: Receita resolvida antes do selo protege quem autorizou ontem de uma biblioteca que mudou amanhã. Em times longos, isso evita retrabalho político.
p: Demo descartável no repositório do Task-Spec existe para mostrar tokens como `PLAN=VALID` e `ACCEPTED=1` — estados legíveis, não narrativa.
p: Trabalho pequeno pode nascer direto numa task atômica quando a intenção já está clara. Task-Spec não obriga sempre a iniciativa grande; obriga sempre **contrato claro**.

:::leve
cor: silver
frase: **Contrato bom deixa explícito o que pode dar errado antes de dar errado.**

:::secao estudo-caso
num: 06
toc: Estudo de caso · Task-Spec
kicker: Folha T-DAPI-003
cor: accent
titulo: Uma folha do antifraude vira contrato executável.
intro: Depois de **`cvg compose materialize`**, folhas vivem em **`cvg/tasks/`**. Task-Spec valida, sela, executa evals no loop e registra aceite. Converge expõe wrappers **`cvg tasks *`** sobre o bin **`taskspec`**.

:::imagine
cor: accent
cena: A folha na mesa lista: só pode tocar `services/decision-api/`, deve provar p95 com k6, não pode logar PAN. O executor assina digitalmente ao carimbar; o supervisor aceita só com log de eval anexo.

:::conceito
fonte: taskspec
p: **ID:** `T-DAPI-003-expor-grpc-score-decision`. **Outcome:** endpoint gRPC `ScoreDecision` responde com score + regra aplicada, deadline 180 ms, mTLS obrigatório. **Paths graváveis:** `services/decision-api/**`, `proto/score_decision.proto`, `tests/load/k6-decision.js` — **não** `infra/kafka/` (outra folha).
p: **Dependências:** feature client stub verde (`T-FEAT-002` committed). **Evals:** unit + contract protobuf + k6 p95<200 ms com fixture sem PII cru. **Orçamento:** 6 h agent loop, max 3 retries eval.

:::codigo
titulo: Trecho · folha Task-Spec (YAML ilustrativo)
lang: yaml
codigo: |
  id: T-DAPI-003-expor-grpc-score-decision
  initiative: iniciativa-antifraude-tempo-real
  swimlane: SL-DAPI
  signed_off: false

  outcome: |
    Expor gRPC ScoreDecision (mTLS) integrado ao feature client;
    p95 <= 200ms no cenário k6/decision-fixture.json.

  writable_paths:
    - services/decision-api/**
    - proto/score_decision.proto
    - tests/load/k6-decision.js

  depends_on:
    - T-FEAT-002-flink-velocity-window

  evals:
    - id: unit
      command: pytest -q services/decision-api/tests
    - id: contract
      command: buf breaking --against .git#tag=v1.2.0
    - id: load_p95
      command: k6 run tests/load/k6-decision.js --vus 50 --duration 2m

  budget:
    agent_hours: 6
    max_eval_retries: 3

:::codigo
titulo: A · Passo a passo na folha T-DAPI-003 (CLI Converge + Task-Spec)
lang: bash
codigo: |
  cd repo-antifraude-tempo-real

  cvg tasks validate cvg/tasks/T-DAPI-003-expor-grpc-score-decision.md
  cvg tasks gate --stamp cvg/tasks/T-DAPI-003-expor-grpc-score-decision.md

  cvg bind --task cvg/tasks/T-DAPI-003-expor-grpc-score-decision.md
  cvg loop --issue T-DAPI-003 --agent codex
  cvg eval cvg/tasks/T-DAPI-003-expor-grpc-score-decision.md

  cvg tasks accept cvg/tasks/T-DAPI-003-expor-grpc-score-decision.md --stamp \
    --supervisor "Carlos SRE"

:::codigo
titulo: B · Fábrica autônoma — o que o loop faz (bootcamp dia4)
lang: transcript
codigo: |
  ┌─ cvg loop (agent codex) ───────────────────────────────────────────
  │ Lê runtime contract (pass 7 bind) — paths graváveis só decision-api/
  │ Roda eval unit → eval contract → eval load_p95
  │ Vermelho: grava packet (attempt, eval, exit) — humano NÃO precisa narrar
  │ Verde: TASK_LOOP=SETTLED — abre PR; merge continua humano
  └────────────────────────────────────────────────────────────────────
  ┌─ Supervisor ───────────────────────────────────────────────────────
  │ cvg tasks accept …  ACCEPTED=1  (aceite ≠ autorização do loop)
  └────────────────────────────────────────────────────────────────────

:::codigo
titulo: C · Register opt-in (pass 6 — fila no Linear/GitHub)
lang: bash
codigo: |
  cvg setup tracker linear
  cvg register --tracker linear
  cvg loop --issue T-DAPI-003 --agent codex

:::caso
fonte: taskspec
p: **`cvg tasks validate`** ≠ selo. **`signed_off: true`** só com **`gate --stamp`**. Alterar outcome após stamp invalida HMAC — antifraude: vazar PAN quebra contrato LGPD.
p: **Sessão 1** mostra ordem até `materialize`; **sessão 4** = mesmo antifraude só com harness no filho.

:::painel
kicker: Grok Build · Task-Spec e loop
cor: cyan
p: **Depois do materialize**, o Grok **não** ganha permissão de codar só porque conversou bem. Fluxo: **`cvg tasks validate`** → **você manda carimbar** → **`cvg tasks gate --stamp`** (terminal). Grok pode **ler** a folha `T-DAPI-003` e **explicar** evals; **stamp** continua gate humano explícito.
p: **`cvg loop --agent codex|claude|kimi`** dispara o **executor de código** documentado pelo Converge — **não** “sub-Grok #2”. Mesmo com chat no Grok, o loop costuma ser **Codex/Claude/Kimi**. Grok permanece **copiloto** (entender contrato, interpretar packet quando eval falha).
p: **Chat vs terminal (folha antifraude):** chat = “explique outcome e writable_paths”; terminal = validate, stamp, bind, loop, accept. Eval verde = **comando** (`cvg eval` / evals na folha), não “Grok disse ok”.

:::codigo
titulo: Grok · depois do materialize (mensagens úteis)
lang: transcript
codigo: |
  ══ CHAT ════════════════════════════════════════════════════════════
  “Liste folhas T-* do antifraude com signed_off false. Explique T-DAPI-003
   sem executar código. Quando eu disser, rode stamp só desta folha.”

  ══ TERMINAL (após sua ordem explícita) ═══════════════════════════════
  $ cvg tasks validate cvg/tasks/T-DAPI-003-expor-grpc-score-decision.md
  $ cvg tasks gate --stamp cvg/tasks/T-DAPI-003-expor-grpc-score-decision.md
  $ cvg bind --task cvg/tasks/T-DAPI-003-expor-grpc-score-decision.md
  $ cvg loop --issue T-DAPI-003 --agent codex

:::leve
cor: accent
frase: **Grok explica folha; stamp e loop são terminal — executor do loop ≠ Grok por padrão.**

:::secao disco
num: 07
toc: Na planta (repo Task-Spec)
kicker: Onde mora cada peça
cor: gold
titulo: Mapa no clone Task-Spec (candidato 3.10.0 local).
intro: Paths relativos à **raiz do clone** usado no estudo. Converge 0.2.0 pina **3.8.0** — trate pin e clone como releases distintas ao comparar features.

:::imagine
cor: gold
cena: Um contrato assinado fica na gaveta certa: validate é rascunho revisado; stamp é a assinatura que libera o executor.

:::conceito
fonte: taskspec
p: **Na planta:** runbooks em `docs/runbooks/` ensinam ordem; `bin/` implementa validate vs gate. A skill Cursor no repo Task-Spec **não** substitui o carimbo na folha.

:::tabela
cabecalho: Papel | Path / artefato | Nota
linha: CLI taskspec | `bin/` + subcomandos `gate`, `validate` | `validate` ≠ selo; `signed_off` vem de `--stamp`
linha: Decomposição iniciativa | `docs/guides/toolkit/decomposition.md` | Caminho grande → folhas (3.10)
linha: Primeiro walkthrough | `docs/runbooks/first-spec-walkthrough.md` | Ordem selo → exec → accept
linha: Skill Cursor (no Task-Spec) | `.cursor/skills/task-spec/` | Converge **não** espelha essa skill no README dele
linha: Demo tokens | exemplos no repo | `PLAN=VALID`, `ACCEPTED=1` — estados legíveis

:::codigo
titulo: Exemplo · selo vs validate (conceito)
lang: bash
codigo: |
  # validate confere forma do contrato — signed_off pode continuar false
  taskspec validate task.yaml

  # stamp liga autorização à revisão exata (human-in-the-loop)
  taskspec gate --stamp task.yaml

:::caso
fonte: taskspec
p: Editar `signed_off: true` à mão sem `signed_off_by` falha de propósito. O path de aprendizado é `first-spec-walkthrough.md`, não um atalho no frontmatter.

:::leve
cor: gold
frase: **Só o carimbo transforma folha em permissão de execução autônoma.**

:::secao revisao
num: 08
toc: Revisão
kicker: O mapa mental
cor: green
ritmo: fecho
titulo: Quatro perguntas mantêm o contrato legível.
intro: Use-as para explicar qualquer task sem depender de comandos.

:::cards
item: purple | Resultado | O quê? | Qual mudança observável a unidade promete entregar?
item: cyan | Cerca | Onde? | Quais caminhos, dependências e orçamento limitam a execução?
item: gold | Autorização | Quem permitiu? | Qual revisão exata recebeu um selo válido?
item: green | Aceite | Quem conferiu? | Qual supervisor avaliou a evidência depois do trabalho?

:::checagem
item: Grok pode pular o stamp e ir direto ao loop?
resp: **Não** no método Converge — **`gate --stamp`** (Tier-1 HMAC) é **autorização**; loop **recusa** folha não selada.
item: Por que T-DAPI-003 não pode escrever em `infra/kafka/`?
resp: **writable_paths** limitam a cerca — Kafka é **`T-ING-001`**. Violation = path guard / selo obsoleto no loop.
item: Quais evals provam o outcome de p95<200ms no exemplo?
resp: **`load_p95`** (k6) + **`unit`** + **`contract`** (protobuf breaking) — eval verde **≠** accept; supervisor ainda roda **`taskspec accept`**.
item: Consigo diferenciar validar de autorizar?
resp: **`validate`** checa forma e estrutura; **`gate --stamp`** (selo HMAC) é **autorização humana** daquela revisão exata — validar verde **não** liga execução.
item: Consigo explicar por que um eval verde não é aceite?
resp: Eval prova **comportamento** contra critérios; **accept** (supervisor) grava **AcceptanceRecord** — narrativa do agente e teste verde **não** substituem o supervisor.
item: Consigo explicar por que mudar um byte relevante pede novo selo?
resp: Selo **`hmac-sha256-v3`** cobre a **revisão inteira** da task. Qualquer mudança de escopo/DoD = nova revisão = **novo stamp** — senão autorização e artefato divergem.
item: Consigo dizer como o mesh ganha autonomia sem ampliar o escopo?
resp: **Recipes** com rounds, path guard, lease/worktree e breakers: o executor roda **dentro** do contrato selado; permissão negada ou sem progresso **para**, não inventa escopo.
chamada: green | Em uma frase | Task-Spec é uma **ordem de serviço verificável**, da autorização ao aceite.

:::leve
cor: green
frase: **O contrato protege tanto quem delega quanto quem executa.**
