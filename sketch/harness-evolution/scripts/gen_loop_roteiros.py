#!/usr/bin/env python3
"""Gera roteiros loop-01..07 (conteúdo versionado aqui). Rode uma vez se faltar arquivo."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROTEIROS = ROOT / "roteiros"

COMMON = """idioma: pt-BR
perfil: leitura-dark-factory
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: inventario | estudo | sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md
"""

FILES: dict[str, str] = {}


def _add(name: str, body: str) -> None:
    FILES[name] = body


_add(
    "loop-01-memoria-gate.md",
    """---
formato: guia
titulo: Loop 1 · Memória
descricao: Por que o anel Memória estava fraco e como o memory-gate elevou a classificação — paths e trechos no disco.
dia: Loop 1 de 7
papel: Memory-gate
rodape: Harness evolution · Memória
fechamento: Lição aprovada no disco vale mais que resumo no chat.
fontes: ADR 006, 013, 017 · config/memory_gate/
{COMMON}fonte: adr | estudo | docs/adr/006-kernel-memory-gate.md
---

:::hero
tag: Loop 1 · memory-gate
eyebrow: Anel Memória · P0
titulo: Antes a sessão acabava
destaque: e a lição sumia.
lede: No quadro de evolução, o problema era explícito. **Conhecimento morria na sessão**; projetos multi-dia repetiam o mesmo erro. O Loop 1 shipou o kernel **memory-gate**.
citacao: Rastro no git não é memória — memória é lição no caminho de quem vem depois.
glosa: Hoje o anel está **forte**; aprovação humana continua obrigatória.
papel: Memória
lentes: Quem fecha fluxo SDD
limite: Sem embeddings; exit 0 não prova ausência de PII.
ritmo: gold | Imagine | o antes
ritmo: accent | Por dentro | o loop
ritmo: cyan | Na planta | disco + código
ritmo: green | Leve daqui | ressalva

:::secao baixa
num: 01
toc: Classificação baixa
kicker: Antes do loop
cor: red
titulo: Partial — lição só na conversa.
intro: Em agosto/setembro o harness **registrava** contexto e entregas, mas não tinha hábito mecânico de **propor, aprovar e reler** lições entre sessões.

:::imagine
cor: red
cena: O substituto do cozinheiro queima três fornadas porque ninguém anotou que o forno esquenta mais à esquerda.

:::conceito
fonte: plano
p: **Por que baixo:** sem JSONL + MEMORY aprovado, o agente da terça não lê o que a terça passada aprendeu. O plano Loop 1 delimitou episódico (`.harness/memory/sessions.jsonl`) e semântico (`MEMORY.md`), sem vector DB.
p: **Meta do loop:** prefetch no enter do build, extract no ship, carimbo `aprovar`/`dispensar`, bloqueio de CPF/e-mail conhecidos na gravação.

:::caso
fonte: inventario
p: Evidência de ship: ADR 006, ADR 013 (hooks), ADR 017 (aprovação), pacote `config/memory_gate/`, seed `.harness/memory/` via install.

:::leve
cor: red
frase: Baixo = repetir o mesmo erro com confiança renovada.

:::secao disco
num: 02
toc: No disco
kicker: O que shipou
cor: gold
titulo: Três comandos, dois arquivos, zero LLM.
intro: Tudo abaixo é inspecionável no clone do canônico.

:::imagine
cor: gold
cena: A gaveta da bancada com a ferramenta certa etiquetada — não a caixa inteira da loja.

:::conceito
fonte: inventario
p: O Loop 1 deixou contrato YAML, pacote Python e seed no install. O aluno lê trechos aqui; o repositório guarda o arquivo inteiro.

:::caso
fonte: plano
p: Comece por `config/memory_gate/__main__.py` e o cheatsheet. Os exemplos JSONL abaixo são forma, não dado de produção.

:::tabela
cabecalho: Peça | Caminho
linha: Contrato | `config/contracts/memory-gate.yaml`
linha: Engine | `config/memory_gate/` (`append`, `extract`, `prefetch`, `aprovar`, `dispensar`)
linha: Diário | `.harness/memory/sessions.jsonl`
linha: Resumo | `.harness/memory/MEMORY.md`
linha: Cheatsheet | `docs/memory-gate-cheatsheet.md`

