---
formato: guia
titulo: Loop 6 · Ferramentas
descricao: De MCP sempre ligado a tool-registry + extras sob demanda.
dia: Loop 6 de 7
papel: Tool-registry
rodape: Harness evolution · Ferramentas
fechamento: Dispatch confere; Cursor executa.
fontes: ADR 011, 020 · config/tool_registry/
idioma: pt-BR
perfil: leitura-dark-factory
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: inventario | estudo | sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md
fonte: adr | estudo | docs/adr/020-tools-extras-sob-demanda.md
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

:::secao subida
num: 02
toc: Como subiu
kicker: Antes → depois
cor: accent
titulo: Dispatcher + interruptor MCP.
intro: **Tools** passou de **partial** a **forte** quando o install nasceu com `.mcp.json` vazio e extras só ligam quando a fase pede — ADR 020.

:::imagine
cor: accent
cena: Quadro de disjuntores: context7 e postgres só sobem quando a receita da fase pede aquele forno.

:::conceito
fonte: plano
p: **Antes:** MCPs sempre carregados; validação ad hoc de argumentos.
p: **Depois:** catálogo v1 em contrato; `dispatch` valida schema/teto/escalated sem subir processo; `extras-apply` / `clear-phase` no fim da fase.

:::caso
fonte: inventario
p: Loop SDD: contrato tool-registry → engine → tests → install foundation; ortogonal ao context-builder (lista orienta, hook nega fora da fase).

:::tabela
cabecalho: Antes | Depois | Onde ver
linha: MCP barulho | `mcpServers: {}` no install | `.mcp.json`
linha: Tool sem schema | exit 1/2 fechados | `config/tool_registry/dispatch.py`
linha: Sempre ligado | `clear` zera extras | `config/tool_registry/extras.py`

:::codigo
titulo: extras.py — clear volta ao vazio
lang: python
codigo: |
  # config/tool_registry/extras.py
  def clear(self, dest: Path) -> None:
      _write(dest, {})

:::chamada green | Lembrete | stdout `{"ok": true}` do dispatch **não** executa a tool — só confere.

:::leve
cor: accent
frase: Forte = contrato + interruptor + fase no comando de ligar.

:::secao disco
num: 03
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
linha: Interruptor IDE | `.mcp.json` (nasce `mcpServers: {}`)
linha: Cheatsheet | `docs/tool-registry-cheatsheet.md`

:::codigo
titulo: Trecho · extras só as pedidas (engine real)
lang: python
codigo: |
  # config/tool_registry/extras.py
  def clear(self, dest: Path) -> None:
      _write(dest, {})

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
num: 04
toc: Revisão
kicker: Checklist
cor: green
titulo: Duas perguntas.
intro: Conferir vs executar.

:::checagem
item: O que stdout `{"ok": true}` **não** garante.
item: Onde nasce vazio o `.mcp.json`.

:::leve
cor: green
frase: Registry é recepção, não obra.
