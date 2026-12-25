---
formato: guia
titulo: Governança
descricao: Guia de leitura da master class do Agent Harness. O freio que a sessão sente, o manual do portal e por que o remoto ainda não tem carimbo confirmado.
dia: Sessão 8 de 8
papel: Governança
rodape: Master class · Camada 8 · Governança
fechamento: O pedal responde. O portão, neste repositório, ainda não tem carimbo confirmado.
fontes: Capítulo da master class em sketch/harness-master-class, quadro de 15 de outubro de 2026 e plano em sketch/harness-evolution, deck de 17 de setembro de 2026. As analogias e o pedido de exemplo são deste guia.
idioma: pt-BR
perfil: leitura-dark-factory
fonte: capitulo | estudo | sketch/harness-master-class/08-governanca.md
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: quadro | estudo | sketch/harness-evolution/README.md
fonte: passo | estudo | sketch/harness-evolution/passo-a-passo.md
fonte: deck | estudo | slide-deck/harness-evolution-completo/outline.md
fonte: governanca | estudo | docs/agent-policies-cheatsheet.md
fonte: playbook | estudo | docs/governance-playbook.md
fonte: custo | estudo | sketch/harness-master-class/roteiros/07-custo.md
fonte: avaliacao | estudo | sketch/harness-master-class/roteiros/06-avaliacao.md
fonte: adr010 | estudo | docs/adr/010-governance-reforcada.md
---

:::hero
camada: 8
tag: Master class · Agent Harness
eyebrow: Guia de leitura · Camada 8 de 8
titulo: O freio está no pedal.
destaque: O portão ainda não tem carimbo.
lede: Nos capítulos [1](../html/01-orquestracao.html)–[7](../html/07-custo.html), o **relatório mensal** ganhou ordem, recibo, contexto, memória, ferramentas, retomada, provas e taxímetro. Fechamos com duas perguntas que **não são a mesma**: **(1)** quem impede o comando perigoso **antes** de rodar no terminal? **(2)** quem impede o push perigoso **no servidor**? Esta camada responde **(1)** com clareza. **(2)** só fecha com confirmação humana — **ainda não escrita** para este repositório.
citacao: Este texto não afirma que o remoto deste repositório está protegido.
glosa: Parcial no quadro de 15 de outubro. Freio local e playbook existem. Remoto aplicado, não.
papel: Governança
lentes: Quem opera o portal e quem usa o agente no dia a dia
limite: Sem pintar o portal de verde sem confirmação.
leitura: Última sessão da história do pedido de exemplo. Leia na ordem. Cada capítulo usa o anterior.
ritmo: purple | O fio | fechar a visita com honestidade
ritmo: gold | Imagine | a cena, em linguagem de todo dia
ritmo: accent | Por dentro | a ideia, sem jargão
ritmo: cyan | Na planta | o harness de verdade
ritmo: green | Leve daqui | uma frase

:::secao problema
num: 01
toc: Duas portas
kicker: Por que existe
cor: red
titulo: Sentir o freio no pedal não prova que o portão da rua está fechado.
intro: Governança começa **no teclado**, no instante em que alguém pede um comando destrutivo — **não** no comitê.

:::imagine
cor: red
cena: Carro com freio excelente no pedal. O **portão** do estacionamento para a rua, na prática, abre com cartão genérico. Sentir o freio **não prova** que o portão foi conferido. **Duas proteções.** Confundir as duas é o erro mais comum deste capítulo.

:::chamada purple | Fio dos capítulos 1–7 | Governança **não** prova task (cap. 1), **não** retoma passo (cap. 5), **não** conta turnos (cap. 7). **Freia shell** antes de executar.

:::tabela
cabecalho: Cap. | O que já estava resolvido | O que **esta** camada acrescenta
linha: [1](../html/01-orquestracao.html) | Ordem e recibo | Não barra `docker down -v` no terminal
linha: [2](../html/02-contexto.html) | Pacote por fase | Não classifica **comando** destrutivo
linha: [3](../html/03-memoria.html) | Lições | Não impede **apagar volume**
linha: [4](../html/04-ferramentas.html) | Conferência de tool | Não substitui freio de **Bash**
linha: [5](../html/05-confiabilidade.html) | Bilhete na retomada | Pergunta **depois**; freio **antes**
linha: [6](../html/06-avaliacao.html) | Provas de entrega/franquia | Não julga **DROP** no shell
linha: [7](../html/07-custo.html) | Taxímetro | Não bloqueia **rm -rf**