:::codigo
titulo: Trecho · proposta com status (engine real)
lang: python
codigo: |
  # config/memory_gate/append.py — LessonRecord.to_json_line
  payload["run_id"] = self.run_id
  payload["status"] = self.status or "pending"

:::codigo
titulo: Trecho · linha JSONL ilustrativa
lang: json
codigo: |
  {"ts":"2026-10-11T12:00:00+00:00","slug":"meu-projeto",
   "funcionou":"…","falhou":"…","nao_repetir":"…",
   "run_id":"…","status":"pending"}

:::chamada green | Classificação hoje | **Forte** — desde que alguém aprove ou dispense; pendente não entra no prefetch.

:::leve
cor: gold
frase: O kernel grava; a pessoa carimba; o build prefetch só lê aprovado.

:::secao revisao
ritmo: fecho
num: 03
toc: Revisão
kicker: Checklist
cor: green
titulo: Você consegue apontar o mecanismo?
intro: Um path + uma frase.

:::checagem
item: Explicar por que **partial** antes do Loop 1.
item: Citar **dois paths** under `.harness/memory/`.
item: Dizer o que **`status: pending`** impede no prefetch.

:::leve
cor: green
frase: Memória forte = proposta + carimbo + releitura mecânica.
""",
)

_add(
    "loop-02-context-builder.md",
    """---
formato: guia
titulo: Loop 2 · Contexto
descricao: De contexto estático a manifesto por fase e handoff obrigatório — context-builder no disco.
dia: Loop 2 de 7
papel: Context-builder
rodape: Harness evolution · Contexto
fechamento: Handoff ausente é erro — não improviso.
fontes: ADR 007, 013, 016 · config/context_builder/
{COMMON}fonte: adr | estudo | docs/adr/007-kernel-context-builder.md
---

:::hero
tag: Loop 2 · context-builder
eyebrow: Anel Context · P0
titulo: Antes o armário inteiro
destaque: ia para cada viagem.
lede: **Partial:** rules e KBs “always on”; sessões longas degradavam. O Loop 2 shipou **write / select / compress / isolate** via `context_builder` — sem LLM no mount.
citacao: O menu do IDE mostra tudo; o hook nega o que a fase não pediu.
glosa: Anel **forte**; ontologia Loop 8 continua ausente.
papel: Contexto
lentes: Quem monta pacote de fase
limite: Lista de tools orienta — não esconde o catálogo.
ritmo: gold | Imagine | o antes
ritmo: accent | Por dentro | o loop
ritmo: cyan | Na planta | disco + código
ritmo: green | Leve daqui | ressalva

:::secao baixa
num: 01
toc: Classificação baixa
kicker: Antes do loop
cor: red
titulo: Partial — contexto estático.
intro: O deck de setembro já pedia manifesto por fase; o código ainda não montava pacote nem exigia passagem.

:::imagine
cor: red
cena: Viajar levando o armário inteiro porque ninguém fez a lista do que a viagem pede.

:::conceito
fonte: plano
p: **Por que baixo:** agente recebia repositório + rules inteiras; fase anterior existia só na memória do chat.
p: **Meta:** `HANDOFF.md` por fase; `render --phase N` exige handoff da fase N-1; `context-manifest.yaml` lista KB/skills/tools.

:::caso
fonte: inventario
p: O inventário de outubro marca Contexto **forte** após este loop — contraste com o diagnóstico “partial” do deck anterior.

:::leve
cor: red
frase: Baixo = distração com arquivo que não importa nesta fase.

:::secao disco
num: 02
toc: No disco
kicker: O que shipou
cor: gold
titulo: Manifesto + plantão por slug.
intro: Paths espelham em `.cursor/projetos/{slug}/` quando a pasta existe.

:::imagine
cor: gold
cena: Mala de viagem com lista colada na tampa: só entra o que a fase pediu.

:::conceito
fonte: inventario
p: `render` monta o manifesto; `write` grava handoff. Fase ativa em `.harness/context/` orienta o hook de negação.

:::caso
fonte: plano
p: Abra `config/context_builder/write.py` no clone quando quiser ver validação de fase e substituição de `## Context`.

