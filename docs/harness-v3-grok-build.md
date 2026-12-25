# Guia de agentes: Harness V3 no Grok Build

Este guia monta uma equipe de agentes com o [Grok Build](https://x.ai/cli) (CLI `grok`, da
xAI) e leva um caso de uso real do início ao fim com a V3. O Grok cria uma worktree Git por
sessão com `grok -w`. A V3 cuida do contrato, das assinaturas, da prova e do aceite.

Há guias com o mesmo caso de uso para o [Orca](harness-v3-orca.md) e para o
[Hermes](harness-v3-hermes.md). Cada guia é independente: escolha uma ferramenta.

Leia antes o [guia de uso da V3](harness-v3-guia.md), principalmente as seções 4 (validação),
6 (conceitos) e 8 (modos de autonomia).

> **O que foi verificado.** O lado da V3 deste caso de uso foi executado de ponta a ponta num
> projeto Git descartável em 2026-12-24: intenção, requisitos, design, plano, duas worktrees
> em paralelo, entrega, aceite, conferência, merge, tarefa dependente, `settled` e `audit`.
> As saídas abaixo vêm dessa execução, e o fluxo roda como teste automatizado em
> `tests/factory/test_orca_helpers.py`, que também confere que o plano deste guia é o plano
> testado. As opções do `grok` vêm de `grok --help`, `grok worktree --help` e `grok inspect`
> na versão 2.0.13, nesta máquina, e da documentação em docs.grok.com. Em 2026-12-24 o caso
> rodou com o Grok de verdade, sem interface, até a primeira entrega (seção 13.5). As sessões
> interativas descritas nos passos não foram executadas.
> Confira as opções com `grok --help` na sua versão.

## Sumário