:::tabela
cabecalho: Peça | O que pergunta (em uma frase) | Não confundir com
linha: **Agent-policies** (este cap.) | Este **comando** pode rodar na sessão? | Branch protection no servidor
linha: **Githook pre-commit** | Tem **segredo** no commit? | Freio de docker/sql
linha: **pii-scan** (skill) | Tem CPF/e-mail no **diff**? | Hook de git automático
linha: **Data-check DE** | Código versionado obedece norma? | Bash na sessão IDE
linha: **Playbook portal** | Humano ligou policy no Azure/GitHub? | Hook local (§1.3)

:::conceito
fonte: capitulo
p: Governança aqui é o **freio que a sessão sente** antes do shell. O sistema classifica o pedido e responde em **três tons**: **bloqueio duro** (irreversível), **pede revisão** (precisa PR — bypass destrutivo **não vale**), **pergunta primeiro** (recuperável com dor).
p: Existe atalho consciente (`HARNESS_ALLOW_DESTRUCTIVE`) para alguns bloqueios duros, com trilha no log — **sem** secret. **Não** substitui ADR + humano para escrever em **produção**. Regra de segurança do projeto continua por cima.

:::caso
fonte: plano
p: No **relatório mensal**, alguém pede `docker compose down -v` no Dev Loop. O hook classifica **bloqueio duro** e **para antes** do shell. Push forçado ao tronco, se for “pede revisão”, **continua bloqueado na sessão** mesmo com atalho destrutivo.

:::prosa
p: **Três estados honestos** (sempre nesta ordem): **(1) Freio local** — hook, githook de segredo, manifesto de políticas. **(2) Playbook** — passo a passo para humano ligar policy no portal (**sem API**). **(3) Remoto aplicado** — só depois de confirmação **escrita** de que a policy está ligada. **Este repo não tem (3).**

:::leve
cor: red
frase: Governança começa no pedal. O portão da rua é outra pergunta — ainda sem carimbo.

:::secao respostas
num: 02
toc: Três respostas
kicker: O modelo mental
cor: gold
titulo: Bloqueio, revisão ou pergunta — nesta ordem.
intro: Irreversível **não** vira “pergunta” porque o turno está acabando.

:::imagine
cor: gold
cena: Três placas na oficina. **Vermelha:** não ligue. **Amarela:** só com ordem assinada (PR). **Verde:** confirme com colega. A vermelha **não** fica verde no fim do expediente.

:::conceito
fonte: capitulo
p: **Bloqueio duro:** fecha. Classificador quebrado → **fail closed** (não executa no escuro). **Pede revisão:** fecha na sessão, manda caminho por PR; **ignora** atalho destrutivo. **Pergunta primeiro:** abre diálogo; classificador quebrado → **fail open** (Dev Loop não morre mudo).

:::caso
fonte: quadro
p: Quadro 15/out: camada **parcial**. Pedal + playbook sim; carimbo remoto **não**. Para sair de parcial: **três marcas** confirmadas por escrito — sem push direto no tronco, entrada só por PR concluído, revisor ≠ autor.

:::cards
item: red | Bloqueio | Fecha | Fail closed se engine cair
item: gold | Revisão | Pede PR | Bypass ignorado
item: cyan | Pergunta | Abre | Fail open se engine cair
item: silver | Remoto | Não confirmado | Parcial permanece

:::leve
cor: gold
frase: Três respostas, três fails. Copiar um comportamento para os três é mentir.

:::secao vizinhos
num: 03
toc: Três freios
kicker: Não confundir
cor: cyan
titulo: Segredo no commit, dado pessoal no stage, comando no shell.
intro: **Três porteiros.** Chamar os três de “o hook” faz a auditoria falhar.