:::tabela
cabecalho: Peça | Caminho
linha: Contrato fases 0–4 | `config/contracts/context-builder.yaml`
linha: Engine | `config/context_builder/` (`render`, `write`)
linha: Manifesto | `.claude/projetos/{slug}/context-manifest.yaml`
linha: Handoff | `.claude/projetos/{slug}/HANDOFF.md`
linha: Histórico | `.claude/projetos/{slug}/HANDOFF-HISTORICO.md`
linha: Fase ativa (local) | `.harness/context/active-phase`

:::codigo
titulo: Trecho · render recusa sem handoff (conceito)
lang: python
codigo: |
  # config/context_builder/render.py
  class RenderRejected(ValueError):
      # Render recusado antes de gravar o manifesto.

:::codigo
titulo: CLI · gravar plantão (real)
lang: bash
codigo: |
  python -m config.context_builder write --slug MEU-SLUG --phase 1 \\
    --decisoes "…" --pendencias "…" --arquivos "…" --proximo "…"

:::chamada green | Classificação hoje | **Forte** — handoff obrigatório da fase 1 em diante; Loop 8 ontologia **não** shipou.

:::leve
cor: gold
frase: Contexto forte = mala certa + folha de plantão assinada.

:::secao revisao
ritmo: fecho
num: 03
toc: Revisão
kicker: Checklist
cor: green
titulo: Mecanismo, não slogan.
intro: Aponte um arquivo.

:::checagem
item: Diferenciar **manifesto** e **HANDOFF**.
item: Explicar por que o IDE ainda **lista** todas as tools.

:::leve
cor: green
frase: Select no YAML; deny no hook — duas camadas.
""",
)

_add(
    "loop-03-eval-gate.md",
    """---
formato: guia
titulo: Loop 3 · Avaliação
descricao: De gate verde cego a eval-gate no fechamento — expect lacrado e ship-gate.
dia: Loop 3 de 7
papel: Eval-gate
rodape: Harness evolution · Avaliação
fechamento: Gabarito lacrado; código mudou → prova de novo.
fontes: ADR 008, 014, 018 · config/eval_gate/ · tests/eval_golden/
{COMMON}fonte: adr | estudo | docs/adr/018-eval-forte.md
---

:::hero
tag: Loop 3 · eval-gate
eyebrow: Anel Evaluation · P0
titulo: Antes pytest verde
destaque: não provava o harness.
lede: **Partial/fraco:** mudança no framework sem regressão mecânica. Loop 3 shipou **eval offline** + **ship-gate** no fechamento (ADR 018).
citacao: O judge opina; o expect decide.
glosa: **Forte**; eval-judge continua fail-soft.
papel: Avaliação
lentes: Quem faz ship no canônico
limite: Casos golden só no canônico — não vão no install.
ritmo: gold | Imagine | o antes
ritmo: accent | Por dentro | o loop
ritmo: cyan | Na planta | disco + código
ritmo: green | Leve daqui | ressalva

:::secao baixa
num: 01
toc: Classificação baixa
kicker: Antes do loop
cor: red
titulo: Partial — verde ≠ regressão do harness.
intro: Evidence-gate prova **tarefa**; faltava prova de que o **framework** ainda se comporta.

:::imagine
cor: red
cena: Reformar a escola e só testar a lousa nova — ninguém refaz a prova de fogo do edifício.

:::conceito
fonte: plano
p: **Por que baixo:** alterar agent/contrato sem suíte golden; ship confiava em pytest global e revisão soft.
p: **Meta:** `tests/eval_golden/`; `python -m config.eval_gate run`; fechamento bloqueia resultado ausente, **stale** ou divergente.

:::caso
fonte: inventario
p: ADR 018 amarra o fechamento ao `ship-gate`; avaliação entrou como **forte** no quadro out/2026.

:::leve
cor: red
frase: Baixo = evoluir o harness sem juiz repetível.

:::secao disco
num: 02
toc: No disco
kicker: O que shipou
cor: gold
titulo: Expect é o pino.
intro: Mudar expect exige `tests/eval_golden/expect-approvals.json`.

