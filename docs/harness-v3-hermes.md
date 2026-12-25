# Guia de agentes: Harness V3 no Hermes

Este guia monta uma equipe de agentes com o
[Hermes Agent](https://github.com/NousResearch/hermes-agent) (Nous Research, CLI `hermes`) e
leva um caso de uso real do início ao fim com a V3. Cada agente da equipe é um perfil do
Hermes, com configuração e aprovações próprias, e cada worker trabalha numa worktree Git
criada pelo Hermes. A V3 cuida do contrato, das assinaturas, da prova e do aceite.

Há guias com o mesmo caso de uso para o [Orca](harness-v3-orca.md) e para o
[Grok Build](harness-v3-grok-build.md). Cada guia é independente: escolha uma ferramenta.

Leia antes o [guia de uso da V3](harness-v3-guia.md), principalmente as seções 4 (validação),
6 (conceitos) e 8 (modos de autonomia).

> **O que foi verificado.** O lado da V3 deste caso de uso foi executado de ponta a ponta num
> projeto Git descartável em 2026-12-24: intenção, requisitos, design, plano, duas worktrees
> em paralelo, entrega, aceite, conferência, merge, tarefa dependente, `settled` e `audit`.
> As saídas abaixo vêm dessa execução, e o fluxo roda como teste automatizado em
> `tests/factory/test_orca_helpers.py`, que também confere que o plano deste guia é o plano
> testado. O Hermes **não está instalado** nesta máquina: as opções do `hermes` vêm do
> repositório oficial e da documentação em hermesagent.com (CLI, segurança, arquivos de
> contexto, perfis, worktrees e delegação), consultados entre 2026-12-22 e 2026-12-24.
> **Nenhuma sessão do Hermes foi aberta.** Confira as opções com `hermes --help`,
> `hermes chat --help` e `hermes profile --help` na sua versão.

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
16. [Apêndice: Hermes como executor em contêiner da V3](#16-apêndice-hermes-como-executor-em-contêiner-da-v3)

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
   │ Terminal 1: hermes -p v3-coordenador ── requisitos, design,   │
   │             plano, briefs dos workers                         │
   └───────┬──────────────────────────────────────┬───────────────┘
           │ hermes -p v3-worker-1 chat --worktree │ hermes -p v3-worker-2 chat --worktree
           ▼                                      ▼
   Terminal 2: worker-1                    Terminal 3: worker-2
   implementa → testa → entregar           implementa → testa → entregar
           │                                      │
           └────────── aceite → merge ────────────┘
                              │
                              ▼
               Terminal 2: worktree nova para leia-me (worker-1)
```

## 2. A equipe de agentes

| Agente | Ator na V3 | Papel | Perfil do Hermes | Chave |
|---|---|---|---|---|
| Você | `owner` | `human` | — (seu terminal) | `~/.ssh/harness-owner` (com senha) |
| Revisor | `reviewer` | `human` | — (terminal do revisor) | `~/.ssh/harness-reviewer` (com senha) |
| Coordenador | `coordenador` | `planner` | `v3-coordenador`, no checkout principal | `~/.harness-agentes/coordenador` |
| Worker 1 | `worker-1` | `worker` | `v3-worker-1`, numa worktree | `~/.harness-agentes/worker-1` |
| Worker 2 | `worker-2` | `worker` | `v3-worker-2`, noutra worktree | `~/.harness-agentes/worker-2` |

Um perfil por agente. A documentação do Hermes pede que dois processos nunca usem a mesma pasta
do Hermes ao mesmo tempo, e cada perfil é uma pasta separada (`~/.hermes/profiles/<nome>/`).
Assim cada worker paralelo tem a sua.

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
4. **Um ator, uma chave e um perfil por agente.** O Hermes nunca recebe uma chave privada
   humana.
5. **Decisões humanas ficam com pessoas:** `confirm`, `approve`, `authorize`, `accept`,
   `reject`, `handoff`, commit, push, pull request e merge.
6. **Aprovação de comandos em `manual`.** Evite `--yolo` e `approvals.mode: off`.
7. **Produção nunca.**

## 4. Pré-requisitos

- Projeto num repositório Git com pelo menos um commit, com a V3 instalada e
  `python3 -m config.factory doctor` saindo 0 (guia de uso, seções 3 e 4). O instalador
  entrega `scripts/v3-agente` e `scripts/v3-orca.sh`.
- Hermes instalado, com provedor e modelo escolhidos. Do README oficial (Linux, macOS e WSL2):

  ```bash
  curl -fsSL https://hermesagent.com/install.sh | bash   # leia o script antes de rodar
  source ~/.zshrc            # ou ~/.bashrc
  hermes model               # escolhe provedor e modelo
  hermes doctor
  ```

  A chave do provedor fica em `~/.hermes/.env`, nunca no repositório.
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

### 5.3 Um perfil do Hermes por agente

```bash
hermes profile create v3-coordenador --clone
hermes profile create v3-worker-1 --clone
hermes profile create v3-worker-2 --clone
hermes profile list
```

`--clone` parte da configuração do perfil atual (provedor e modelo). Confira o efeito exato
com `hermes profile create --help`.

Em cada perfil, edite `~/.hermes/profiles/<perfil>/config.yaml` e acrescente:

```yaml
approvals:
  mode: manual                 # sempre pergunta antes de comando perigoso
  single_query_mode: deny
  unattended_mode: deny
  deny:                        # bloqueia sempre, mesmo com --yolo ou mode: off
    - "git commit*"
    - "git push*"
    - "git merge*"
    - "git reset --hard*"
    - "git clean*"
    - "rm -rf*"
worktree_sync: false           # worktree nasce do HEAD local, não da ponta do remoto
```

- `approvals.mode` aceita `smart` (padrão: um modelo auxiliar aprova ou nega por você, e gasta
  chamadas), `manual` e `off`. Use `manual`.
- `approvals.deny` aceita padrões glob e é consultado antes de `--yolo`. É aqui que você
  repete os bloqueios da V3: a documentação do Hermes não fala dos hooks de `.claude/`, então
  trate o freio de comandos destrutivos da V3 como **ausente** nas sessões do Hermes.
- `worktree_sync: false` é necessário neste caso de uso: o `leia-me` precisa do código já
  integrado no `main` local. Com o padrão (`true`), a worktree nasce do remoto.
- Na pergunta de aprovação, **não** escolha "always" para comandos que escrevem: isso grava o
  comando como permitido no `config.yaml`.
- Mantenha o terminal do Hermes no backend `local` (padrão). Num backend de contêiner, o Hermes
  pula as checagens de comando perigoso, e as funções da V3 não alcançam o checkout principal
  nem as chaves.

### 5.4 O que o Hermes lê do projeto

O Hermes carrega **um único** tipo de arquivo de contexto do projeto por sessão, o primeiro
que encontrar nesta ordem:

```text
.hermes.md (ou HERMES.md) → AGENTS.override.md → AGENTS.md → CLAUDE.md → .cursorrules
```

A V3 instala `AGENTS.md`, então é ele que vale. Não crie `.hermes.md` nem
`AGENTS.override.md` no projeto sem copiar para eles a orientação da V3, e não use
`--ignore-rules`. O `SOUL.md` de cada perfil define o tom do agente; você pode colar nele a
ficha do agente (seção 2) para que ela valha em todas as sessões daquele perfil. Essa é uma
sugestão deste guia, não um recurso testado.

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
hermes -p v3-coordenador
```

Prompt do coordenador:

```text
Você é o coordenador da iniciativa V3 "textkit-01" neste checkout principal.
Seu ator é "coordenador" (papel planner). Sua chave: $HARNESS_AGENT_KEYS/coordenador.
Leia docs/harness-v3-hermes.md, seções 2 (sua ficha), 7 e 9.

Regras:
- Chame a V3 só por scripts/v3-agente, um comando por vez:
  scripts/v3-agente next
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

`scripts/v3-agente` é a porta única dos agentes para a V3: só oferece operações de `planner` e
`worker` (`next`, `inspect`, `registrar`, `planejar`, `entregar`, `conferir`) e encontra a
chave do ator em `$HARNESS_AGENT_KEYS/<ator>`. Como é um comando só, funciona mesmo que o
terminal do Hermes não guarde funções entre um comando e outro.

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

Um terminal por worker, a partir do checkout principal. `hermes chat --worktree` cria uma
worktree descartável e abre a sessão nela. Num terminal interativo, `-q` envia o texto como
primeiro pedido e a sessão continua aberta:

**Terminal 2 (worker-1):**

```bash
cd "$HARNESS_ROOT"
hermes -p v3-worker-1 chat --worktree -q "$(cat docs/textkit-01/agentes/slug.md)"
```

**Terminal 3 (worker-2):**

```bash
cd "$HARNESS_ROOT"
hermes -p v3-worker-2 chat --worktree -q "$(cat docs/textkit-01/agentes/palavras.md)"
```

Confira onde as worktrees ficaram com `git worktree list`.

**Não encerre a sessão do worker antes da integração (seção 11).** Ao fim da sessão, o Hermes
remove a worktree limpa e arquiva a que tem alterações. Se isso acontecer, recupere com
`hermes worktree restore <nome>`.

O limite de execuções simultâneas da V3 (`.harness/factory-limits.json`, `initiative`
padrão 3) vale para todos os workers somados.

## 9. Passo 4: os workers implementam e entregam

Modelo do brief que o coordenador grava (exemplo da tarefa `slug`):

```text
Você é o worker "worker-1" da iniciativa V3 "textkit-01", na tarefa "slug".
Leia docs/harness-v3-hermes.md, seção 2 (ficha do worker).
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
2. Só depois de pronto, entregue pela V3:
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
   própria sessão dele, antes do aceite. Se ele mudar arquivos depois de entregar, a tarefa
   precisa voltar a `ready` (o revisor usa `reject`) e ele entrega de novo.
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

O aceite não copia arquivos nem faz merge. Em cada worktree aceita, no seu terminal:

```bash
cd <caminho da worktree, de git worktree list>
scripts/v3-agente conferir slug
```

```json
{"task": "slug", "accepted": true, "divergentes": []}
```

`conferir` sai 0 só se a tarefa foi aceita e os arquivos da worktree são iguais à proposta
aceita. Se sair 1, a saída lista os arquivos divergentes. Volte à revisão.

Com `conferir` verde, você (não o agente):

1. roda `/validar` na worktree;
2. faz commit na branch da worktree (`git branch --show-current` mostra o nome) e abre o pull
   request, seguindo a higiene Git do projeto (acordo explícito antes de commit e push);
3. faz o merge pelo processo do projeto;
4. encerra a sessão do worker. Com o commit já integrado, a worktree pode ser arquivada ou
   removida pelo Hermes.

## 12. Passo 7: a tarefa dependente e o fechamento

Com `slug` e `palavras` no `main`, abra o worker-1 de novo, numa worktree nova (com
`worktree_sync: false`, ela nasce do `main` local e já tem o código das duas funções):

```bash
cd "$HARNESS_ROOT"
hermes -p v3-worker-1 chat --worktree -q "$(cat docs/textkit-01/agentes/leia-me.md)"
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

### 13.1 Modo A: o Hermes só ajuda

Para começar sem chaves de agente: abra `hermes` no checkout principal e peça que ele leia
`docs/harness-v3-guia.md`, monte os comandos e explique cada passo. Você assina tudo e escreve
(ou revisa) os arquivos. Para uma pergunta pontual:
`hermes chat --oneshot -q "Rode python3 -m config.factory next textkit-01 e explique"`.

### 13.2 Modo B, supervisionado

Declare `"autonomy": "B"` na intenção. Depois do plano, você assina `approve` e um
`authorize` por tarefa (guia de uso, seção 7.5), e só então abre os workers.

### 13.3 Workers como subagentes do coordenador (não verificado)

O Hermes delega com a ferramenta `delegate_task` (até 10 subagentes simultâneos por padrão).
Com `delegation.worktree_isolation: true`, cada subagente trabalha numa worktree própria em
`<repo>/.worktrees/subagent-<id>`, e só o resumo final volta ao coordenador. Em teoria, o
coordenador poderia delegar `slug` e `palavras`, cada um com o brief e a chave do seu worker.
Isso **não foi testado** e tem custos: os subagentes herdam as ferramentas e o perfil do
coordenador, não há limite de iterações nem de tempo por padrão
(`delegation.max_iterations`, `delegation.child_timeout_seconds`), e a separação entre as
chaves passa a depender só do prompt. Prefira perfis e sessões separados, como neste guia.

## 14. Segurança e limites

- **O Hermes roda fora do sandbox da V3**, com as permissões do seu usuário. A aprovação
  `manual` e as regras `deny` de cada perfil são a barreira. Só a prova da tarefa roda no
  sandbox da V3.
- **Hooks de `.claude/` não valem** nas sessões do Hermes (a documentação dele não os
  menciona). Os bloqueios ficam em `approvals.deny`.
- **Chaves de agente sem senha** servem só para `planner` e `worker`. Em incidente:
  `python3 -m config.factory.admin stop --slug textkit-01` e
  `python3 -m config.factory.admin revoke --actor worker-N`.
- **A V3 valida a proposta, não o resto da worktree.** Revise o diff completo e rode
  `scripts/v3-agente conferir` antes do merge.
- **Segredos.** A chave do provedor fica no `.env` do perfil. Nunca no repositório, em logs
  ou no prompt.
- **Custos.** Cada perfil usa a conta do provedor escolhido. A aprovação `smart` também consome
  chamadas. A V3 não mede esse custo.

## 15. Solução de problemas

| Sintoma | Causa e solução |
|---|---|
| O Hermes ignora a V3 | Existe `.hermes.md` ou `AGENTS.override.md` no projeto, ou a sessão usou `--ignore-rules` |
| `v3-agente: chave ausente para o ator <ator>` | Falta `$HARNESS_AGENT_KEYS/<ator>`, ou `HARNESS_AGENT_KEYS` não está no ambiente do terminal do Hermes |
| `iniciativa ausente` | `HARNESS_ROOT` aponta para a worktree, não para o checkout principal |
| A worktree do `leia-me` não tem o código das funções | `worktree_sync: true` cria a partir do remoto. Use `worktree_sync: false` no perfil ou envie o `main` |
| A worktree sumiu depois de sair do Hermes | Ao fim da sessão o Hermes remove ou arquiva a worktree. Use `hermes worktree restore <nome>` |
| `ator não autorizado para a operação` | Chave ou papel errado, ou ator fora do cadastro. Confira com `doctor` |
| `hora de reserva fora da janela de 120 segundos` | Demora entre desafio e reenvio. Rode `scripts/v3-agente entregar` de novo |
| `proposta fora do escopo` | Os arquivos da proposta não são exatamente os `paths` da tarefa |
| `teste recusado ou falhou no sandbox` | A prova falhou. Rode o mesmo `check` na worktree com `/usr/bin/python3` (sintaxe 3.9, só biblioteca padrão) |
| Comando perigoso bloqueado em `hermes chat --oneshot -q` | `single_query_mode: deny`. Use a sessão interativa e aprove, ou divida a tarefa |

## 16. Apêndice: Hermes como executor em contêiner da V3

Este é um uso diferente do resto do guia. Aqui quem chama o Hermes é a própria V3, no
`execute` de uma tarefa cujo `runtime.provider` é `hermes`. O worker reserva a tarefa e envia
`"proposal": null`. A V3 sobe um contêiner fechado, pede ao Hermes o conteúdo dos arquivos e
roda a prova no sandbox.

### 16.1 O que o adaptador faz

Em `config/factory/adapters.py`, para `hermes`:

- roda a imagem com `docker run --rm --pull=never --read-only --cap-drop=ALL
  --security-opt=no-new-privileges --user=65532:65532`, limites de memória, CPU e processos,
  `/tmp` como tmpfs, `HOME=/tmp` e entrypoint `hermes`;
- confere a imagem com `hermes --help`, sem rede, e exige que a ajuda contenha "Hermes";
- chama `hermes chat -q "<pedido>"` com a rede cadastrada e a variável `OPENROUTER_API_KEY`
  repassada do ambiente de quem executa. Sem terminal interativo, o Hermes responde e sai;
- o pedido manda devolver só JSON com a chave `files` e não usar ferramentas. Nenhuma pasta do
  host é montada. A saída precisa ter exatamente os `paths` da tarefa, até 2 MiB.

### 16.2 Imagem e cadastro

A imagem é administrada por você, com o digest fixado. Ela precisa responder `hermes --help`
sem rede e sem configuração, funcionar como usuário 65532 com sistema de arquivos somente
leitura e `HOME=/tmp`, e usar o provedor só pela variável `OPENROUTER_API_KEY`. Fixar o modelo
embutindo a configuração na imagem **não foi testado**: o Hermes pode precisar escrever na
pasta de configuração.

`.harness/factory-providers.json`:

```json
{"hermes": {"image": "registro.interno/hermes@sha256:<64 hex>", "network": "harness-v3-egress"}}
```

```bash
python3 -m config.factory.admin providers          # host, credential e image_ready por cliente
python3 -m config.factory.admin providers --pull   # baixa a imagem fixada antes de conferir
```

A rede `harness-v3-egress` é uma rede Docker sua, com saída só para o provedor.

### 16.3 Tarefa e execução

```json
{"id": "resumo", "seam": "resumo", "lane": "docs", "leg": "Resumir o textkit em um parágrafo",
 "paths": ["docs/resumo.md"], "needs": [], "criterion": "resumo-ok", "attempts": 2,
 "runtime": {"provider": "hermes", "inputs": ["textkit/slug.py", "textkit/palavras.py"],
             "workspace": "snapshot", "check": ["/usr/bin/grep", "-q", "slugify", "docs/resumo.md"]}}
```

O worker reserva e executa com `"proposal": null`, num terminal onde a chave do provedor está
disponível (carregue do seu cofre; nunca no repositório):

```bash
cd "$HARNESS_ROOT"; source scripts/v3-orca.sh
T=$(date +%s)
v3_assinar "$HARNESS_AGENT_KEYS/worker-1" claim "{\"actor\":\"worker-1\",\"task\":\"resumo\",\"target\":\"workspace\",\"environment\":\"local\",\"effect\":\"write\",\"issued_at\":$T}"
TOKEN=$(v3 inspect "$HARNESS_SLUG" | python3 -c 'import sys,json;print(json.load(sys.stdin)["state"]["jobs"]["resumo"]["token"])')
v3_assinar "$HARNESS_AGENT_KEYS/worker-1" execute "{\"actor\":\"worker-1\",\"task\":\"resumo\",\"token\":\"$TOKEN\",\"proposal\":null}"
v3_assinar "$HARNESS_AGENT_KEYS/worker-1" submit "{\"actor\":\"worker-1\",\"task\":\"resumo\",\"token\":\"$TOKEN\"}"
```

`target` e `environment` precisam ser os da intenção. `scripts/v3-agente entregar` não serve aqui, porque
ele sempre envia os arquivos da pasta atual como proposta.

### 16.4 Homologação

O Hermes tem adaptador, então entra na rodada de qualificação de clientes da V3. A rodada com
custo real exige o serviço medidor com a chave `meter`
([harness-v3-medidor.md](harness-v3-medidor.md)), ainda pendente neste repositório. Sem ele, o
Hermes aparece como `BLOCKED` no relatório de qualificação.

Relacionado: [Guia de uso da V3](harness-v3-guia.md) · [Mesmo caso no Orca](harness-v3-orca.md) ·
[Mesmo caso no Grok Build](harness-v3-grok-build.md) · [Serviço medidor](harness-v3-medidor.md) ·
[Hermes Agent](https://github.com/NousResearch/hermes-agent) ·
[CLI do Hermes](https://hermesagent.com/docs/reference/cli-commands) ·
[Segurança do Hermes](https://hermesagent.com/docs/user-guide/security) ·
[Perfis do Hermes](https://hermesagent.com/docs/user-guide/profiles) ·
[Worktrees do Hermes](https://hermesagent.com/docs/user-guide/git-worktrees)
