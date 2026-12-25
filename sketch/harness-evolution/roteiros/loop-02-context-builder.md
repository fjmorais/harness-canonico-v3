---
formato: guia
titulo: Loop 2 · Contexto
descricao: De contexto estático a manifesto por fase e handoff obrigatório — context-builder no disco.
dia: Loop 2 de 7
papel: Context-builder
rodape: Harness evolution · Contexto
fechamento: Handoff ausente é erro — não improviso.
fontes: ADR 007, 013, 016 · config/context_builder/
idioma: pt-BR
perfil: leitura-dark-factory
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: inventario | estudo | sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md
fonte: adr | estudo | docs/adr/007-kernel-context-builder.md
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

:::secao subida
num: 02
toc: Como subiu
kicker: Antes → depois
cor: accent
titulo: De prompt solto a fase com handoff.
intro: O anel **Context** subiu para **forte** quando render/write viraram mecânicos: manifesto por fase, paths que precisam existir, handoff da fase anterior obrigatório, espelho Claude/Cursor.

:::imagine
cor: accent
cena: Lista de compras que só aceita itens que já estão na despensa — se faltou o ingrediente, a receita nem imprime.

:::conceito
fonte: plano
p: **Antes (partial):** contexto diluído em prompts; fase seguinte podia começar sem registro do que decidiu a anterior.
p: **Depois (forte):** `context-manifest.yaml` + `HANDOFF.md`; `RenderRejected` para path ausente ou handoff desatualizado; skill `context-handoff` só roteia o `write`.

:::caso
fonte: adr
p: ADR 007 (kernel) e ADR 013 (gate com fase ativa no hook). Install foundation copia contrato; wiring: enter `render --phase`, exits/ship `write`.

:::tabela
cabecalho: Antes | Depois | Onde ver
linha: KB citada sem existir | `_ensure_listed_files` | `config/context_builder/render.py`
linha: Handoff opcional | `require_previous_handoff` | `config/context_builder/handoff.py`
linha: Só Claude | Espelho se `.cursor/projetos/` | `write_project_file`

:::codigo
titulo: render.py — path ausente
lang: python
codigo: |
  # config/context_builder/render.py — _ensure_listed_files
  if not candidate.is_file():
      raise RenderRejected(f"path ausente: {rel}")

:::codigo
titulo: handoff.py — fase esperada
lang: python
codigo: |
  # config/context_builder/handoff.py
  if found != expected:
      raise RenderRejected(
          f"handoff desatualizado: fase {found}, esperada {expected}"
      )

:::chamada gold | Compressão explícita | `format_manifest` lista kb/skills/tools/sources — nunca cola o corpo dos arquivos.

:::leve
cor: accent
frase: Subiu quando a fase passou a **recusar** mentira de contexto, não quando o prompt ficou maior.

:::secao disco
num: 03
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
  python -m config.context_builder write --slug MEU-SLUG --phase 1 \
    --decisoes "…" --pendencias "…" --arquivos "…" --proximo "…"

:::chamada green | Classificação hoje | **Forte** — handoff obrigatório da fase 1 em diante; Loop 8 ontologia **não** shipou.

:::leve
cor: gold
frase: Contexto forte = mala certa + folha de plantão assinada.

:::secao revisao
ritmo: fecho
num: 04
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