:::imagine
cor: gold
cena: Prova de recuperação: mesmas perguntas, mesmas respostas esperadas, antes de liberar a sala.

:::conceito
fonte: inventario
p: `run` compara saída real ao golden; `ship-gate` só aceita prova presente e fresca no fechamento.

:::caso
fonte: plano
p: Leia `config/eval_gate/ship_gate.py` — `decision_for_close` é função pura, sem rede.

:::tabela
cabecalho: Peça | Caminho
linha: Contrato | `config/contracts/eval-gate.yaml`
linha: Engine | `config/eval_gate/` (`run`, `report`, `ship-gate`)
linha: Casos | `tests/eval_golden/{{rubrica}}/{{id}}/`
linha: Aprovações expect | `tests/eval_golden/expect-approvals.json`
linha: Last run (local) | `.harness/eval-gate/last-run.json` (gitignored)
linha: Agent judge | `.claude/agents/workflow/eval-judge.md`

:::codigo
titulo: Trecho · fechamento bloqueia prova ausente/antiga
lang: python
codigo: |
  # config/eval_gate/ship_gate.py — decision_for_close
  if not present:
      return CloseDecision("block", "not_run")
  if not fresh:
      return CloseDecision("block", "stale")

:::codigo
titulo: CLI · rodar suíte (real)
lang: bash
codigo: |
  python -m config.eval_gate run
  python -m config.eval_gate report

:::chamada green | Classificação hoje | **Forte** — ship exige prova fresca; waiver não cobre ausente/stale.

:::leve
cor: gold
frase: Avaliação forte = gabarito + hash + fechamento que recusa velho.

:::secao revisao
ritmo: fecho
num: 03
toc: Revisão
kicker: Checklist
cor: green
titulo: Três estados do ship.
intro: present · fresh · matched.

:::checagem
item: Separar **evidence-gate** (task) e **eval-gate** (framework).
item: Dizer o que **`stale`** significa.

:::leve
cor: green
frase: Judge soft; expect hard.
""",
)

_add(
    "loop-04-custo-ausente.md",
    """---
formato: guia
titulo: Loop 4 · Custo
descricao: Por que o anel Cost permanece AUSENTE no quadro mesmo com budget-gate shipado.
dia: Loop 4 de 7
papel: Budget-gate
rodape: Harness evolution · Custo
fechamento: Taxímetro local ≠ billing; ausente ≠ inexistente.
fontes: ADR 009, 015 · config/budget_gate/
{COMMON}fonte: adr | estudo | docs/adr/009-kernel-budget-gate.md
---

:::hero
tag: Loop 4 · budget-gate
eyebrow: Anel Cost · classificação especial
titulo: O código existe.
destaque: O quadro diz ausente.
lede: Loop 4 **shipou** contador local (turnos/minutos). O quadro de evolução mantém Cost como **AUSENTE** — **fora da fila** de evolução de qualidade, não “não implementado”.
citacao: Ausente no quadro é decisão de prioridade, não bug.
glosa: Master class cap. 07 detalha tetos e `.harness/budget/`.
papel: Custo
lentes: Quem lê plano vs código
limite: Fail-open; não há billing cloud.
ritmo: gold | Imagine | o antes
ritmo: accent | Por dentro | o loop
ritmo: cyan | Na planta | disco + código
ritmo: green | Leve daqui | ressalva

:::secao baixa
num: 01
toc: Por que “baixo”
kicker: Antes do loop
cor: red
titulo: Ausente — sessão longa sem limite visível.
intro: Antes não havia contador; hoje há kernel, mas o **anel não entra** na meta “forte” do mapa out/2026.

:::imagine
cor: red
cena: Correr maratona sem marcador de volta — só descobre no fim que passou do limite.

:::conceito
fonte: plano
p: **Por que classificação baixa/ausente:** o plano declara Loop 4 **P1** e diz explicitamente que o contador **não entra na fila** de evolução agora. Não mede dólar/token de API — só esforço local.
p: **O que shipou mesmo assim:** hook soft-warning + ask no teto; estado em `.harness/budget/`.

:::caso
fonte: inventario
p: README e inventário repetem Cost **ausente** enquanto `config/budget_gate/` já existe — leia os dois juntos.

