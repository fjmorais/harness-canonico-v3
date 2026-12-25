---
formato: guia
titulo: Loop 1 · Memória
descricao: Por que o anel Memória estava fraco e como o memory-gate elevou a classificação — paths e trechos no disco.
dia: Loop 1 de 7
papel: Memory-gate
rodape: Harness evolution · Memória
fechamento: Lição aprovada no disco vale mais que resumo no chat.
fontes: ADR 006, 013, 017 · config/memory_gate/
idioma: pt-BR
perfil: leitura-dark-factory
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: inventario | estudo | sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md
fonte: adr | estudo | docs/adr/006-kernel-memory-gate.md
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

:::secao subida
num: 02
toc: Como subiu
kicker: Antes → depois
cor: accent
titulo: Do chat ao kernel forte.
intro: O quadro passou de **partial/ausente** a **forte** quando o Loop SDD fechou contrato, engine, testes, seed e wiring — não quando alguém “lembrou melhor” na conversa.

:::imagine
cor: accent
cena: Troca de caderno de anotações soltas por fichário com aba por projeto e carimbo “aprovado” antes de ir para a vitrine.

:::conceito
fonte: plano
p: **Antes:** memória só na sessão — sem JSONL versionado, sem filtro por slug, sem distinção entre rascunho e lição legível no prefetch.
p: **Depois:** `config/memory_gate/` com CLI sem LLM; lição nasce `pending`; prefetch só lê `approved`; extract no ship (fail-soft).

:::caso
fonte: inventario
p: Fases SDD: ADR 006 → contrato → engine → pytest → cheatsheet + `harness-build`/`harness-ship`. Evidência: `tests/memory_gate/` e seed `.harness/memory/` KEEP no install.

:::tabela
cabecalho: Antes | Depois | Onde ver
linha: Repetição entre dias | Prefetch por slug | `prefetch.py`
linha: Tudo no chat | `sessions.jsonl` + `MEMORY.md` | `.harness/memory/`
linha: Sem gate de aprovação | `status` pending/approved | `append.py`

:::codigo
titulo: append.py — status válido e lição quando pending
lang: python
codigo: |
  # config/memory_gate/append.py
  if status not in ("pending", "approved"):
      raise LessonRejected("status inválido")
  if status == "pending" and not lesson.strip():
      raise LessonRejected("lição obrigatória quando status é pending")

:::codigo
titulo: prefetch.py — _readable filtra o JSONL
lang: python
codigo: |
  # config/memory_gate/prefetch.py
  def _readable(payload: dict[str, object]) -> bool:
      status = payload.get("status")
      return status in (None, "", "approved")

:::chamada gold | Loop SDD fechado | Ideia → requisitos → design → implementar → encerrar com wiring nos agents e hook `stop` pedindo extract uma vez.

:::leve
cor: accent
frase: Trecho aqui é gancho — o arquivo inteiro continua nos paths da seção «No disco».

:::secao disco
num: 03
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
num: 04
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
