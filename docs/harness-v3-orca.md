# Guia de agentes: Harness V3 no Orca

Este guia monta uma equipe de agentes no [Orca](https://orca.dev) e leva um caso de uso real
do início ao fim com a V3. O Orca abre cada agente na própria worktree Git e orquestra
coordenador e workers. A V3 cuida do contrato, das assinaturas, da prova e do aceite.

Há guias com o mesmo caso de uso para o [Grok Build](harness-v3-grok-build.md) e para o
[Hermes](harness-v3-hermes.md). Cada guia é independente: escolha uma ferramenta.

Leia antes o [guia de uso da V3](harness-v3-guia.md), principalmente as seções 4 (validação),
6 (conceitos) e 8 (modos de autonomia).

> **O que foi verificado.** O lado da V3 deste caso de uso foi executado de ponta a ponta num
> projeto Git descartável em 2026-12-24: intenção, requisitos, design, plano, duas worktrees
> em paralelo, entrega, aceite, conferência, merge, tarefa dependente, `settled` e `audit`.
> As saídas mostradas abaixo vêm dessa execução. O mesmo fluxo roda como teste automatizado em
> `tests/factory/test_orca_helpers.py`, que também confere que o plano deste guia é o plano
> testado. Os comandos do Orca vêm da documentação oficial em orca.dev e **não** foram
> executados nesta máquina. A orquestração do Orca é experimental. Confira as opções com
> `orca --help` na sua versão.

## Sumário

1. [O caso de uso](#1-o-caso-de-uso)
2. [A equipe de agentes](#2-a-equipe-de-agentes)
3. [Regras de ouro](#3-regras-de-ouro)
4. [Pré-requisitos](#4-pré-requisitos)
5. [Preparação (uma vez por projeto)](#5-preparação-uma-vez-por-projeto)
6. [Passo 1: você abre a intenção](#6-passo-1-você-abre-a-intenção)
7. [Passo 2: o coordenador planeja](#7-passo-2-o-coordenador-planeja)
8. [Passo 3: o coordenador despacha os workers](#8-passo-3-o-coordenador-despacha-os-workers)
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

`slug` e `palavras` rodam em paralelo, em worktrees separadas. `leia-me` só fica disponível
depois que as duas forem aceitas.

```text
                       Você (owner) ── confirma a intenção
                       Revisor (reviewer) ── aceita cada entrega
                                   │
   ┌───────────────────────────────┴──────────────────────────────┐
   │ Checkout principal (HARNESS_ROOT) ── estado da V3             │
   │ Coordenador (Claude Code no Orca) ── requisitos, design, plano│
   └───────┬──────────────────────────────────────┬───────────────┘
           │ orca orchestration worker-start      │
           ▼                                      ▼
   worktree slug (Codex, worker-1)       worktree palavras (Claude Code, worker-2)
   implementa → testa → entregar         implementa → testa → entregar
           │                                      │
           └────────── aceite → merge ────────────┘
                              │
                              ▼
                   worktree leia-me (Codex, worker-1)
```

Ao final você tem: o código no `main`, a evidência de cada tarefa em `.harness/`, o estado
`settled` e a cadeia de assinaturas conferida por `audit`.

## 2. A equipe de agentes

| Agente | Ator na V3 | Papel | Onde roda | Chave |
|---|---|---|---|---|
| Você | `owner` | `human` | Seu terminal | `~/.ssh/harness-owner` (com senha) |
| Revisor | `reviewer` | `human` | Terminal do revisor (pode ser você) | `~/.ssh/harness-reviewer` (com senha) |
| Coordenador | `coordenador` | `planner` | Claude Code, no checkout principal pelo Orca | `~/.harness-agentes/coordenador` |
| Worker 1 | `worker-1` | `worker` | Codex, numa worktree do Orca | `~/.harness-agentes/worker-1` |
| Worker 2 | `worker-2` | `worker` | Claude Code, numa worktree do Orca | `~/.harness-agentes/worker-2` |

Qualquer agente de terminal suportado pelo Orca serve como coordenador ou worker. Os nomes
acima são do exemplo.

### Ficha: coordenador

- **Missão:** transformar a intenção confirmada em requisitos, design e plano, despachar os
  workers e acompanhar até `settled`.
- **Pode:** ler o estado (`next`, `inspect`), registrar artefatos (`record`), enviar o plano
  (`plan`), criar tarefas e workers no Orca, avisar o revisor.
- **Não pode:** assinar `confirm`, `approve`, `authorize`, `accept`, `reject` ou `handoff`;
  usar chaves de pessoas; editar os arquivos das tarefas; fazer commit, push ou merge.

### Ficha: worker

- **Missão:** implementar só os arquivos da tarefa, testar e entregar pela V3.
- **Pode:** editar os `paths` da tarefa na própria worktree, rodar os testes, chamar
  `scripts/v3-agente entregar` com o próprio ator, avisar o coordenador.
- **Não pode:** tocar em arquivos fora dos `paths`, aceitar a própria entrega (a V3 recusa),
  usar chaves de pessoas, fazer commit, push ou merge.

### Fichas: você e o revisor

- **Você:** abre e confirma a intenção, decide a rota e o modo, integra (commit, pull request,
  merge) e encerra.
- **Revisor:** confere a proposta e a prova de cada tarefa e assina `accept` ou `reject`. Não
  pode ser um worker da tarefa.

## 3. Regras de ouro

1. **Toda chamada à V3 roda no checkout principal.** As assinaturas incluem o caminho
   absoluto do projeto. `scripts/v3-agente` faz isso com `HARNESS_ROOT`.
2. **Programe primeiro, reserve no fim.** A reserva (`claim`) vence em 15 minutos e precisa
   de horário com no máximo 120 segundos. `scripts/v3-agente entregar` reserva, executa e envia
   em sequência.
3. **A proposta é exatamente o `paths` da tarefa.** Nem mais, nem menos arquivos.
4. **Um ator e uma chave por agente.** Nunca entregue a um agente a chave de uma pessoa.
5. **Decisões humanas ficam com pessoas:** `confirm`, `accept` (e `approve`/`authorize` nos
   modos A e B), commit, pull request e merge.
6. **Permissões do Orca em Manual.** Worktree não é sandbox de segurança.
7. **Produção nunca.** A fábrica trabalha em `local`, `development` ou `test`.

## 4. Pré-requisitos

- Projeto num repositório Git com pelo menos um commit, com a V3 instalada e
  `python3 -m config.factory doctor` saindo 0 (guia de uso, seções 3 e 4). O instalador
  entrega `scripts/v3-agente` e `scripts/v3-orca.sh`.
- Orca instalado ([orca.dev/download](https://orca.dev/download), ou Homebrew
  `brew install --cask stablyai/orca/orca`), com o CLI registrado em
  **Settings → General → Orca CLI**. No Linux o comando é `orca-ide`.
- Claude Code e Codex (ou os agentes que você escolher) instalados e autenticados.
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

As chaves humanas (`~/.ssh/harness-owner`, `~/.ssh/harness-reviewer`) têm senha e ficam no
ambiente de cada titular.

### 5.2 Cadastro e política

Cadastre os cinco atores da seção 2 com `python3 -m config.factory configure` (informe os
`.pub`). Num cadastro existente, o responsável acrescenta os atores em
`.harness/factory-trust.json` (uma chave por ator, sem repetir). A política precisa permitir
o modo C:

```json
{"targets": {"workspace": "local"}, "max_mode": "C", "acceptance": "human"}
```

Confira:

```bash
python3 -m config.factory doctor     # "configured": true, "issues": []
```

### 5.3 Orca

1. Registre o repositório no Orca. O checkout registrado é o checkout principal.
2. **Settings → Agents → Agent Permissions → Manual.** Por padrão o Orca preenche a opção que
   desliga as confirmações de cada agente (por exemplo `--dangerously-skip-permissions` no
   Claude Code e `--yolo` em outros).
3. Deixe **desligado** "Let coordinators approve worker permission prompts".
4. **Settings → Experimental**: ative a orquestração e confira com `orca status --json`.
5. **Project Settings → Secrets & environment**: crie as variáveis abaixo. O Orca as injeta nos
   terminais, agentes e scripts das worktrees.

| Variável | Valor |
|---|---|
| `HARNESS_ROOT` | Caminho absoluto do checkout principal, por exemplo `/Users/voce/projetos/app` |
| `HARNESS_AGENT_KEYS` | `~/.harness-agentes` expandido, por exemplo `/Users/voce/.harness-agentes` |

6. `orca.yaml` na raiz do projeto, para conferir a V3 antes de cada agente começar:

```yaml
scripts:
  setup: |
    test -n "$HARNESS_ROOT"
    test "$HARNESS_ROOT" = "$ORCA_ROOT_PATH"
    cd "$HARNESS_ROOT" && python3 -m config.factory doctor
setupAgentStartupPolicy: wait-for-setup
```

Se `ORCA_ROOT_PATH` não bater com o caminho que você usa (por exemplo, com links simbólicos),
remova a segunda linha.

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

## 7. Passo 2: o coordenador planeja

No Orca, abra um terminal **no checkout principal**, inicie o Claude Code e cole o prompt:

```text
Você é o coordenador da iniciativa V3 "textkit-01" neste checkout principal.
Seu ator é "coordenador" (papel planner). Sua chave: $HARNESS_AGENT_KEYS/coordenador.
Leia docs/harness-v3-orca.md, seções 2 (sua ficha), 7 e 8.

Regras:
- Chame a V3 só por scripts/v3-agente, sempre com o slug na frente do comando:
  HARNESS_SLUG=textkit-01 scripts/v3-agente next
- Você nunca assina confirm, approve, authorize, accept, reject ou handoff.
- Nunca use chaves de pessoas. Não faça commit, push nem merge.

Passos:
1. Escreva docs/textkit-01/requirements.md e registre:
   HARNESS_SLUG=textkit-01 scripts/v3-agente registrar coordenador requirements docs/textkit-01/requirements.md
2. Escreva docs/textkit-01/design.md e registre:
   HARNESS_SLUG=textkit-01 scripts/v3-agente registrar coordenador design docs/textkit-01/design.md
3. Grave o plano em docs/textkit-01/plano.json e envie:
   HARNESS_SLUG=textkit-01 scripts/v3-agente planejar coordenador docs/textkit-01/plano.json
4. Rode `HARNESS_SLUG=textkit-01 scripts/v3-agente next` e siga para o despacho (seção 8 do guia).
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

No modo C, as duas tarefas sem dependência ficam `ready` logo depois do plano.

## 8. Passo 3: o coordenador despacha os workers

Continue no mesmo prompt do coordenador:

```text
5. Crie a run: orca orchestration run-create --objective "textkit-01"
6. Para cada tarefa em ready no `scripts/v3-agente next`:
   orca orchestration task-create --task-title "<id>" --spec "<brief do worker da seção 9, preenchido>"
   orca orchestration worker-start --task <taskId> --worktree new-child --agent <agente> --setup run --name <ator>
   Use slug → worker-1 com --agent codex e palavras → worker-2 com --agent claude.
7. Encerre o turno. Quando o Orca acordar você, leia as mensagens com
   orca orchestration check --run <runId>
   e rode `HARNESS_SLUG=textkit-01 scripts/v3-agente next`.
8. Quando houver tarefas em review, avise a pessoa revisora com o id da tarefa, a worktree e o
   caminho .harness/factory/results/<token>/proposal.json. Não aceite.
9. Quando leia-me ficar ready, despache para worker-1 do mesmo jeito.
10. Se uma tarefa voltar para ready depois de rejeitada, reinicie o worker com
    --retry-of <dispatchId> e inclua o motivo da rejeição.
11. Termine quando `scripts/v3-agente next` responder settled.
```

## 9. Passo 4: os workers implementam e entregam

Brief que o coordenador coloca no `--spec` (exemplo da tarefa `slug`):

```text
Você é o worker "worker-1" da iniciativa V3 "textkit-01", na tarefa "slug".
Leia docs/harness-v3-orca.md, seção 2 (ficha do worker).
Objetivo: Implementar slugify com teste.
Arquivos que você deve produzir, e somente eles: textkit/slug.py, tests/test_slug.py
Critério de prova: /usr/bin/python3 -m unittest tests/test_slug.py
Requisitos: docs/textkit-01/requirements.md no checkout principal ($HARNESS_ROOT).

Regras:
- Trabalhe só nesta worktree. Não altere arquivos fora da lista.
- Só biblioteca padrão, compatível com Python 3.9.
- Não faça commit, push nem merge. Não use chaves de pessoas.

Passos:
1. Implemente os arquivos e rode: /usr/bin/python3 -m unittest tests/test_slug.py
2. Só depois de pronto, entregue pela V3:
   HARNESS_SLUG=textkit-01 scripts/v3-agente entregar slug worker-1
3. Reporte uma única vez ao coordenador, mesmo em caso de falha:
   orca orchestration send --to <coordenador> --type worker_done --task-id <taskId> --dispatch-id <dispatchId> --outcome succeeded --files-modified "textkit/slug.py,tests/test_slug.py" --subject "slug" --body "<o que foi feito e a saída da entrega>"
   Use --outcome failed só se não conseguiu terminar.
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

Saída de `scripts/v3-agente entregar` (duas linhas: a execução da prova e o envio para revisão):

```json
{"ok": true, "slug": "textkit-01", "next": {"action": "claim", "ready": ["palavras"], "running": ["slug"], ...}, "proposal": ".harness/factory/results/<token>/proposal.json", "output": "...", "execution": "...", "spec": "..."}
{"ok": true, "slug": "textkit-01", "next": {"action": "claim", "ready": ["palavras"], "running": [], "review": ["slug"], ...}}
```

O worker-2 faz o mesmo com `palavras`. Depois das duas entregas:

```json
{"ok": true, "slug": "textkit-01", "next": {"action": "accept", "ready": [], "running": [], "review": ["slug", "palavras"], "parked": []}, ...}
```

O que `scripts/v3-agente entregar` faz, na worktree: lê no checkout principal o `paths` da tarefa, monta a
proposta com o conteúdo desses arquivos, reserva (`claim`), envia (`execute`, que roda a prova
no sandbox e grava a evidência) e manda para revisão (`submit`). Se faltar um arquivo, nada é
reservado. Se a prova falhar, a tentativa é consumida e a tarefa volta a `ready` até esgotar
`attempts`.

## 10. Passo 5: você revisa e aceita

1. No Orca, abra a worktree da tarefa e revise o diff. Use **Annotate AI Diff** para devolver
   comentários de linha ao agente, se quiser ajustes antes do aceite.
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
respondeu `{"ok": false, "error": "ator não autorizado para a operação"}`. Para devolver uma
tarefa, o revisor usa `reject` com o mesmo formato, e o coordenador reinicia o worker.

## 11. Passo 6: integração

O aceite não copia arquivos nem faz merge. Na worktree de cada tarefa aceita:

```bash
HARNESS_SLUG=textkit-01 scripts/v3-agente conferir slug
```

```json
{"task": "slug", "accepted": true, "divergentes": []}
```

`conferir` sai 0 só se a tarefa foi aceita e os arquivos da worktree são iguais à proposta
aceita. Se sair 1, a saída lista os arquivos divergentes: alguém alterou a worktree depois do
aceite. Volte à revisão.

Com `conferir` verde, você (não o agente):

1. roda `/validar` na worktree;
2. faz commit e abre o pull request pelo Orca, seguindo a higiene Git do projeto (branch
   `tipo/escopo`, título `tipo(escopo): resumo`, acordo explícito antes de commit e push);
3. faz o merge pelo processo do projeto;
4. remove a worktree no Orca.

## 12. Passo 7: a tarefa dependente e o fechamento

Com `slug` e `palavras` no `main`, o coordenador despacha `leia-me` para o worker-1. A nova
worktree já tem o código das duas funções. O worker escreve `docs/textkit.md` (com o nome
`contar_palavras`, exigido pela prova), entrega com `scripts/v3-agente entregar leia-me worker-1`, e o
revisor aceita:

```json
{"ok": true, "slug": "textkit-01", "next": {"action": "settled", "ready": [], "running": [], "review": [], "parked": []}, ...}
```

Depois da integração de `leia-me`, feche:

```bash
cd "$HARNESS_ROOT"
python3 -m config.factory next textkit-01     # "action": "settled"
python3 -m config.factory audit textkit-01    # {"ok": true, "verified": 16}
```

O número de `verified` conta as decisões assinadas e conferidas da iniciativa (16 nesta
execução).

## 13. Variantes

### 13.1 Sem a orquestração experimental

Você faz o papel do coordenador no despacho. Para cada tarefa pronta:

```bash
orca worktree create --name textkit-01-slug --agent codex --setup run --prompt "<brief da seção 9>" --json
```

O resto é igual: o worker entrega com `scripts/v3-agente entregar`, e você revisa, aceita e integra.

### 13.2 Corrida entre agentes

Para uma tarefa difícil, abra duas ou três worktrees com agentes diferentes e o mesmo brief,
mas **sem** o passo de entrega. Compare os diffs no Orca, escolha a melhor e só nela rode
`scripts/v3-agente entregar`. A V3 aceita uma reserva por vez por tarefa. Remova as outras worktrees.

### 13.3 Modo B, supervisionado

Declare `"autonomy": "B"` na intenção. Depois do plano, você assina `approve` e um
`authorize` por tarefa (guia de uso, seção 7.5). O coordenador só despacha as tarefas que
aparecem em `ready`.

## 14. Segurança e limites

- **Worktree não é sandbox.** O agente roda com as permissões do seu usuário. Mantenha
  permissões Manual no Orca. Os hooks do projeto (`.claude/`) continuam valendo quando o
  Orca abre o Claude Code na worktree, incluindo o freio de comandos destrutivos.
- **Chaves de agente sem senha** podem ser usadas por qualquer processo com acesso ao disco.
  Por isso servem só para `planner` e `worker`. Em incidente:
  `python3 -m config.factory.admin stop --slug textkit-01` e
  `python3 -m config.factory.admin revoke --actor worker-N`.
- **A V3 valida a proposta, não o resto da worktree.** Por isso o `conferir` e a revisão do
  diff completo antes do merge são obrigatórios.
- **Custos.** Cada agente usa a sua assinatura ou conta no provedor. A V3 não mede esse custo.
- **Produção.** A fábrica não escreve nem exclui em produção. Esses pedidos terminam em
  `handoff` humano (guia de uso, seção 11).
- **Orca.** A orquestração é experimental, e as opções podem mudar entre versões. Este guia
  não foi executado com o Orca instalado.

## 15. Solução de problemas

| Sintoma | Causa e solução |
|---|---|
| `iniciativa ausente` | `HARNESS_ROOT` aponta para a worktree, não para o checkout principal |
| `destino ou efeito divergente` | Reserva com destino diferente da intenção. Use `scripts/v3-agente entregar`, que copia o destino da intenção |
| `hora de reserva fora da janela de 120 segundos` | Relógio errado ou demora entre desafio e reenvio. Rode `scripts/v3-agente entregar` de novo |
| `reserva inválida ou vencida` | Mais de 15 minutos entre a reserva e o envio. Programe antes, reserve no fim |
| `proposta fora do escopo` | Os arquivos da proposta não são exatamente os `paths` da tarefa |
| `No such file or directory: '<arquivo>'` | Falta um arquivo da lista na worktree. Nada foi reservado |
| `teste recusado ou falhou no sandbox` | A prova falhou. Rode o mesmo `check` na worktree com `/usr/bin/python3` (sintaxe 3.9, só biblioteca padrão) |
| `programa de teste inválido` | O `check` usa um programa fora de `/usr/bin/python3`, `grep`, `cmp` e `test` |
| `tarefa indisponível para despacho` | Tarefa já reservada, em revisão ou com dependência pendente. Rode `scripts/v3-agente next` |
| `ator não autorizado para a operação` | Chave ou papel errado. Worker assina com `worker-N`, coordenador com `coordenador` |
| Setup da worktree falha no `doctor` | `HARNESS_ROOT` ausente ou errado, ou a V3 do checkout principal tem pendências |

Relacionado: [Guia de uso da V3](harness-v3-guia.md) · [Referência do protocolo](harness-v3.md) ·
[Mesmo caso no Grok Build](harness-v3-grok-build.md) · [Mesmo caso no Hermes](harness-v3-hermes.md) ·
[Documentação do Orca](https://orca.dev/docs) · [Orquestração do Orca](https://orca.dev/docs/cli/orchestration)