:::leve
cor: red
frase: Ausente = fora do scorecard de anéis, não “faltou commit”.

:::secao disco
num: 02
toc: No disco
kicker: O que shipou
cor: gold
titulo: O kernel está aqui.
intro: Contrato 320/480 sessão e 560/960 slug (código — ver ADR 009).

:::imagine
cor: gold
cena: Hodômetro no painel: avisa antes do fim do tanque, mas não paga a conta na bomba.

:::conceito
fonte: inventario
p: `budget_gate` soma turnos e minutos em JSON gitignored; hook avisa e pergunta no teto — fail-open.

:::caso
fonte: plano
p: O quadro marca Cost **ausente** porque o plano não promoveu este anel a meta “forte” — leia Loop 4 como exceção honesta.

:::tabela
cabecalho: Peça | Caminho
linha: Contrato | `config/contracts/budget-gate.yaml`
linha: Engine | `config/budget_gate/` (`check`, `status`, `allow-once`)
linha: Estado | `.harness/budget/session.json`, `slugs/{{slug}}.json`, `allow-once`
linha: Cheatsheet | `docs/budget-gate-cheatsheet.md`

:::codigo
titulo: Trecho · ledger sessão (ilustrativo)
lang: json
codigo: |
  {{"started_at":"2026-10-16T18:00:00Z","turns":42,"minutes":55}}

:::chamada gold | Classificação hoje | **Ausente** no quadro · **Shipado** no repo — leia cap. 07 master class para uso.

:::leve
cor: gold
frase: Implementado ≠ promovido a anel forte no mapa.

:::secao revisao
ritmo: fecho
num: 03
toc: Revisão
kicker: Checklist
cor: green
titulo: Não confundir.
intro: Duas perguntas.

:::checagem
item: Explicar **ausente** vs **código inexistente**.
item: Citar um path under `.harness/budget/`.

:::leve
cor: green
frase: Quadro prioriza; código espera.
""",
)

_add(
    "loop-05-governanca-parcial.md",
    """---
formato: guia
titulo: Loop 5 · Governança
descricao: O que subiu com agent-policies e por que o anel ainda é PARCIAL.
dia: Loop 5 de 7
papel: Governança
rodape: Harness evolution · Governança
fechamento: Pedal local ≠ portão remoto confirmado.
fontes: ADR 010 · agent-policies · governance-playbook
{COMMON}fonte: adr | estudo | docs/adr/010-governance-reforcada.md
---

:::hero
tag: Loop 5 · governance
eyebrow: Anel Governance · P1
titulo: Antes só segredo
destaque: no commit.
lede: Loop 5 shipou **freio de sessão** (`deny`/`pr`/`ask`), playbook de portal e skill **pii-scan** no diff. Classificação: **PARCIAL** — remote deste repo **não confirmado** (§1.3).
citacao: Três estados: freio local · playbook · remote aplicado.
glosa: Bypass consciente não substitui ADR em produção.
papel: Governança
lentes: Quem opera Azure DevOps
limite: Agente não liga policy no portal.
ritmo: gold | Imagine | o antes
ritmo: accent | Por dentro | o loop
ritmo: cyan | Na planta | disco + código
ritmo: green | Leve daqui | ressalva

:::secao baixa
num: 01
toc: Classificação baixa
kicker: Antes do loop
cor: red
titulo: Partial — gates locais contornáveis.
intro: Pre-commit só segredo; shell destrutivo dependia de boa vontade.

:::imagine
cor: red
cena: Porta com cadeado bonito na maçaneta interna — quem entra pela janela não passa por ela.

:::conceito
fonte: plano
p: **Por que ainda parcial:** faltam três confirmações humanas no portal (push direto off, PR obrigatório, revisor ≠ autor). `--no-verify` e clone sem hooks contornam freio local.
p: **O que subiu:** `config/contracts/agent-policies.yaml`, engine `config/agent_policies/`, hooks dual, severidade `pr`, playbook `docs/governance-playbook.md`.

:::caso
fonte: inventario
p: Governança **parcial** no quadro — freio local shipado; remote deste repositório **não confirmado** (§1.3).

:::leve
cor: red
frase: Parcial = pedal funciona; cancela remoto ainda não carimbado.

