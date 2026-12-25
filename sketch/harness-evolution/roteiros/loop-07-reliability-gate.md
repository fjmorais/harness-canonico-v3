---
formato: guia
titulo: Loop 7 · Confiabilidade
descricao: Ledger no Dev Loop e perguntas quando o passo arriscado para no meio.
dia: Loop 7 de 7
papel: Reliability-gate
rodape: Harness evolution · Confiabilidade
fechamento: Pendente pergunta — não adivinha.
fontes: ADR 012, 019 · config/reliability_gate/
idioma: pt-BR
perfil: leitura-dark-factory
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: inventario | estudo | sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md
fonte: adr | estudo | docs/adr/019-reliability-pipeline-fluxo.md
---

:::hero
tag: Loop 7 · reliability-gate
eyebrow: Anel Reliability · P1
titulo: Antes retomar
destaque: repetia o estrago.
lede: **Partial:** sessão Dev caía no meio de side effect. Loop 7 shipou **ledger append-only** + `check`/`skip`/`rerun` + breaker de 3× `/validar` (Dev Loop).
citacao: Bilhete na porta — não grava o comando cru.
glosa: **Forte**; sem hook global.
papel: Confiabilidade
lentes: Quem usa `--resume`
limite: Kernel não religa pipeline na nuvem.
ritmo: gold | Imagine | o antes
ritmo: accent | Por dentro | o loop
ritmo: cyan | Na planta | disco + código
ritmo: green | Leve daqui | ressalva

:::secao baixa
num: 01
toc: Classificação baixa
kicker: Antes do loop
cor: red
titulo: Partial — recovery adivinhava.
intro: PROGRESS existia; faltava bilhete **pendente/committed** por passo arriscado.

:::imagine
cor: red
cena: Forno desligado no meio do pão — sem bilhete, o próximo assa tudo de novo.

:::conceito
fonte: plano
p: **Por que baixo:** repetir publish/deploy após crash.
p: **Meta:** `LEDGER_{NOME}.jsonl` ao lado de `PROGRESS_{NOME}.md`; action `ask` quando pending.

:::caso
fonte: inventario
p: Confiabilidade **forte** no inventário; ADR 019 estende ledger a pipeline e fluxo SDD.

:::leve
cor: red
frase: Baixo = “rodar de novo por via das dúvidas”.

:::secao subida
num: 02
toc: Como subiu
kicker: Antes → depois
cor: accent
titulo: Bilhete pending no Dev Loop.
intro: **Reliability** saiu de **partial** para **forte** no escopo Dev Loop: ledger append-only, `ask` quando o passo arriscado ficou `pending`, breaker de três `/validar`.

:::imagine
cor: accent
cena: Forno apagado no meio do pão — bilhete na porta pergunta se continua ou descarta antes de queimar de novo.

:::conceito
fonte: plano
p: **Antes:** `--resume` adivinhava; side effect podia repetir após crash.
p: **Depois:** `check` antes do shell; `record` no exit 0; `decide_check` devolve `ask` + reason `pending`; hash do comando, **não** comando cru (ADR 019).

:::caso
fonte: adr
p: Pipeline e fluxo SDD ganharam cadernos `LEDGER_PIPELINE_` / `LEDGER_FLUXO_` — perguntam se o passo ficou no meio, sem guardar comando inteiro.

:::tabela
cabecalho: Antes | Depois | Onde ver
linha: Retry heroico | `last_status == "pending"` → ask | `config/reliability_gate/decide.py`
linha: Validar infinito | breaker 3 falhas | `config/contracts/reliability-gate.yaml`
linha: Sem hook global | Side effect Dev Loop | `.claude/dev/progress/LEDGER_*.jsonl`

:::codigo
titulo: decide.py — pending
lang: python
codigo: |
  # config/reliability_gate/decide.py — decide_check
  if last_status == "pending":
      return Decision(False, "ask", "pending")

:::chamada gold | Ortogonal | Não chama agent-policies; lock só no check + gravação pending.

:::leve
cor: accent
frase: Forte = pergunta no meio, não automação que repete estrago.

:::secao disco
num: 03
toc: No disco
kicker: O que shipou
cor: gold
titulo: Progresso + caderno de bilhetes.
intro: Pipeline e fluxo SDD têm ledgers próprios (ADR 019).

:::imagine
cor: gold
cena: Bilhete na porta do forno: “assado parou no meio — continuo ou descarto?”

:::conceito
fonte: inventario
p: `check` antes do side effect; `record` no exit; pending devolve `action: ask`.

:::caso
fonte: plano
p: Dev Loop guarda ledger ao lado de `PROGRESS_*.md` — hash do comando, não comando cru.

:::tabela
cabecalho: Peça | Caminho
linha: Contrato | `config/contracts/reliability-gate.yaml`
linha: Engine | `config/reliability_gate/` (`check`, `record`, `skip`, `rerun`)
linha: Dev Loop progresso | `.claude/dev/progress/PROGRESS_{NOME}.md`
linha: Dev Loop ledger | `.claude/dev/progress/LEDGER_{NOME}.jsonl`
linha: Cheatsheet | `docs/reliability-gate-cheatsheet.md`

:::codigo
titulo: Resposta · pending (conceito CLI)
lang: json
codigo: |
  {"ok": false, "action": "ask", "reason": "pending"}

:::codigo
titulo: Linha ledger (forma — sem comando cru)
lang: json
codigo: |
  {"pattern_id":"publish_csv","status":"pending",
   "command_hash":"…","ts":"2026-10-16T14:02:00Z"}

:::chamada green | Classificação hoje | **Forte** — humano responde skip/rerun; três `/validar` vermelhos travam Dev Loop.

:::leve
cor: gold
frase: Confiabilidade forte = pergunta no meio, não heroísmo no retry.

:::secao revisao
ritmo: fecho
num: 04
toc: Revisão
kicker: Checklist
cor: green
titulo: Uma distinção.
intro: PROGRESS vs LEDGER.

:::checagem
item: O que **pending** obriga o executor a fazer.
item: Por que o ledger **não** guarda comando inteiro.

:::leve
cor: green
frase: Bilhete sem secret; pessoa com contexto externo.