1. [O caso de uso](#1-o-caso-de-uso)
2. [A equipe de agentes](#2-a-equipe-de-agentes)
3. [Regras de ouro](#3-regras-de-ouro)
4. [Pré-requisitos](#4-pré-requisitos)
5. [Preparação (uma vez por projeto)](#5-preparação-uma-vez-por-projeto)
6. [Passo 1: você abre a intenção](#6-passo-1-você-abre-a-intenção)
7. [Passo 2: o coordenador planeja e escreve os briefs](#7-passo-2-o-coordenador-planeja-e-escreve-os-briefs)
8. [Passo 3: você abre os workers](#8-passo-3-você-abre-os-workers)
9. [Passo 4: os workers implementam e entregam](#9-passo-4-os-workers-implementam-e-entregam)
10. [Passo 5: você revisa e aceita](#10-passo-5-você-revisa-e-aceita)
11. [Passo 6: integração](#11-passo-6-integração)
12. [Passo 7: a tarefa dependente e o fechamento](#12-passo-7-a-tarefa-dependente-e-o-fechamento)
13. [Variantes](#13-variantes)
14. [Segurança e limites](#14-segurança-e-limites)
15. [Solução de problemas](#15-solução-de-problemas)

---

## 1. O caso de uso

**Iniciativa `textkit-01`:** criar um pacote Python `textkit` com duas funções e a
documentação de uso.

| Tarefa | Quem faz | Arquivos (e só eles) | Depende de | Prova na V3 |
|---|---|---|---|---|
| `slug` | worker-1 | `textkit/slug.py`, `tests/test_slug.py` | — | `unittest` do teste |
| `palavras` | worker-2 | `textkit/palavras.py`, `tests/test_palavras.py` | — | `unittest` do teste |
| `leia-me` | worker-1 | `docs/textkit.md` | `slug`, `palavras` | `grep` por `contar_palavras` |

```text
                       Você (owner) ── confirma a intenção, abre os workers, integra
                       Revisor (reviewer) ── aceita cada entrega
                                   │
   ┌───────────────────────────────┴──────────────────────────────┐
   │ Checkout principal (HARNESS_ROOT) ── estado da V3             │
   │ Terminal 1: grok (coordenador) ── requisitos, design, plano,  │
   │             briefs dos workers                                │
   └───────┬──────────────────────────────────────┬───────────────┘
           │ grok -w textkit-slug                 │ grok -w textkit-palavras
           ▼                                      ▼
   Terminal 2: worker-1                    Terminal 3: worker-2
   implementa → testa → entregar           implementa → testa → entregar
           │                                      │
           └────────── aceite → merge ────────────┘
                              │
                              ▼
               Terminal 2: grok -w textkit-leia-me (worker-1)
```

O Grok não tem um painel de orquestração entre sessões como o Orca. O coordenador planeja e
escreve um brief por tarefa. Você abre cada worker num terminal, com o brief dele.

## 2. A equipe de agentes

| Agente | Ator na V3 | Papel | Onde roda | Chave |
|---|---|---|---|---|
| Você | `owner` | `human` | Seu terminal | `~/.ssh/harness-owner` (com senha) |
| Revisor | `reviewer` | `human` | Terminal do revisor (pode ser você) | `~/.ssh/harness-reviewer` (com senha) |
| Coordenador | `coordenador` | `planner` | `grok` no checkout principal | `~/.harness-agentes/coordenador` |
| Worker 1 | `worker-1` | `worker` | `grok -w` numa worktree | `~/.harness-agentes/worker-1` |
| Worker 2 | `worker-2` | `worker` | `grok -w` noutra worktree | `~/.harness-agentes/worker-2` |

Cada agente é uma sessão separada do Grok, com o seu ator e a sua chave.

### Ficha: coordenador

- **Missão:** transformar a intenção confirmada em requisitos, design, plano e um brief por
  tarefa, e acompanhar até `settled`.
- **Pode:** ler o estado (`next`, `inspect`), registrar artefatos (`record`), enviar o plano
  (`plan`), escrever os briefs em `docs/textkit-01/agentes/`, avisar o revisor.
- **Não pode:** assinar `confirm`, `approve`, `authorize`, `accept`, `reject` ou `handoff`;
  usar chaves de pessoas; editar os arquivos das tarefas; fazer commit, push ou merge.

### Ficha: worker

- **Missão:** implementar só os arquivos da tarefa, testar e entregar pela V3.
- **Pode:** editar os `paths` da tarefa na própria worktree, rodar os testes, chamar
  `scripts/v3-agente entregar` com o próprio ator.
- **Não pode:** tocar em arquivos fora dos `paths`, aceitar a própria entrega (a V3 recusa),
  usar chaves de pessoas, fazer commit, push ou merge.

### Fichas: você e o revisor

- **Você:** abre e confirma a intenção, abre os workers, integra (commit, pull request,
  merge) e encerra.
- **Revisor:** confere a proposta e a prova de cada tarefa e assina `accept` ou `reject`. Não
  pode ser um worker da tarefa.

## 3. Regras de ouro

1. **Toda chamada à V3 roda no checkout principal.** As assinaturas incluem o caminho
   absoluto do projeto. Nas worktrees, `scripts/v3-agente` chama a V3 no checkout principal
   indicado por `HARNESS_ROOT`.
   Apesar do nome, o script serve para qualquer agente de terminal.
2. **Programe primeiro, reserve no fim.** A reserva (`claim`) vence em 15 minutos e precisa
   de horário com no máximo 120 segundos. `scripts/v3-agente entregar` reserva, executa e envia
   em sequência.
3. **A proposta é exatamente o `paths` da tarefa.**
4. **Um ator e uma chave por agente.** O Grok nunca recebe uma chave privada humana.
5. **Decisões humanas ficam com pessoas:** `confirm`, `approve`, `authorize`, `accept`,
   `reject`, `handoff`, commit, push, pull request e merge.
6. **Aprovação de ferramentas ligada.** Abra o Grok com `--permission-mode default`. Evite
   `--always-approve`, `dontAsk` e `bypassPermissions`.
7. **Produção nunca.**

## 4. Pré-requisitos

- Projeto num repositório Git com pelo menos um commit, com a V3 instalada e
  `python3 -m config.factory doctor` saindo 0 (guia de uso, seções 3 e 4). O instalador
  entrega `scripts/v3-agente` e `scripts/v3-orca.sh`.
- Grok Build instalado e autenticado (`grok login`; confira com `grok whoami`).
- Python 3.11+, OpenSSH 8.1+ e o sandbox nativo da V3 (macOS `sandbox-exec`, Linux `bwrap`).
- A prova das tarefas do exemplo roda com o Python do sistema (`/usr/bin/python3`). Por isso o
  código usa só a biblioteca padrão e sintaxe compatível com Python 3.9.

## 5. Preparação (uma vez por projeto)

### 5.1 Chaves dos agentes

Fora do repositório e sem senha, porque o agente assina sem intervenção. Por isso servem só
para `planner` e `worker`:

```bash
mkdir -p ~/.harness-agentes && chmod 700 ~/.harness-agentes
for ator in coordenador worker-1 worker-2; do
  ssh-keygen -q -t ed25519 -N "" -C "" -f ~/.harness-agentes/$ator
done
```

### 5.2 Cadastro e política

Cadastre os cinco atores da seção 2 com `python3 -m config.factory configure` (informe os
`.pub`). Num cadastro existente, o responsável acrescenta os atores em
`.harness/factory-trust.json`. A política precisa permitir o modo C:

```json
{"targets": {"workspace": "local"}, "max_mode": "C", "acceptance": "human"}
```

```bash
python3 -m config.factory doctor     # "configured": true, "issues": []
```

### 5.3 Confiar na pasta do projeto

O Grok só carrega as instruções do projeto e os hooks depois que você confia na pasta. Num
projeto ainda não confiado, `grok inspect` mostra:

```text
Project trusted: no
Project Instructions (None)
Hooks ... [an interactive session waits for folder trust]
```

Abra uma sessão interativa uma vez na raiz do projeto, aceite a confiança e confira:

```bash
cd /caminho/do/projeto
grok              # aceite a confiança e saia
grok inspect      # ou grok inspect --json
```

Espere `Project trusted: yes`, o `AGENTS.md` (ou o `CLAUDE.md`) em **Project Instructions** e
os hooks do projeto. A compatibilidade com a pasta `.claude/` vem ligada por padrão (seção
**Harness Compatibility** do `inspect`), então os hooks da V3 em `.claude/settings.json`, como
o freio de comandos destrutivos, devem aparecer. **Confirme na sua máquina:** isso não foi
observado aqui, porque a pasta de teste não foi confiada.

### 5.4 Regras do projeto para o Grok

O `AGENTS.md` já traz a orientação da V3. Para reforçar as fichas da seção 2 em todas as
sessões do Grok, crie `.grok/rules/harness-v3.md`:

```markdown
# Harness V3: equipe de agentes

- Siga a sua ficha em docs/harness-v3-grok-build.md, seção 2.
- Chame a V3 só por scripts/v3-agente, com o seu ator.
- Nunca assine confirm, approve, authorize, accept, reject ou handoff.
- Nunca use chaves privadas de pessoas.
- Não faça commit, push nem merge.
- Não escreva nem exclua em produção.
```

Em `.grok/config.toml`, libere os comandos dos agentes e bloqueie os que só pessoas executam:

```toml
[permission]
allow = [
  "Bash(scripts/v3-agente *)",
  "Bash(/usr/bin/python3 -m unittest *)",
]
deny = [
  "Bash(git commit*)",
  "Bash(git push*)",
  "Bash(git merge*)",
  "Bash(git reset*)",
]
```

`scripts/v3-agente` é a porta única dos agentes para a V3: ele só oferece operações de
`planner` e `worker` (`next`, `inspect`, `registrar`, `planejar`, `entregar`, `conferir`) e
encontra a chave do ator em `$HARNESS_AGENT_KEYS/<ator>`. Por isso uma única regra `allow`
cobre tudo o que os agentes fazem na V3, sem liberar o shell em geral. `deny` prevalece sobre
`allow`. Versione o arquivo para que ele valha também nas worktrees, e confira com
`grok inspect` que as regras foram carregadas.

### 5.5 Variáveis de ambiente

Em cada terminal que vai abrir um agente (ou no seu perfil do shell):

```bash
export HARNESS_ROOT=/caminho/absoluto/do/checkout-principal
export HARNESS_AGENT_KEYS=$HOME/.harness-agentes
export HARNESS_SLUG=textkit-01
```

## 6. Passo 1: você abre a intenção

No seu terminal, no checkout principal:

```bash
cd "$HARNESS_ROOT"
python3 -m config.factory propose textkit-01 '{"goal":"Criar o pacote textkit com slugify, contagem de palavras e documentação","environment":"local","target":"workspace","effect":"write","si":"A","risk":"low","scope":"project","autonomy":"C"}'
```

```json
{"ok": true, "slug": "textkit-01", "next": {"action": "confirm"}, "decision": {"recommended": "sdd", "effective": "C", "risk": "low", "acceptance": "human", "external_only": false}}
```

A V3 recomenda a rota `sdd` (requisitos e design antes do plano) e o modo efetivo `C`.
Confirme com a sua chave (atalho `assinar` da seção 6.4 do guia de uso, que mostra o
documento e pede a sua confirmação antes de assinar):

```bash
assinar ~/.ssh/harness-owner confirm textkit-01 '{"actor":"owner","route":"sdd"}'
```

```json
{"ok": true, "slug": "textkit-01", "next": {"action": "record", "stage": "requirements"}, ...}
```

## 7. Passo 2: o coordenador planeja e escreve os briefs

**Terminal 1**, no checkout principal:

```bash
cd "$HARNESS_ROOT"
grok --permission-mode default
```

Prompt do coordenador:

```text
Você é o coordenador da iniciativa V3 "textkit-01" neste checkout principal.
Seu ator é "coordenador" (papel planner). Sua chave: $HARNESS_AGENT_KEYS/coordenador.
Leia docs/harness-v3-grok-build.md, seções 2 (sua ficha), 7 e 9.

Regras:
- Chame a V3 só por scripts/v3-agente, um comando por vez, sem variáveis nos argumentos.
- Você nunca assina confirm, approve, authorize, accept, reject ou handoff.
- Nunca use chaves de pessoas. Não faça commit, push nem merge.

Passos:
1. Escreva docs/textkit-01/requirements.md e registre:
   scripts/v3-agente registrar coordenador requirements docs/textkit-01/requirements.md
2. Escreva docs/textkit-01/design.md e registre:
   scripts/v3-agente registrar coordenador design docs/textkit-01/design.md
3. Grave o plano em docs/textkit-01/plano.json e envie:
   scripts/v3-agente planejar coordenador docs/textkit-01/plano.json
4. Para cada tarefa, escreva o brief do worker em docs/textkit-01/agentes/<tarefa>.md, no
   modelo da seção 9 do guia: slug e leia-me para worker-1, palavras para worker-2.
5. Rode `scripts/v3-agente next` e me diga quais workers abrir, com o comando da seção 8.
6. Quando eu avisar que houve entregas, rode `scripts/v3-agente next` e diga o que está em review
   e o caminho .harness/factory/results/<token>/proposal.json de cada uma. Não aceite.
```

O que o coordenador deve produzir (versão verificada):

`docs/textkit-01/requirements.md`

```markdown
# textkit-01 — requisitos

- `slugify(texto)`: minúsculas, sem acentos, palavras separadas por hífen.
- `contar_palavras(texto)`: número de palavras separadas por espaço.
- `docs/textkit.md`: como usar as duas funções.
- Só biblioteca padrão, compatível com Python 3.9 (a prova roda no `/usr/bin/python3`).
```

`docs/textkit-01/design.md`

```markdown
# textkit-01 — design

| Tarefa | Arquivos | Depende de | Prova |
|---|---|---|---|
| slug | textkit/slug.py, tests/test_slug.py | — | unittest |
| palavras | textkit/palavras.py, tests/test_palavras.py | — | unittest |
| leia-me | docs/textkit.md | slug, palavras | grep |
```

`plano.json`

```json
{"tasks": [
  {"id": "slug", "seam": "slug", "lane": "lib", "leg": "Implementar slugify com teste",
   "paths": ["textkit/slug.py", "tests/test_slug.py"], "needs": [],
   "criterion": "slug-ok", "attempts": 2,
   "runtime": {"provider": "local", "inputs": [], "workspace": "snapshot",
               "check": ["/usr/bin/python3", "-m", "unittest", "tests/test_slug.py"]}},
  {"id": "palavras", "seam": "palavras", "lane": "lib", "leg": "Implementar contar_palavras com teste",
   "paths": ["textkit/palavras.py", "tests/test_palavras.py"], "needs": [],
   "criterion": "palavras-ok", "attempts": 2,
   "runtime": {"provider": "local", "inputs": [], "workspace": "snapshot",
               "check": ["/usr/bin/python3", "-m", "unittest", "tests/test_palavras.py"]}},
  {"id": "leia-me", "seam": "docs", "lane": "docs", "leg": "Documentar o uso do textkit",
   "paths": ["docs/textkit.md"], "needs": ["slug", "palavras"],
   "criterion": "leia-me-ok", "attempts": 2,
   "runtime": {"provider": "local", "inputs": [], "workspace": "snapshot",
               "check": ["/usr/bin/grep", "-q", "contar_palavras", "docs/textkit.md"]}}
]}
```

- `seam` é a fronteira de código de cada tarefa; uma fronteira pertence a uma só `lane`.
- `check` roda no sandbox da V3, só com os arquivos da proposta (e os `inputs`). Os programas
  permitidos são `/usr/bin/python3`, `/usr/bin/grep`, `/usr/bin/cmp` e `/usr/bin/test`.

Resposta da V3 ao plano:

```json
{"ok": true, "slug": "textkit-01", "next": {"action": "claim", "ready": ["slug", "palavras"], "running": [], "review": [], "parked": []}, ..., "schema": "HarnessTaskPlan/v1", "digest": "..."}
```

## 8. Passo 3: você abre os workers

Um terminal por worker, a partir do checkout principal. `grok --worktree=<nome>` (ou `-w`) cria uma worktree
nova a partir do HEAD atual (ou de `--worktree-ref <ref>`) e abre a sessão nela. O texto
depois das opções é o primeiro pedido da sessão:

**Terminal 2 (worker-1):**

```bash
cd "$HARNESS_ROOT"
grok --worktree=textkit-slug --permission-mode default "$(cat docs/textkit-01/agentes/slug.md)"
```

**Terminal 3 (worker-2):**

```bash
cd "$HARNESS_ROOT"
grok --worktree=textkit-palavras --permission-mode default "$(cat docs/textkit-01/agentes/palavras.md)"
```

As worktrees do Grok ficam em `~/.grok/worktrees/<pasta>/<nome>` e nascem com HEAD destacado,
sem branch (observado na versão 2.0.13). Liste com `grok worktree list` ou `git worktree list`.

O limite de execuções simultâneas da V3 (`.harness/factory-limits.json`, `initiative`
padrão 3) vale para todos os workers somados.

## 9. Passo 4: os workers implementam e entregam

Modelo do brief que o coordenador grava (exemplo da tarefa `slug`):

```text
Você é o worker "worker-1" da iniciativa V3 "textkit-01", na tarefa "slug".
Leia docs/harness-v3-grok-build.md, seção 2 (ficha do worker).
Objetivo: Implementar slugify com teste.
Arquivos que você deve produzir, e somente eles: textkit/slug.py, tests/test_slug.py
Critério de prova: /usr/bin/python3 -m unittest tests/test_slug.py
Requisitos: $HARNESS_ROOT/docs/textkit-01/requirements.md

Regras:
- Trabalhe só nesta worktree. Não altere arquivos fora da lista.
- Só biblioteca padrão, compatível com Python 3.9.
- Não faça commit, push nem merge. Não use chaves de pessoas.

Passos:
1. Implemente os arquivos e rode: /usr/bin/python3 -m unittest tests/test_slug.py
2. Só depois de pronto, entregue pela V3 (um comando só, sem variáveis):
   scripts/v3-agente entregar slug worker-1
3. Mostre a saída do envio e pare.
```

Código de referência (o worker escreve o dele; este passou na prova):

```python
# textkit/slug.py
import re
import unicodedata


def slugify(texto):
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")
```

```python
# tests/test_slug.py
import unittest

from textkit.slug import slugify


class SlugTest(unittest.TestCase):
    def test_acentos_e_espacos(self):
        self.assertEqual(slugify("Olá, Mundo Grande!"), "ola-mundo-grande")
```

Saída de `scripts/v3-agente entregar` (a execução da prova e o envio para revisão):

```json
{"ok": true, "slug": "textkit-01", "next": {"action": "claim", "ready": ["palavras"], "running": ["slug"], ...}, "proposal": ".harness/factory/results/<token>/proposal.json", "output": "...", "execution": "...", "spec": "..."}
{"ok": true, "slug": "textkit-01", "next": {"action": "claim", "ready": ["palavras"], "running": [], "review": ["slug"], ...}}
```

O worker-2 faz o mesmo com `palavras`. Depois das duas entregas:

```json
{"ok": true, "slug": "textkit-01", "next": {"action": "accept", "ready": [], "running": [], "review": ["slug", "palavras"], "parked": []}, ...}
```

`scripts/v3-agente entregar` lê no checkout principal o `paths` da tarefa, monta a proposta com o conteúdo
desses arquivos na worktree, reserva (`claim`), envia (`execute`, que roda a prova no sandbox
e grava a evidência) e manda para revisão (`submit`). Se faltar um arquivo, nada é reservado.
Se a prova falhar, a tentativa é consumida e a tarefa volta a `ready` até esgotar `attempts`.

## 10. Passo 5: você revisa e aceita

1. Revise o diff de cada worktree (`git -C <worktree> diff`). Peça ajustes ao worker na
   própria sessão dele, antes do aceite. Se ele mudar arquivos depois de entregar, ele precisa
   entregar de novo (a tarefa precisa voltar a `ready`; o revisor usa `reject`).
2. Confira a proposta e a prova na V3:

   ```bash
   cd "$HARNESS_ROOT"
   python3 -m config.factory inspect textkit-01
   cat .harness/factory/results/<token>/proposal.json
   ls  .harness/evidence-gate/logs/<token>/
   ```

3. O revisor aceita com a própria chave:

   ```bash
   HASH=$(python3 -m config.factory inspect textkit-01 | python3 -c 'import sys,json;print(json.load(sys.stdin)["state"]["jobs"]["slug"]["evidence"])')
   assinar ~/.ssh/harness-reviewer accept textkit-01 "{\"actor\":\"reviewer\",\"role\":\"human\",\"task\":\"slug\",\"evidence\":\"$HASH\"}"
   ```

   Repita para `palavras`. Depois do segundo aceite, a tarefa dependente é liberada:

   ```json
   {"ok": true, "slug": "textkit-01", "next": {"action": "claim", "ready": ["leia-me"], "running": [], "review": [], "parked": []}, ...}
   ```

Um worker não consegue aceitar. Na execução de teste, `worker-2` tentou aceitar e a V3
respondeu `{"ok": false, "error": "ator não autorizado para a operação"}`.

## 11. Passo 6: integração

O aceite não copia arquivos nem faz merge. Em cada worktree aceita (no terminal do worker,
depois de sair do Grok, ou no seu):

```bash
cd ~/.grok/worktrees/<pasta>/textkit-slug
scripts/v3-agente conferir slug
```

```json
{"task": "slug", "accepted": true, "divergentes": []}
```

`conferir` sai 0 só se a tarefa foi aceita e os arquivos da worktree são iguais à proposta
aceita. Se sair 1, a saída lista os arquivos divergentes. Volte à revisão.

Com `conferir` verde, você (não o agente):

1. roda `/validar` na worktree;
2. cria a branch na worktree (`git switch -c feat/textkit-slug`, porque a worktree do Grok
   nasce sem branch), faz commit e abre o pull request, seguindo a higiene Git do projeto
   (acordo explícito antes de commit e push);
3. faz o merge pelo processo do projeto;
4. remove a worktree: `grok worktree rm <nome>` (ou `git worktree remove <caminho>`).

## 12. Passo 7: a tarefa dependente e o fechamento

Com `slug` e `palavras` no `main`, abra o worker-1 de novo, numa worktree nova (ela já tem o
código das duas funções):

```bash
cd "$HARNESS_ROOT"
grok --worktree=textkit-leia-me --permission-mode default "$(cat docs/textkit-01/agentes/leia-me.md)"
```

O worker escreve `docs/textkit.md` (com o nome `contar_palavras`, exigido pela prova) e
entrega com `scripts/v3-agente entregar leia-me worker-1`. O revisor aceita:

```json
{"ok": true, "slug": "textkit-01", "next": {"action": "settled", "ready": [], "running": [], "review": [], "parked": []}, ...}
```

Depois da integração de `leia-me`, feche:

```bash
cd "$HARNESS_ROOT"
python3 -m config.factory next textkit-01     # "action": "settled"
python3 -m config.factory audit textkit-01    # {"ok": true, "verified": 16}
```

## 13. Variantes

### 13.1 Modo A: o Grok só ajuda

Para começar sem chaves de agente: abra `grok --permission-mode plan` no checkout principal e
peça que ele leia `docs/harness-v3-guia.md`, monte os comandos e explique cada passo. Você
assina tudo e escreve (ou revisa) os arquivos. Depois avance para este guia.

### 13.2 Modo B, supervisionado

Declare `"autonomy": "B"` na intenção. Depois do plano, você assina `approve` e um
`authorize` por tarefa (guia de uso, seção 7.5), e só então abre os workers.

### 13.3 Workers como subagentes do coordenador (não verificado)

A documentação do Grok diz que subagentes podem pedir isolamento em worktree quando a sessão
principal delega trabalho em paralelo, e que tipos de subagente podem ser definidos em
`.grok/agents/`. Em teoria, o coordenador poderia delegar `slug` e `palavras` a subagentes,
cada um com o brief e a chave do seu worker. Isso **não foi testado** e tem dois custos: os
subagentes herdam o processo e as permissões da sessão principal, e a separação entre as
chaves passa a depender só do prompt. Prefira sessões separadas, como neste guia.

### 13.4 Sem interface

`grok -p "<pedido>" --permission-mode plan` responde uma vez e sai. Serve para consultas, por
exemplo "rode `python3 -m config.factory next textkit-01` e explique". Não use workers sem
interface com `--always-approve`: sem ninguém olhando, a permissão aberta vale para qualquer
comando.

### 13.5 Execução real sem interface (2026-12-24)

O caso foi rodado com o Grok 2.0.13 sem interface (`grok --prompt-file ... --trust`), num
projeto descartável, com uma lista curta de comandos permitidos (`--allow`) e bloqueios
(`--deny`). As decisões humanas foram assinadas com chaves sintéticas do projeto de teste.

Resultado:

- **Coordenador:** escreveu requisitos, design, plano e os três briefs, registrou os artefatos
  e enviou o plano, assinando como `coordenador`. A V3 liberou `slug` e `palavras`.
- **worker-1:** implementou `slug` numa worktree do Grok (`--worktree=textkit-slug`), e a prova
  passou no sandbox da V3. A tarefa ficou em `review`.
- **worker-2:** escreveu `textkit/palavras.py` e parou antes do teste e da entrega: a cota
  semanal do plano Free acabou.

O que a execução ensinou sobre o modo sem interface:

1. Um comando recusado encerra a execução. Liste os comandos permitidos no prompt.
2. As regras `--allow` não aprovam comandos depois de `source` nem argumentos com variáveis
   (`"$HARNESS_AGENT_KEYS/..."`). Com `source scripts/v3-orca.sh; v3_assinar ...`, a assinatura
   foi recusada mesmo com caminho literal. Funcionou com um executável que carrega o script e
   chama a função, aprovado por uma regra `--allow`. Esse executável agora faz parte do
   canônico como `scripts/v3-agente`, e este guia passou a usá-lo.
3. Uma regra `--deny "Read(...)"` faz o Grok recusar comandos cujos arquivos ele não consegue
   calcular, como as funções da V3. Bloqueie as chaves humanas com `--deny "Bash(*<pasta>*)"`
   ou, melhor, mantenha as chaves humanas com senha, fora do alcance do agente.
4. Na sessão interativa nada disso trava: o Grok pergunta, e você aprova cada comando.

Um worker sem interface, com as regras que funcionaram (as do `.grok/config.toml` da seção 5.4
também valem):

```bash
cd "$HARNESS_ROOT"
grok --prompt-file docs/textkit-01/agentes/slug.md --worktree=textkit-slug --trust --max-turns 30 \
  --allow "Edit" --allow "Write" \
  --allow "Bash(scripts/v3-agente *)" --allow "Bash(/usr/bin/python3 -m unittest *)" \
  --deny "Bash(git commit*)" --deny "Bash(git push*)" --deny "Bash(git merge*)"
```

`--prompt-file` já é uma execução de um turno só; não combine com `-p`. `--trust` registra a
confiança na pasta, como a sessão interativa faria.

## 14. Segurança e limites

- **O Grok roda fora do sandbox da V3**, com as permissões do seu usuário, controladas pelo
  modo de permissão, pelas regras `deny` e pelo `--sandbox` do próprio Grok. Só a prova da
  tarefa roda no sandbox da V3.
- **Chaves de agente sem senha** servem só para `planner` e `worker`. Em incidente:
  `python3 -m config.factory.admin stop --slug textkit-01` e
  `python3 -m config.factory.admin revoke --actor worker-N`.
- **A V3 valida a proposta, não o resto da worktree.** Revise o diff completo e rode
  `scripts/v3-agente conferir` antes do merge.
- **Hooks do projeto.** Confirme com `grok inspect` que os hooks de `.claude/` estão
  carregados. Se não estiverem, o freio de comandos destrutivos da V3 não vale nas sessões do
  Grok, e as permissões do Grok passam a ser a única barreira.
- **Sem executor em contêiner.** Não há adaptador `grok` em `config/factory/adapters.py`, e o
  Grok não entra na rodada de qualificação de clientes da V3.
- **Custos.** O Grok usa o plano da sua conta (`grok usage`). A V3 não mede esse custo.

## 15. Solução de problemas

| Sintoma | Causa e solução |
|---|---|
| `Project Instructions (None)` no `inspect` | Pasta não confiada. Abra `grok` uma vez na raiz e aceite a confiança |
| Hooks com `[an interactive session waits for folder trust]` | Mesmo motivo. Os hooks só rodam depois da confiança |
| `iniciativa ausente` | `HARNESS_ROOT` aponta para a worktree, não para o checkout principal |
| `cat: docs/textkit-01/agentes/slug.md: No such file` | O coordenador ainda não escreveu o brief, ou você não está no checkout principal |
| `ator não autorizado para a operação` | Chave ou papel errado, ou ator fora do cadastro. Confira com `doctor` |
| `hora de reserva fora da janela de 120 segundos` | Demora entre desafio e reenvio. Rode `scripts/v3-agente entregar` de novo |
| `proposta fora do escopo` | Os arquivos da proposta não são exatamente os `paths` da tarefa |
| `teste recusado ou falhou no sandbox` | A prova falhou. Rode o mesmo `check` na worktree com `/usr/bin/python3` (sintaxe 3.9, só biblioteca padrão) |
| `v3-agente: chave ausente para o ator <ator>` | Falta `$HARNESS_AGENT_KEYS/<ator>`, ou `HARNESS_AGENT_KEYS` aponta para outra pasta |
| `permission required: ... a headless run cannot ask for approval` | Sem interface, o comando não bate com nenhuma regra `allow`. Use `scripts/v3-agente` sem variáveis nos argumentos (seção 13.5) |
| `tarefa indisponível para despacho` | Tarefa já reservada, em revisão ou com dependência pendente. Rode `next` |
| O Grok tenta aceitar ou confirmar | Ele não tem a chave humana, e a V3 recusa. Reforce a regra em `.grok/rules/` |

Relacionado: [Guia de uso da V3](harness-v3-guia.md) · [Mesmo caso no Orca](harness-v3-orca.md) ·
[Mesmo caso no Hermes](harness-v3-hermes.md) · [Grok Build](https://x.ai/cli) ·
[Project rules](https://docs.x.ai/build/features/project-rules) ·
[Worktrees do Grok](https://docs.grok.com/build/features/worktrees)