:::imagine
cor: cyan
cena: Porteiro da mochila (segredo), do crachá (PII no diff), da sala de máquinas (shell). Mesma empresa — **perguntas diferentes**.

:::conceito
fonte: capitulo
p: **Pre-commit** local: **só segredo** — não vê `docker compose down`. **pii-scan:** skill no diff preparado; **não** é githook. **Agent-policies:** Bash/CLI na sessão IDE — ortogonal ao data-check DE no **código versionado**.

:::caso
fonte: passo
p: Agente prepara commit com e-mail de teste no diff: **pii-scan** avisa. Isso **não** substitui freio que barra truncate em produção no **shell**. Segurança de verdade usa **três**, sem trocar nomes.

:::tabela
cabecalho: Freio | Protege | Não faz
linha: Githook pre-commit | Secret no commit | Classificar docker/git destrutivo
linha: pii-scan | CPF/e-mail no stage | Bloquear shell
linha: Agent-policies | Comando na sessão | Substituir branch protection remota

:::leve
cor: cyan
frase: Três freios, três perguntas. Um nome só esconde o desenho.

:::secao disco
num: 04
toc: Na planta
kicker: Pedal e manifesto
cor: gold
titulo: Regra no Git, freio na sessão — portal é outra história.
intro: **Local** ≠ **remoto**. Três estados: freio local · playbook · remoto confirmado. Detalhe técnico **depois** da leitura leiga.

:::imagine
cor: gold
cena: Pedal funciona sempre que você pisa. Cancela do estacionamento só fecha se alguém ligou na central — **ninguém confirmou isso aqui**.

:::conceito
fonte: governanca
p: **Contrato único** de padrões (famílias shell, docker, git, sql, etc.) → engine gera manifesto → hooks **Cursor** e **Claude** leem antes do Bash. Seed de policy local no filho (**KEEP** no re-install). Perfil opcional do projeto liga famílias extras (ex.: cloud) só quando marcado.
p: Famílias **Airflow** e **Databricks UC** só disparam se o perfil DE marcar aquele stack — filho genérico não herda medo de comando que não existe no ambiente.

:::caso
fonte: capitulo
p: Dev Loop do **relatório mensal**: tentativa `docker compose down -v` → hook **nega** antes do shell. `--no-verify` no commit ou clone **sem** hooks **contorna** freio local — §1.3 honestidade.

:::tabela
cabecalho: O quê | Para que serve (leigo) | Onde fica
linha: Regras oficiais | O que é deny / PR / ask | `config/contracts/agent-policies.yaml`
linha: Motor do freio | Classifica comando | `config/agent_policies/` + CLI `check`
linha: Cópia no projeto | Policy ajustada pelo filho | `.harness/policies/`
linha: Manual do portal | Humano liga três policies | `docs/governance-playbook.md`
linha: Varredura PII | Antes do commit (skill) | skill `pii-scan` — não é hook

:::tabela
cabecalho: Severidade | Exemplos (ideia) | Se o motor cair
linha: **Bloqueio duro** | apagar volume, drop DB, destroy infra | **Para** (fail closed)
linha: **Pede revisão** | push direto ao tronco | **Para** + peça PR; bypass **ignorado**
linha: **Pergunta** | force push, reset hard | **Segue** (fail open) + pede ok humano

:::fluxo
item: | purple | 1 | Pedido | Agente propõe comando shell
item: | accent | 2 | Hook | Classifica família + severidade
item: hot | red | 3a | Deny | Bloqueia — stderr audit (sem secret)
item: | gold | 3b | PR | Bloqueia — “vá por pull request”
item: | cyan | 3c | Ask | Pergunta humano — ou segue se engine falhou

:::trilho
item: A | Local | Hook + manifesto
item: B | Playbook | Portal Azure ou GitHub
item: C | Remoto | Só com confirmação escrita

:::prosa
p: Trecho **opcional** — forma de audit (sem valor sensível):

:::codigo
titulo: Ilustração · stderr (didático)
lang: text
codigo: |
  agent-policies: deny family=shell pattern=compose-down-v

:::chamada cyan | Com cap. 7 | **Budget** pergunta “sessão longa?”. **Governança** pergunta “comando permitido?”. Orthogonal.