:::secao disco
num: 02
toc: No disco
kicker: O que shipou
cor: gold
titulo: Contrato + manifesto + hooks.
intro: `pii-scan` **não** é git hook.

:::imagine
cor: gold
cena: Pedal de freio que funciona na garagem; a cancela do prédio ainda depende do síndico ligar.

:::conceito
fonte: inventario
p: `python -m config.agent_policies check` valida padrões; hooks Cursor/Claude aplicam na sessão.

:::caso
fonte: plano
p: Playbook em `docs/governance-playbook.md` descreve o que só humano liga no portal — §1.3 três estados.

:::tabela
cabecalho: Peça | Caminho
linha: Contrato | `config/contracts/agent-policies.yaml`
linha: Engine | `config/agent_policies/` · CLI `python -m config.agent_policies check`
linha: Seed projeto | `.harness/policies/` (install KEEP)
linha: Hooks Cursor | `.cursor/hooks.json`, `.cursor/hooks/`
linha: Playbook | `docs/governance-playbook.md`
linha: PII diff | `.claude/skills/pii-scan/SKILL.md`

:::codigo
titulo: Trecho · severidades (conceito YAML)
lang: yaml
codigo: |
  # agent-policies.yaml — ordem de precedência
  # deny-hard → pr → ask

:::chamada gold | Para subir a forte | Humano liga policies no portal + confirma por escrito (este repo: **não confirmado**).

:::leve
cor: gold
frase: Governança honesta nomeia a garagem sem tranca.

:::secao revisao
ritmo: fecho
num: 03
toc: Revisão
kicker: Checklist
cor: green
titulo: Três freios.
intro: Segredo · PII diff · shell.

:::checagem
item: Listar **três estados** §1.3.
item: Dizer por que **pii-scan** ≠ pre-commit hook.

:::leve
cor: green
frase: Parcial documentado > forte inventado.
""",
)

_add(
    "loop-06-tool-registry.md",
    """---
formato: guia
titulo: Loop 6 · Ferramentas
descricao: De MCP sempre ligado a tool-registry + extras sob demanda.
dia: Loop 6 de 7
papel: Tool-registry
rodape: Harness evolution · Ferramentas
fechamento: Dispatch confere; Cursor executa.
fontes: ADR 011, 020 · config/tool_registry/
{COMMON}fonte: adr | estudo | docs/adr/020-tools-extras-sob-demanda.md
---

:::hero
tag: Loop 6 · tool-registry
eyebrow: Anel Tools · P1
titulo: Antes a oficina
destaque: com tudo ligado na tomada.
lede: **Partial:** MCPs carregados demais; tools sem contrato único. Loop 6 shipou **dispatcher local** + `.mcp.json` vazio + `extras-apply`/`clear-phase` (ADR 020).
citacao: ok: true não significa que a tool rodou.
glosa: **Forte** no quadro out/2026.
papel: Ferramentas
lentes: Quem liga context7/postgres
limite: Registry não sobe processo.
ritmo: gold | Imagine | o antes
ritmo: accent | Por dentro | o loop
ritmo: cyan | Na planta | disco + código
ritmo: green | Leve daqui | ressalva

:::secao baixa
num: 01
toc: Classificação baixa
kicker: Antes do loop
cor: red
titulo: Partial — ruído e portas abertas.
intro: context7 e postgres vinham ligados; agente via tools fora da fase.

:::imagine
cor: red
cena: Oficina com todas as tomadas ocupadas desde o dia anterior — ruído antes de começar o trabalho.

:::conceito
fonte: plano
p: **Por que baixo:** excesso de integração + validação ad hoc.
p: **Meta:** catálogo v1; `dispatch` com exits 0/1/2; extras só quando context-builder pede.

:::caso
fonte: inventario
p: Ferramentas **forte** no quadro; ADR 020 documenta `.mcp.json` vazio no install.

:::leve
cor: red
frase: Baixo = ferramenta visível antes de ser necessária.

:::secao disco
num: 02
toc: No disco
kicker: O que shipou
cor: gold
titulo: Catálogo + interruptor MCP.
intro: Catálogo MCP: `config/tool_registry/mcp_catalog.json` (Cursor não lê direto).

