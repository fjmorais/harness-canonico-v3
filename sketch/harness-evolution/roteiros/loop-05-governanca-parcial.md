---
formato: guia
titulo: Loop 5 · Governança
descricao: O que subiu com agent-policies e por que o anel ainda é PARCIAL.
dia: Loop 5 de 7
papel: Governança
rodape: Harness evolution · Governança
fechamento: Pedal local ≠ portão remoto confirmado.
fontes: ADR 010 · agent-policies · governance-playbook
idioma: pt-BR
perfil: leitura-dark-factory
fonte: plano | estudo | sketch/harness-evolution/plan.md
fonte: inventario | estudo | sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md
fonte: adr | estudo | docs/adr/010-governance-reforcada.md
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

:::secao subida
num: 02
toc: Como subiu
kicker: Local sim · remoto não
cor: accent
titulo: Freio de sessão shipado.
intro: Governança **subiu** com agent-policies + playbook + pii-scan — mas o quadro permanece **PARCIAL** até confirmação humana das policies no portal (§1.3).

:::imagine
cor: accent
cena: Pedal de freio novo na garagem — a cancela do condomínio só sobe quando o síndico liga o interfone.

:::conceito
fonte: plano
p: **Antes:** pre-commit só segredo; `DROP`/`git push --force` dependiam de disciplina.
p: **Depois (local):** famílias deny/pr/ask, hooks dual-runtime, seed `.harness/policies/` KEEP, `HARNESS_ALLOW_DESTRUCTIVE` só no deny com audit stderr.

:::caso
fonte: adr
p: ADR 010: severidade `pr` bloqueia na sessão e ignora bypass; fail closed deny / fail open ask. Playbook: `docs/governance-playbook.md`.

:::tabela
cabecalho: Subiu | Ainda falta | Onde ver
linha: Match + guard | Remote aplicado | `config/agent_policies/guard.py`
linha: Hooks Cursor/Claude | Branch protection confirmada | `.cursor/hooks.json`
linha: pii-scan no diff | Não é git hook | `.claude/skills/pii-scan/SKILL.md`

:::codigo
titulo: CLI check — validar manifesto local
lang: bash
codigo: |
  python -m config.agent_policies check
  python -m config.agent_policies generate

:::chamada red | Para forte no quadro | Três policies no Azure DevOps/GitHub + confirmação por escrito — **não confirmado** neste clone.

:::leve
cor: accent
frase: Parcial documentado vale mais que “forte” inventado.

:::secao disco
num: 03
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
num: 04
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