:::leve
cor: gold
frase: Manifesto diz o que frear; hook freia na sessão — portal remoto ainda é outra história.

:::secao antes
num: 05
toc: Setembro
kicker: Como era antes
cor: purple
titulo: O deck de setembro nem reservou bloco para esta camada.
intro: A camada **não nasceu** de slide de setembro — nasceu de SI + decisões de agosto/outubro.

:::imagine
cor: purple
cena: Índice de viagem sem página “alfândega”. A alfândega aparece quando alguém pergunta o que acontece se furar o portão.

:::conceito
fonte: deck
p: Outline set/2026: **sem** bloco governança. Antes havia regra SI, pre-commit **segredo**, agent-policies base (deny + ask) — **antes** da severidade “pede revisão”.

:::caso
fonte: quadro
p: Operar playbook **≠** confirmação remota. Confirmação = frase humana de policy **ligada**. Enquanto não existir no repo, status **parcial** — mesmo com freio local ok na sua máquina.

:::leve
cor: purple
frase: Antes: segredo no commit, não portão remoto confirmado.

:::secao hoje
num: 06
toc: Hoje
kicker: Quadro de 15 de outubro
cor: green
titulo: Parcial, com o pedal que responde.
intro: **Parcial ≠ vazio.** Freio na sessão sim; carimbo do portão **não**.

:::imagine
cor: green
cena: Pedal responde. Portão visto da rua **sem placa “conferido”**. A aula descreve os dois — **não pinta** o portão de verde.

:::conceito
fonte: quadro
p: Clone sem hooks, `--no-verify`, bypass consciente **ainda contornam** freio local. Dizer “servidor impede force push” é **falso** sem estado **(3)**. Dizer “sessão não vê comando perigoso” também é **falso** — hook **pode negar**.

:::tabela
cabecalho: Estado | O que prova | Fecha a camada?
linha: Freio local | Hook, githook, manifesto | Não
linha: Playbook | Passo a passo portal | Não
linha: Remoto aplicado | Confirmação humana escrita | Sim
linha: Três marcas juntas | Sem push direto · PR · revisor ≠ autor | Sim

:::caso
fonte: capitulo
p: **Relatório mensal:** nada impede secret no commit se githook **não** instalado — freio shell **não** substitui freio de segredo. Aula honesta diz **ambos** limites.

:::leve
cor: green
frase: Hoje: pedal sim, portão sem carimbo. Parcial é a frase correta.

:::secao construcao
num: 07
toc: Como foi feito
kicker: A construção
cor: silver
titulo: Entregar o pedal e recusar fingir o portão.
intro: Construído como **freio local** + **playbook** — **não** como API de portal.

:::imagine
cor: silver
cena: Marceneiro entrega pedal e escreve na nota: **portão da rua não incluído**. A nota faz parte da entrega.

:::conceito
fonte: plano
p: ADR **010** (12/out/2026): severidade **pr** entre deny e ask; WON'T explícito — sem API portal, sem officer teatral, **sem** afirmar remote protection. Install always-on: deny ≠ lista vazia; re-install **KEEP** policy local. pii-scan no mesmo ciclo como **vizinha**.

:::caso
fonte: passo
p: Próximo artefato para fechar camada: **confirmação humana** escrita — não mais código de hook.

:::chamada silver | E se eu quiser abrir no disco? | Três tabelas **depois** da leitura leiga. Seção **04** + regra SI §1.3 + ADR 010.

:::tabela
cabecalho: Ordem | Onde abrir | Em português claro
linha: 1 | Seções **01** e **04** deste guia | Pedal vs portão + severidades
linha: 2 | `docs/agent-policies-cheatsheet.md` | Uma página — três estados, bypass
linha: 3 | `docs/governance-playbook.md` | Três policies no portal
linha: 4 | `config/contracts/agent-policies.yaml` | Famílias e severidade
linha: 5 | ADR **010** | pr, playbook, honesty §1.3
linha: 6 | `.cursor/rules/seguranca.mdc` | Produção, PII, ADR destrutivo