:::imagine
cor: gold
cena: Quadro de disjuntores: só sobe a chave da fase que pediu luz.

:::conceito
fonte: inventario
p: `dispatch` valida schema; `extras-apply` grava `.mcp.json`; `clear-phase` desliga.

:::caso
fonte: plano
p: Trecho de `extras.py` abaixo mostra `clear` voltando ao `{}` — espelho do ADR 020.

:::tabela
cabecalho: Peça | Caminho
linha: Contrato | `config/contracts/tool-registry.yaml`
linha: Engine | `config/tool_registry/` (`dispatch`, `extras-apply`, `extras-clear`)
linha: Interruptor IDE | `.mcp.json` (nasce `mcpServers: {{}}`)
linha: Cheatsheet | `docs/tool-registry-cheatsheet.md`

:::codigo
titulo: Trecho · extras só as pedidas (engine real)
lang: python
codigo: |
  # config/tool_registry/extras.py
  def clear(self, dest: Path) -> None:
      _write(dest, {{}})

:::codigo
titulo: CLI · ligar só context7 (real)
lang: bash
codigo: |
  python -m config.tool_registry extras-apply --tools context7 --dest .mcp.json

:::chamada green | Classificação hoje | **Forte** — integração desliga no `clear-phase`.

:::leve
cor: gold
frase: Ferramentas fortes = contrato + interruptor + fase no comando.

:::secao revisao
ritmo: fecho
num: 03
toc: Revisão
kicker: Checklist
cor: green
titulo: Duas perguntas.
intro: Conferir vs executar.

:::checagem
item: O que stdout `{{"ok": true}}` **não** garante.
item: Onde nasce vazio o `.mcp.json`.

:::leve
cor: green
frase: Registry é recepção, não obra.
""",
)

_add(
    "loop-07-reliability-gate.md",
    """---
formato: guia
titulo: Loop 7 · Confiabilidade
descricao: Ledger no Dev Loop e perguntas quando o passo arriscado para no meio.
dia: Loop 7 de 7
papel: Reliability-gate
rodape: Harness evolution · Confiabilidade
fechamento: Pendente pergunta — não adivinha.
fontes: ADR 012, 019 · config/reliability_gate/
{COMMON}fonte: adr | estudo | docs/adr/019-reliability-pipeline-fluxo.md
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
p: **Meta:** `LEDGER_{{NOME}}.jsonl` ao lado de `PROGRESS_{{NOME}}.md`; action `ask` quando pending.

:::caso
fonte: inventario
p: Confiabilidade **forte** no inventário; ADR 019 estende ledger a pipeline e fluxo SDD.

:::leve
cor: red
frase: Baixo = “rodar de novo por via das dúvidas”.

:::secao disco
num: 02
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
linha: Dev Loop progresso | `.claude/dev/progress/PROGRESS_{{NOME}}.md`
linha: Dev Loop ledger | `.claude/dev/progress/LEDGER_{{NOME}}.jsonl`
linha: Cheatsheet | `docs/reliability-gate-cheatsheet.md`

:::codigo
titulo: Resposta · pending (conceito CLI)
lang: json
codigo: |
  {{"ok": false, "action": "ask", "reason": "pending"}}

:::codigo
titulo: Linha ledger (forma — sem comando cru)
lang: json
codigo: |
  {{"pattern_id":"publish_csv","status":"pending",
   "command_hash":"…","ts":"2026-10-16T14:02:00Z"}}

:::chamada green | Classificação hoje | **Forte** — humano responde skip/rerun; três `/validar` vermelhos travam Dev Loop.

:::leve
cor: gold
frase: Confiabilidade forte = pergunta no meio, não heroísmo no retry.

:::secao revisao
ritmo: fecho
num: 03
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
""",
)


def main() -> None:
    ROTEIROS.mkdir(parents=True, exist_ok=True)
    for name, body in FILES.items():
        path = ROTEIROS / name
        text = body.replace("{COMMON}", COMMON).replace("{{", "{").replace("}}", "}")
        path.write_text(text, encoding="utf-8")
        print("wrote", path.name)


if __name__ == "__main__":
    main()