:::tabela
cabecalho: Momento | O que acontece
linha: Antes do shell | Hook classifica → deny / pr / ask
linha: Deny + bypass env | Audit stderr; **não** cobre `pr`
linha: Commit | Pre-commit **só** secret
linha: Antes do commit (opcional) | pii-scan no diff
linha: Portal (humano) | Playbook — fora do agente

:::tabela
cabecalho: Não é agent-policies | Onde ir
linha: Task com recibo? | Evidence-gate (cap. 1)
linha: Norma DE no código | Data-check (DE-A002)
linha: Sessão longa | Budget-gate (cap. 7)
linha: Passo arriscado no meio | Reliability-gate (cap. 5)
linha: Prova entrega/franquia | Avaliação (cap. 6)

:::trilho
item: 01 | Base ago/2026 | Deny + ask na sessão
item: 02 | ADR 010 | Pede PR + três estados
item: 03 | Quadro 15/out | Parcial — pedal sem carimbo remoto

:::leve
cor: silver
frase: Entrega o pedal; recusa a história de que o portão já fechou.

:::secao revisao
ritmo: fecho
num: 09
toc: Revisão
kicker: Fechar a visita
cor: red
titulo: Se você recusa a frase falsa, a master class fechou.
intro: Última sessão. Guarde as **três verdades**, use o **+** na checagem, e feche o fluxo. **Não prometa** remoto protegido sem carimbo.

:::cards
item: red | Verdade 01 | Pedal ≠ portão. | Freio local, playbook, remoto — três estados.
item: gold | Verdade 02 | Ordem importa. | Bloqueio, revisão, pergunta — fails diferentes.
item: cyan | Verdade 03 | Três freios. | Segredo, PII no diff, shell — não um hook só.

:::prosa
p: **Desenhe de governança** — Dev Loop do **relatório mensal**:

:::fluxo
item: | accent | 1 | Pedido | Agente sugere apagar volumes Docker
item: hot | red | 2 | Hook | **Deny** — shell não roda
item: | gold | 3 | Humano | Escolhe caminho seguro ou PR
item: | purple | 4 | Commit | Pre-commit checa **segredo** (outro freio)
item: | silver | ↺ | Push | **Portal** só protege se estado **(3)** confirmado

:::chamada red | O que não prometer | “Remoto protegido.” “pii-scan virou githook.” “Bypass abre push que pede PR.” Diagrama verde ≠ confirmação humana.

:::checagem
item: Explicar, com carro e portão, **pedal versus remoto**.
resp: **Pedal** = hook **antes** do shell na **sua** sessão. **Portão** = policy no **servidor** — **não confirmado** neste repo; playbook é manual humano.
item: Ordenar **bloqueio, revisão e pergunta**, com fail de cada um.
resp: **Deny** fail **closed**. **PR** bloqueia sessão; bypass **ignorado**. **Ask** fail **open** — pergunta ou segue se engine cair.
item: Listar **três marcas** que tiram camada de parcial.
resp: Sem push direto no tronco; entrada só por **PR concluído**; revisor **≠** autor — **confirmadas por escrito**.
item: Separar **githook segredo**, **pii-scan** e **agent-policies**.
resp: Segredo **no commit**; PII **no diff** (skill); comando **no shell** (hooks IDE) — três porteiros.
item: Recusar em voz alta que **este remoto está protegido**.
resp: §1.3 + este guia: **(3) remoto aplicado** ausente; `--no-verify` e clone sem hooks contornam local.
item: Dar exemplo no **relatório mensal** de deny vs ask.
resp: `docker compose down -v` → **deny**. `git reset --hard` → **ask** (confirma; engine down pode fail open).
item: O que **HARNESS_ALLOW_DESTRUCTIVE** não faz?
resp: Audit de bypass em deny; **não** cobre severidade **pr**; **não** substitui ADR/humano em produção.

:::linha
item: purple | 13 de agosto | Base | Bloqueio e pergunta na sessão.
item: gold | 12 de outubro | Revisão | Pede PR, playbook, três estados. ADR 010.
item: green | 15 de outubro | Quadro | Parcial — pedal sim, carimbo não.

:::leve
cor: red
frase: Visita honesta: pedal sim, portão sem carimbo — e a ontologia de negócio ainda fora do mapa.
