# Guia de uso do Harness Canônico V3

Este guia leva um projeto do zero até o uso diário da V3: instalar, validar, deixar o
repositório em conformidade e operar, do modo assistido ao autônomo. Ele também cobre o uso
com Claude Code, Cursor, Codex, GitHub Copilot, Grok Build e Hermes.

A referência do protocolo continua em [harness-v3.md](harness-v3.md). A homologação está em
[harness-v3-qualification.md](harness-v3-qualification.md), o serviço medidor, em
[harness-v3-medidor.md](harness-v3-medidor.md), e a fábrica autônoma com o Orca, em
[harness-v3-orca.md](harness-v3-orca.md). O mesmo caso de uso, com uma equipe de agentes, tem
guia próprio para o [Grok Build](harness-v3-grok-build.md) e para o [Hermes](harness-v3-hermes.md).

## Sumário

1. [O que é a V3 em uma página](#1-o-que-é-a-v3-em-uma-página)
2. [Pré-requisitos](#2-pré-requisitos)
3. [Instalação](#3-instalação)
4. [Validar a instalação](#4-validar-a-instalação)
5. [Checklist de conformidade do repositório de destino](#5-checklist-de-conformidade-do-repositório-de-destino)
6. [Conceitos para operar](#6-conceitos-para-operar)
7. [Passo a passo pelo terminal](#7-passo-a-passo-pelo-terminal)
8. [Os modos de autonomia na prática](#8-os-modos-de-autonomia-na-prática)
9. [Uso com cada cliente de IA](#9-uso-com-cada-cliente-de-ia)
10. [Operação contínua](#10-operação-contínua)
11. [Produção](#11-produção)
12. [Solução de problemas](#12-solução-de-problemas)
13. [Limites honestos](#13-limites-honestos)

---

## 1. O que é a V3 em uma página

A V3 é um **coordenador local** de trabalho de agentes. Ela não escreve código sozinha.
Ela organiza quem pode fazer o quê, em que ordem e com que prova, e guarda tudo num
registro auditável.

- **Intenção:** todo trabalho começa com uma intenção declarada: objetivo, ambiente, destino,
  efeito (ler, escrever, excluir), classificação de dados (SI), risco, escopo e autonomia.
- **Rota:** pelo escopo e pelo risco, a CLI recomenda uma rota: `vibe` (Vibe Coding), `dev`
  (Dev Loop), `sdd` (SDD) ou `mesh` (fluxo completo). A pessoa responsável escolhe.
- **Autonomia:** de A (assistida) a C (autônoma), com D (adaptativa ao risco). O projeto
  define um teto.
- **Assinaturas:** cada decisão protegida é assinada com uma chave SSH Ed25519 do titular.
  O agente nunca assina por uma pessoa.
- **Prova e aceite:** cada tarefa gera evidência. Quem executa não aceita a própria entrega.
- **Produção:** escrita ou exclusão em produção nunca é executada pela V3. Termina num
  encaminhamento assinado para o processo humano da organização.

Tudo roda pela CLI `python3 -m config.factory`, na raiz do projeto de destino. Os agentes
(Claude Code, Cursor, Codex, Copilot, Grok Build, Hermes) apenas conduzem essa CLI seguindo
as instruções instaladas.

## 2. Pré-requisitos

| Item | Para quê | Como conferir |
|---|---|---|
| Bash | Launcher `./install-harness` | `bash --version` |
| Python 3.11+ | Instalador e CLI (a CLI aceita 3.10+) | `python3 --version` |
| OpenSSH 8.1+ em `/usr/bin/ssh-keygen` (assinaturas `-Y sign`) | Assinar e verificar decisões | `ssh -V` |
| Sandbox nativo | Isolar a prova das tarefas | macOS: `/usr/bin/sandbox-exec`. Linux: `bwrap` |
| Docker | Somente se usar clientes de IA em contêiner | `docker version` |
| Git com um commit | Somente para tarefas com `workspace: git` | `git rev-parse HEAD` |

O instalador usa só a biblioteca padrão do Python. Ele não instala Docker, clientes de IA,
imagens nem credenciais.

## 3. Instalação

Execute sempre a partir da raiz do **canônico** (este repositório). O destino pode estar
vazio ou já ter código.

### 3.1 Menu guiado

```bash
./install-harness
```

| Opção | O que faz |
|---|---|
| 1 | Cria um projeto novo do zero |
| 2 | Traz o harness para um projeto existente (instala ou atualiza) |
| 3 | Revisa a migração da V2 para a V3 antes de instalar |
| 4 | Confere provedores e imagens locais (`config.factory.admin providers`) |
| 5 | Cadastra identidades públicas (`config.factory configure`) |
| 6 | Configura limites, autonomia e aceite (`config.factory.admin limits`) |
| 7 | Diagnostica a instalação (`config.factory doctor`) |
| 8 | Roda o laboratório local sem chamadas externas (`config.factory.qualification run --native`) |

As opções 4 a 8 rodam dentro do destino informado. Depois das opções 1 a 3, o instalador
mostra as stacks disponíveis (padrão, todas, só núcleo ou personalizado).

### 3.2 Projeto novo

```bash
mkdir -p /caminho/do/projeto
./install-harness /caminho/do/projeto --category-preset detected --dry-run   # só mostra o plano
./install-harness /caminho/do/projeto --category-preset detected             # aplica
```

Presets: `detected` (stacks detectadas), `all` (todas) e `core_only` (só o núcleo). Para
incluir uma stack não detectada: `--force-category NOME`. Para tirar uma:
`--exclude-category NOME`.

### 3.3 Projeto existente

```bash
./install-harness /caminho/do/projeto --dry-run
./install-harness /caminho/do/projeto
```

- O instalador nunca sobrescreve um arquivo existente sem perguntar.
- `--yes` roda sem perguntas e **mantém** tudo o que já existe.
- Para automação: `--json` imprime o plano, e `--decisions-file decisoes.json` aplica
  decisões `{"caminho": "keep|overwrite|merge"}` sem prompt.
- Se o projeto já tem `config/` ou `docs/` próprios, a pasta é preservada e as partes da V3
  (`config/factory`, gates e documentos da V3) são oferecidas separadamente.
- Revise conflitos em `config/`, `docs/`, `AGENTS.md` e `.github/copilot-instructions.md`.
  Instruções personalizadas do projeto têm prioridade; integre a orientação da V3 nelas.

### 3.4 Migração da V2

Use a opção 3 do menu para revisar antes. Preserve os registros originais. Iniciativas
anteriores ao protocolo assinado não continuam: abra uma intenção nova para o trabalho
restante e não reutilize autorizações antigas. O histórico continua consultável com
`python3 -m config.factory history SLUG`.

### 3.5 Provisionamento repetível

Para instalar vários projetos com os mesmos cadastros públicos:

```bash
./install-harness /caminho/do/projeto --factory-setup /pasta/com/cadastros-publicos
```

A pasta pode ter `factory-policy.json`, `factory-trust.json`, `factory-providers.json`,
`factory-limits.json` e `factory-revocations.json`. Só arquivos **ausentes** no destino são
preenchidos. Nunca coloque chaves privadas, credenciais, bases SQLite ou evidências nessa
pasta.

### 3.6 O que a instalação entrega

| Caminho no destino | Conteúdo |
|---|---|
| `config/factory/` | Coordenador V3 (CLI, motor, isolamento, homologação) |
| `config/budget_gate/`, `config/evidence_gate/` | Gates usados pela V3 |
| `.harness/factory-policy.json` | Destinos, teto de autonomia e modalidade de aceite |
| `.harness/factory-trust.json` | Identidades públicas (nasce vazio) |
| `.harness/factory-providers.json` | Imagens dos clientes de IA (nasce vazio) |
| `.harness/factory-limits.json` | Limites de concorrência, tempo e recursos |
| `.harness/factory-revocations.json` | Identidades revogadas |
| `docs/harness-v3*.md` | Este guia, a referência, a homologação e o medidor |
| `.claude/skills/harness-v3/`, `.cursor/skills/harness-v3/`, `.agents/skills/harness-v3/` | Skill da V3 |
| `.claude/commands/intencao.md` (e espelho no Cursor) | Comando `/intencao` |
| `AGENTS.md`, `.github/copilot-instructions.md` | Orientação para Codex, Copilot, Grok Build e Hermes |

Os arquivos `.harness/factory-*.json` são sementes: uma reinstalação os preserva.

## 4. Validar a instalação

Todos os comandos desta seção rodam na **raiz do projeto de destino**.

### 4.1 Diagnóstico

```bash
python3 -m config.factory doctor
```

Sai 0 quando `configured` é `true` e 1 enquanto houver pendências. Exemplo de saída logo
após instalar:

```json
{"version": 3, "configured": false,
 "issues": ["cadastre chaves públicas em factory-trust.json", "papéis ausentes: human, planner, worker"],
 "targets": {"workspace": "local"},
 "clients": {"claude": {"configured": false, "binary_on_host": true}, "...": "..."}}
```

| Pendência | Como resolver |
|---|---|
| `cadastre chaves públicas em factory-trust.json` | Seção 4.2 |
| `papéis ausentes: ...` | Cadastre ao menos um ator para cada papel citado |
| `OpenSSH ausente` | Instale OpenSSH com `/usr/bin/ssh-keygen` |
| `sandbox ausente` | macOS: `sandbox-exec`. Linux: instale Bubblewrap (`bwrap`) |
| `Docker ausente` | Só aparece se houver provedores cadastrados |
| `integrar orientação V3 em ARQUIVO` | O arquivo não menciona `config.factory`. Integre a orientação da V3 nele |

`binary_on_host: true` só diz que existe um executável com aquele nome no `PATH`. Um atalho
pode apontar para outro produto. O adaptador confere a identidade dentro da imagem.

### 4.2 Chaves e papéis

Cada pessoa ou serviço gera a **própria** chave, no próprio ambiente:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/harness-owner -C ""
```

A chave privada nunca sai desse ambiente. Só o `.pub` é usado no cadastro.

| Papel | Quem é | Obrigatório |
|---|---|---|
| `human` | Responsável que confirma intenções, aprova e aceita | Sim |
| `planner` | Quem assina planos (pessoa ou agente planejador) | Sim |
| `worker` | Executor que reserva, executa e envia tarefas | Sim |
| `supervisor` | Aceite por supervisor | Se `acceptance` for `supervisor` |
| `quality`, `architecture`, `security` | Painel de três chaves | Se `acceptance` for `panel` ou `supervisor` |
| `auditor` | Parecer independente da homologação | Só para homologar |
| `meter` | Serviço medidor de custo | Só para homologar clientes sem teto local |

Cadastro inicial (interativo, só funciona com o cadastro vazio):

```bash
python3 -m config.factory configure
```

Para cada ator, informe identificador, papel e caminho do `.pub`. Enter vazio encerra.
Digite `CADASTRAR` para confirmar. Regras: uma chave por ator, nenhuma chave repetida entre
atores, identificadores em minúsculas (`[a-z0-9][a-z0-9_-]`).

Depois do cadastro, `doctor` deve sair 0. Para trocar ou revogar chaves, veja a seção 10.

### 4.3 Política de destinos

`.harness/factory-policy.json` diz quais destinos existem, em que ambiente cada um está, o
teto de autonomia e o aceite:

```json
{
  "targets": {"workspace": "local", "sandbox": "test", "portal": "production"},
  "max_mode": "B",
  "acceptance": "human"
}
```

- `targets`: um identificador por destino real. Ambientes: `local`, `development`, `test`,
  `staging`, `production`. Edite esse campo direto no arquivo, em ambiente administrado.
- `max_mode`: teto de autonomia (`A`, `B` ou `C`). O padrão instalado é `C`.
- `acceptance`: `human`, `supervisor` ou `panel`.

`max_mode` e `acceptance` também podem ser alterados pela opção 6 do menu ou por
`python3 -m config.factory.admin limits` (confirma com `APLICAR`).

### 4.4 Limites

`.harness/factory-limits.json` (padrões instalados):

| Chave | Padrão | Significado |
|---|---|---|
| `global` | 8 | Execuções simultâneas no pool |
| `project` | 4 | Por projeto |
| `initiative` | 3 | Por iniciativa |
| `provider` | 2 | Por provedor |
| `seconds` | 300 | Tempo máximo de execução do cliente |
| `check_seconds` | 60 | Tempo máximo da prova |
| `output_bytes` | 2097152 | Saída máxima |
| `cpu`, `memory_mb`, `pids`, `tmp_mb` | 1, 1024, 96, 128 | Recursos do contêiner |
| `failures`, `cooldown` | 3, 300 | Disjuntor por provedor (falhas seguidas e pausa em segundos) |

Os limites só podem ser reduzidos. Para compartilhar o pool entre projetos no mesmo host,
defina `HARNESS_FACTORY_POOL` com o mesmo caminho absoluto, privado e local.

### 4.5 Provedores (opcional)

Só é preciso se tarefas forem executadas por clientes de IA em contêiner.

```bash
python3 -m config.factory.admin providers
```

A saída mostra, por cliente, `host` (executável no PATH), `credential` (variável de acesso
presente) e `image_ready` (imagem local). Cadastre em `.harness/factory-providers.json` só
imagens administradas, fixadas por digest (`...@sha256:<64 hex>`), com rede `none` ou
`harness-v3-egress`. Use `providers --pull` somente quando a transferência estiver
autorizada. Detalhes na seção "Provedores" de [harness-v3.md](harness-v3.md).

### 4.6 Laboratório local

```bash
python3 -m config.factory.qualification run --native
python3 -m config.factory.qualification gate
```

O laboratório testa o sandbox nativo com leitura permitida e negada, sem chamar modelos.
Num projeto instalado, o esperado é `native: PASS` e o restante `BLOCKED`. O `gate` sai 1
com pendências e 2 com erro ou evidência inválida. Isso é normal: a homologação completa
exige provas externas (seção 13 e [harness-v3-qualification.md](harness-v3-qualification.md)).

## 5. Checklist de conformidade do repositório de destino

Um repositório está conforme a metodologia V3 quando todos os itens abaixo estão verdes.

| # | Item | Como verificar |
|---|---|---|
| 1 | Instalação aplicada e conflitos revisados | `./install-harness DESTINO --dry-run` não mostra pendências inesperadas |
| 2 | Contexto do projeto reescrito | `CLAUDE.md`, `AGENTS.md`, `CONTEXT.md` e `README.md` falam do projeto, não do canônico (passo `CONTEXT_REBIND` do instalador; use `/grill-with-docs` e `/grill-me`) |
| 3 | Orientação V3 integrada | `doctor` sem `integrar orientação V3 em ...` |
| 4 | Identidades cadastradas, uma chave por ator | `doctor` com `configured: true` |
| 5 | Chaves privadas fora do projeto | Nenhum arquivo de chave privada no repositório; o pre-commit de segredos ajuda, mas não garante |
| 6 | Destinos cadastrados com o ambiente correto | `targets` em `factory-policy.json` revisado pelo responsável |
| 7 | Teto de autonomia e aceite definidos | `max_mode` e `acceptance` coerentes com o risco do projeto |
| 8 | Cadastros protegidos contra o executor | `.harness/factory-*.json` alteráveis só por administradores |
| 9 | SI declarada | Se houver dados pessoais (SI C), `[AVISO_LGPD]` no `CLAUDE.md` e regras de PII do domínio |
| 10 | Sem credenciais de escrita em produção para agentes | Revisão de variáveis e segredos do ambiente do executor |
| 11 | Gate de qualidade verde | `/validar` (ruff, mypy, pytest) |
| 12 | Githooks ativos, após acordo | `./scripts/bootstrap-githooks.sh` |
| 13 | Laboratório local executado | `qualification run --native` com `native: PASS` |
| 14 | Provedores fixados por digest (se usados) | `admin providers` com `image_ready: true` |

A conformidade é local. Ela não é homologação: homologar exige as provas externas descritas
em [harness-v3-qualification.md](harness-v3-qualification.md).

## 6. Conceitos para operar

### 6.1 A intenção

```json
{
  "goal": "Documentar o comando de exportação",
  "environment": "local",
  "target": "workspace",
  "effect": "write",
  "si": "A",
  "risk": "low",
  "scope": "small",
  "autonomy": "C"
}
```

| Campo | Valores |
|---|---|
| `goal` | Texto de 1 a 500 caracteres, sem dados pessoais |
| `environment` | `local`, `development`, `test`, `staging`, `production` |
| `target` | Identificador cadastrado em `targets`, no mesmo ambiente |
| `effect` | `read`, `write`, `delete` |
| `si` | `A` dados abertos ou sintéticos · `B` metadados internos · `C` pode haver dados pessoais · `D` classificação legada de risco produtivo |
| `risk` | `low`, `medium`, `high` |
| `scope` | `small`, `task`, `project`, `cross` |
| `autonomy` | `A`, `B`, `C`, `D` |

O risco é elevado a `high` automaticamente se o ambiente for `production`, o efeito for
`delete` ou a SI for `C` ou `D`.

### 6.2 Rota recomendada

| Escopo | Rota | Artefatos antes do plano |
|---|---|---|
| `small` | `vibe` | Nenhum |
| `task` | `dev` | `brief` |
| `project` | `sdd` | `requirements`, `design` |
| `cross` | `mesh` | `requirements`, `design`, `review` |

Risco alto troca a rota para `sdd` (exceto `mesh`). Risco médio troca `vibe` por `dev`. A
recomendação é só uma sugestão: a pessoa escolhe a rota no `confirm`.

### 6.3 Autonomia efetiva e aceite

- `D` vira `C` com risco baixo, `B` com médio e `A` com alto.
- A autonomia efetiva nunca passa do `max_mode` do projeto.
- O aceite é sempre humano no modo A ou em produção. Com risco alto, `supervisor` vira `panel`.

### 6.4 Assinatura: desafio, assinatura, reenvio

Toda operação protegida segue três passos:

```bash
# 1. Gere o desafio (não muda nada)
python3 -m config.factory confirm demo '{"actor":"owner","route":"vibe"}' --challenge > decisao.json
# 2. O titular lê e assina, no ambiente dele
ssh-keygen -Y sign -f ~/.ssh/harness-owner -n harness-v3 decisao.json
# 3. Reenvie o mesmo pedido com a assinatura
python3 -m config.factory confirm demo '{"actor":"owner","route":"vibe"}' --signature decisao.json.sig
```

- O documento assinado inclui o estado atual. Se o estado mudar entre o desafio e o
  reenvio, gere um desafio novo.
- Use um arquivo novo por decisão. Não versione esses arquivos.
- O corpo pode vir como JSON literal, `@arquivo.json` ou `-` (stdin).

Atalho opcional para quem assina **as próprias** decisões no próprio terminal:

```bash
assinar() {  # assinar CHAVE ACAO SLUG CORPO [opções]
  local chave=$1 acao=$2 slug=$3 corpo=$4; shift 4
  local doc; doc=$(mktemp -t harness-decisao).json
  python3 -m config.factory "$acao" "$slug" "$corpo" "$@" --challenge > "$doc" || { cat "$doc"; return 1; }
  cat "$doc"; read -r "?Assinar este documento? [s/N] " ok; [ "$ok" = s ] || return 1
  ssh-keygen -Y sign -q -f "$chave" -n harness-v3 "$doc" &&
  python3 -m config.factory "$acao" "$slug" "$corpo" "$@" --signature "$doc.sig"
}
```

(O `read -r "?..."` é sintaxe do zsh; no Bash use `read -rp "..." ok`.)

### 6.5 `next` é a bússola

`python3 -m config.factory next SLUG` diz sempre qual é o próximo passo:

| `next.action` | Significado |
|---|---|
| `confirm` | Escolher a rota |
| `record` | Registrar o artefato indicado em `stage` |
| `plan` | Enviar o plano |
| `approve` | Aprovar o plano (modos A e B) |
| `authorize` | Autorizar as tarefas listadas (modos A e B) |
| `claim` | Há tarefas em `ready` para reservar |
| `wait` | Tarefas em execução |
| `accept` | Tarefas em `review` aguardando aceite |
| `replan` | Tarefas esgotaram tentativas e nada foi aceito ainda |
| `new_intent` | Tarefas esgotadas depois de entregas aceitas: abra outra intenção |
| `human_production_handoff` | Mutação em produção: só encaminhamento humano |
| `settled` | Tudo aceito |

## 7. Passo a passo pelo terminal

Exemplo completo, testado num projeto recém-instalado, com uma tarefa local. Atores:
`owner` (human), `designer` (planner), `writer` (worker) e `reviewer` (human). Troque `demo`
pelo seu slug.

### 7.1 Abrir a intenção

```bash
python3 -m config.factory propose demo '{"goal":"Criar guia de exemplo","environment":"local","target":"workspace","effect":"write","si":"A","risk":"low","scope":"small","autonomy":"C"}'
```

Saída:

```json
{"ok": true, "slug": "demo", "next": {"action": "confirm"},
 "decision": {"recommended": "vibe", "effective": "C", "risk": "low", "acceptance": "human", "external_only": false}}
```

### 7.2 Confirmar a rota (human)

```bash
assinar ~/.ssh/harness-owner confirm demo '{"actor":"owner","route":"vibe"}'
```

### 7.3 Registrar artefatos (rotas `dev`, `sdd` e `mesh`)

Para cada `stage` pedido por `next`, registre um arquivo com conteúdo próprio:

```bash
assinar ~/.ssh/harness-designer record demo '{"stage":"requirements","path":"requirements.md"}' --actor designer
```

No modo A quem assina `record` é `human`. Nos demais, `planner`. Cada fase exige um arquivo
diferente das anteriores.

### 7.4 Enviar o plano (planner)

`plano.json`:

```json
{"tasks":[{"id":"guia","seam":"docs","lane":"writers","leg":"Criar exemplo verificável",
  "paths":["guia.md"],"needs":[],"criterion":"conteudo","attempts":2,
  "runtime":{"provider":"local","inputs":[],"workspace":"snapshot",
             "check":["/usr/bin/grep","-q","Exemplo","guia.md"]}}]}
```

```bash
assinar ~/.ssh/harness-designer plan demo @plano.json --actor designer
```

- `paths`: arquivos que a tarefa pode produzir. `needs`: dependências entre tarefas.
- `runtime.check`: prova executada no sandbox, com argumentos literais.
- `workspace`: `snapshot` (sem Git) ou `git` (worktree temporária, exige commit).
- `priority` (0 a 9) é opcional e ordena as tarefas prontas.
- Para planos maiores, monte uma receita e use `compile` para revisar o plano e as ondas de
  execução antes de enviá-lo (formato em [harness-v3.md](harness-v3.md)).

### 7.5 Aprovar e autorizar (só modos A e B)

```bash
assinar ~/.ssh/harness-owner approve demo '{"actor":"owner","digest":"DIGEST"}'
assinar ~/.ssh/harness-owner authorize demo '{"actor":"owner","task":"guia","digest":"DIGEST"}'
```

`DIGEST` é o valor devolvido pelo `plan`. No modo C esses passos não existem: a política
libera o plano e as tarefas.

### 7.6 Reservar, executar e enviar (worker)

```bash
T=$(date +%s)
assinar ~/.ssh/harness-writer claim demo "{\"actor\":\"writer\",\"task\":\"guia\",\"target\":\"workspace\",\"environment\":\"local\",\"effect\":\"write\",\"issued_at\":$T}"
TOKEN=$(python3 -m config.factory inspect demo | python3 -c 'import sys,json;print(json.load(sys.stdin)["state"]["jobs"]["guia"]["token"])')
assinar ~/.ssh/harness-writer execute demo "{\"actor\":\"writer\",\"task\":\"guia\",\"token\":\"$TOKEN\",\"proposal\":{\"files\":{\"guia.md\":\"Exemplo de uso\"}}}"
assinar ~/.ssh/harness-writer submit demo "{\"actor\":\"writer\",\"task\":\"guia\",\"token\":\"$TOKEN\"}"
```

- `issued_at` é um horário Unix recente: a reserva é recusada fora de uma janela de 120
  segundos. Use o mesmo valor no desafio e no reenvio.
- A reserva dura 15 minutos. Para devolver antes, use `release` com o mesmo corpo de `submit`.
- Com cliente de IA em contêiner, envie `"proposal": null` e o executor chama o cliente.
- Erro de execução consome uma tentativa (`attempts`).

### 7.7 Revisar e aceitar (outra pessoa)

```bash
python3 -m config.factory inspect demo
cat .harness/factory/results/$TOKEN/proposal.json
ls  .harness/evidence-gate/logs/$TOKEN/
HASH=$(python3 -m config.factory inspect demo | python3 -c 'import sys,json;print(json.load(sys.stdin)["state"]["jobs"]["guia"]["evidence"])')
assinar ~/.ssh/harness-reviewer accept demo "{\"actor\":\"reviewer\",\"role\":\"human\",\"task\":\"guia\",\"evidence\":\"$HASH\"}"
```

Quem executou ou já votou não pode aceitar. Para devolver a tarefa, use `reject` com o mesmo
formato. Com tudo aceito, `next` responde `settled`.

### 7.8 Integrar a proposta

O aceite **não** copia arquivos para o projeto nem publica nada. Quem integra aplica a
proposta revisada (`proposal.json`) pelo processo de mudança do projeto: branch, `/validar`,
revisão e pull request.

### 7.9 Auditar

```bash
python3 -m config.factory audit demo     # {"ok": true, "verified": N}: assinaturas e cadeia conferidas
python3 -m config.factory history demo   # eventos da iniciativa
```

## 8. Os modos de autonomia na prática

### 8.1 Quem assina o quê

| Passo | A, assistida | B, supervisionada | C, autônoma |
|---|---|---|---|
| `confirm` | human | human | human |
| `record` | human | planner | planner |
| `plan` | planner | planner | planner |
| `approve` | human | human | política (não existe) |
| `authorize` por tarefa | human | human | política (não existe) |
| `claim` | worker + coassinatura human (`--cosigner`, duas `--signature`) | worker | worker |
| `execute`, `submit`, `release` | worker | worker | worker |
| `accept`, `reject` | human | conforme `acceptance` | conforme `acceptance` |

Em qualquer modo, `execute` com SI C ou D e rede externa exige coassinatura humana.

### 8.2 Modo A, assistido

Para trabalho sensível ou de alto risco. Uma pessoa confirma cada fase, cada artefato, o
plano, cada tarefa, cada reserva e o aceite. Na reserva, passe `--cosigner owner` nos dois
pedidos e duas `--signature`, na ordem de `signers` do desafio.

### 8.3 Modo B, supervisionado

A pessoa aprova o plano e autoriza cada tarefa. Depois disso, os executores reservam e
entregam dentro do contrato, e o aceite segue a modalidade do projeto.

### 8.4 Modo C, autônomo

Depois da confirmação humana da intenção, o plano assinado pelo `planner` libera as tarefas
direto. Sequência real observada: `confirm` → `plan` → `claim` → `execute` → `submit` →
`accept` → `settled`. A autonomia termina no aceite: quem executa nunca aceita a própria
entrega, e produção continua fora.

Para operar em C:

1. Garanta `max_mode: "C"` em `factory-policy.json`.
2. Declare `"autonomy": "C"` (ou `"D"` com risco baixo).
3. Um agente planejador com chave `planner` assina o plano, e um ou mais executores com
   chave `worker` reservam as tarefas. Chaves de agentes ficam no ambiente do agente,
   separadas das chaves humanas.
4. Acompanhe com `next`, `inspect` e `audit`. Pare tudo a qualquer momento com
   `python3 -m config.factory.admin stop --slug demo` (seção 10).

### 8.5 Modo D, adaptativo

Declare `"autonomy": "D"` e deixe o risco decidir: baixo vira C, médio vira B, alto vira A,
sempre limitado por `max_mode`.

### 8.6 Do mais assistido ao mais autônomo

| Jeito de usar | Quem conduz a CLI | Quando usar |
|---|---|---|
| Terminal manual, modo A ou B | A pessoa, comando a comando (seção 7) | Aprender, auditar, trabalho sensível |
| Agente conduzindo, modo B | O agente roda `propose`, `next`, `plan`, `claim`... e pede à pessoa cada assinatura humana | Uso diário |
| Agente conduzindo, modo C | O agente planeja e executa com as próprias chaves `planner` e `worker`; a pessoa confirma a intenção e aceita | Tarefas de baixo risco, locais |
| Executores em contêiner | O coordenador chama clientes de IA isolados (`proposal: null`) | Paralelismo com limites por provedor |
| Equipe de agentes | Um agente coordenador e vários workers, cada um numa worktree Git, com entrega pela V3 | Paralelismo com agentes de terminal e revisão de diff: no [Orca](harness-v3-orca.md), no [Grok Build](harness-v3-grok-build.md) ou no [Hermes](harness-v3-hermes.md) |

## 9. Uso com cada cliente de IA

A V3 tem dois jeitos de usar um cliente de IA:

- **Como agente condutor:** o cliente abre o projeto, lê as instruções instaladas e conduz a
  CLI `python3 -m config.factory`, pedindo assinaturas humanas. Qualquer cliente que leia
  `AGENTS.md` ou `CLAUDE.md` serve.
- **Como executor em contêiner:** o coordenador roda o cliente numa imagem isolada para
  produzir a proposta de uma tarefa. Só os cinco clientes com adaptador:
  `claude`, `cursor`, `codex`, `copilot` e `hermes`.

| Cliente | Lê as instruções por | Entrada sugerida | Executor em contêiner |
|---|---|---|---|
| Claude Code | `CLAUDE.md`, skill `.claude/skills/harness-v3` | `/intencao` | Sim (`claude`) |
| Cursor | `.cursor/skills/harness-v3`, `.cursor/commands/intencao.md` | `/intencao` | Sim (`cursor-agent`) |
| Codex | `AGENTS.md`, `.agents/skills/harness-v3` | "Siga o protocolo de docs/harness-v3.md" | Sim (`codex`) |
| GitHub Copilot | `.github/copilot-instructions.md` | "Siga o protocolo de docs/harness-v3.md" | Sim (`copilot`) |
| Grok Build | `AGENTS.md` e `CLAUDE.md` | "Siga o protocolo de docs/harness-v3.md" | Não |
| Hermes | `AGENTS.md` e `CLAUDE.md` | "Siga o protocolo de docs/harness-v3.md" | Sim (`hermes`) |

### 9.1 Claude Code e Cursor

Abra o projeto e digite `/intencao`. A skill `harness-v3` pergunta ambiente, destino, efeito,
SI, escopo, risco e autonomia, roda `propose` e apresenta a recomendação. O agente gera os
desafios; você assina no seu terminal.

### 9.2 Codex e GitHub Copilot

Peça: "Abra uma intenção V3 seguindo docs/harness-v3.md". O Codex lê `AGENTS.md` e a skill em
`.agents/skills/harness-v3`. O Copilot lê `.github/copilot-instructions.md`.

### 9.3 Grok Build

Guia de agentes com um caso de uso completo (coordenador, workers em worktrees, aceite e integração): [harness-v3-grok-build.md](harness-v3-grok-build.md).

O Grok Build (CLI `grok`) carrega `AGENTS.md` e `CLAUDE.md` do projeto como regras do projeto.
Antes de começar, confira o que ele descobriu:

```bash
cd /caminho/do/projeto
grok inspect
```

Uso como agente condutor:

```bash
grok                                   # sessão interativa; peça: "Abra uma intenção V3 seguindo docs/harness-v3.md"
grok --permission-mode plan            # só planejamento, sem editar arquivos
grok -p "Rode python3 -m config.factory next demo e explique o próximo passo"   # uma resposta e sai
```

Recomendações:

- Mantenha a aprovação de ferramentas ativa (`--permission-mode default`). Evite
  `--always-approve` e `--permission-mode bypassPermissions` em projetos com a V3: mesmo
  que as assinaturas continuem com as pessoas, o agente poderia editar arquivos fora do
  contrato da tarefa.
- Nunca entregue ao Grok Build uma chave privada humana. Se ele for o `planner` ou o
  `worker` no modo C, use uma chave própria do agente, cadastrada com esse papel.
- A skill `harness-v3` está no formato de skills do Claude Code. O suporte do Grok Build a
  esse formato é informado em guias da comunidade, não foi verificado aqui. O `AGENTS.md`
  já contém a orientação da V3, então a skill não é necessária.
- O Grok Build **não** é um executor em contêiner da V3: não há adaptador para ele em
  `config/factory/adapters.py`. Incluir um exige um adaptador novo, testes e uma imagem
  fixada, numa evolução do canônico.

Referências: [Grok Build](https://x.ai/cli), [project rules](https://docs.x.ai/build/features/project-rules).

### 9.4 Hermes

Guia de agentes com um caso de uso completo (um perfil do Hermes por agente, workers em worktrees, aceite e integração) e o uso como executor em contêiner: [harness-v3-hermes.md](harness-v3-hermes.md).

O Hermes Agent (Nous Research, CLI `hermes`) carrega arquivos de contexto do projeto, entre
eles `AGENTS.md` e `CLAUDE.md`.

Uso como agente condutor: abra o Hermes na raiz do projeto e peça "Abra uma intenção V3
seguindo docs/harness-v3.md". As mesmas regras valem: assinaturas humanas ficam com as
pessoas, e chaves de agente são próprias e cadastradas com o papel certo.

Uso como executor em contêiner: o adaptador roda `hermes chat -q "<pedido>"` dentro de uma
imagem fixada por digest, com `OPENROUTER_API_KEY` presente só no executor. Para isso:

1. Construa ou obtenha uma imagem administrada com o `hermes` e fixe o digest.
2. Cadastre em `.harness/factory-providers.json`:
   `{"hermes": {"image": "registro.interno/hermes@sha256:<64 hex>", "network": "harness-v3-egress"}}`.
3. Confira com `python3 -m config.factory.admin providers`.
4. No plano, use `"runtime": {"provider": "hermes", ...}` e envie `"proposal": null` no `execute`.

A homologação do Hermes como executor exige o serviço medidor
([harness-v3-medidor.md](harness-v3-medidor.md)).

Referência: [documentação do Hermes Agent](https://hermes-agent.nousresearch.com/docs).

## 10. Operação contínua

```bash
python3 -m config.factory.admin stop --slug demo      # para a iniciativa (sem --slug: o projeto todo)
python3 -m config.factory.admin resume --slug demo    # retoma
python3 -m config.factory.admin rotate --actor writer --new-actor writer-v2 --public-key /seguro/nova.pub
python3 -m config.factory.admin revoke --actor writer-v2
python3 -m config.factory.admin limits                # altera max_mode, aceite e limites (APLICAR)
```

- `stop` interrompe processos locais monitorados. Uma chamada já recebida pelo provedor pode
  ser cobrada.
- `rotate` preserva o cadastro anterior para verificar registros antigos. Iniciativas abertas
  precisam de nova intenção depois de mudar o cadastro.
- Em incidente: pare, revogue no harness e revogue também o acesso no provedor.
- Para atualizar a V3 num projeto, rode o instalador de novo a partir do canônico. As
  sementes `.harness/factory-*.json` são preservadas.

## 11. Produção

- Leitura em produção segue o fluxo normal, com risco alto.
- Escrita ou exclusão em produção: depois das aprovações, o único passo é `handoff`,
  assinado por human, com operação, recurso e ticket de mudança. O resultado é
  `dispatch_authorized: false`. Nenhum comando local executa a mudança.
- A pessoa responsável autoriza e executa a operação específica no processo de mudança da
  organização. Nunca dê ao agente credenciais de escrita em produção.

## 12. Solução de problemas

| Mensagem | Causa e solução |
|---|---|
| `ambiente diverge do cadastro do destino` | `target` e `environment` não batem com `targets` da política |
| `iniciativa existente` | O slug já tem intenção. Use `next SLUG` ou outro slug |
| `confirme a intenção primeiro` | Falta o `confirm` |
| `fase fora de ordem` | Registre o `stage` que `next` pede |
| `fase exige artefato próprio` | O arquivo repete o conteúdo de outra fase |
| `aprovação fora de fase ou obsoleta` | O `DIGEST` mudou ou o passo não é este. Rode `next` |
| `faltam autorizações` | Modos A e B: autorize todas as tarefas antes de reservar |
| `hora de reserva fora da janela de 120 segundos` | Gere `issued_at` de novo e repita desafio e reenvio |
| `reserva inválida` / `reserva inválida ou vencida` | Token errado ou reserva vencida (15 min). Rode `inspect` |
| `prova não está em revisão` | A tarefa ainda não foi enviada com `submit` |
| `ator não autorizado para a operação` | O papel do ator não é o exigido (tabela 8.1) |
| `operação exige coassinatura humana` | Modo A na reserva, ou SI C/D com rede externa no `execute` |
| `cadastro mudou, abra nova intenção` | O cadastro de identidades mudou durante a iniciativa |
| `assinatura obrigatória, gere --challenge` | Faltou `--signature` ou o número de assinaturas |
| `relatório vencido ou versão alterada` | Homologação: rode `qualification run` de novo |

Dica de shell: no zsh, `echo "$saida"` converte `\n` dentro do JSON e quebra a leitura.
Use `printf '%s' "$saida"` ou leia os campos com `inspect`.

## 13. Limites honestos

- O protocolo autentica a posse da chave. Associar uma chave a uma pessoa é
  responsabilidade da organização.
- Quem controla o host pode trocar o software, os registros ou as chaves confiáveis.
  Em ambiente compartilhado, mantenha coordenador, SQLite e cadastros numa conta separada.
- O laboratório local prova o sandbox e os limites nesta máquina. A homologação completa
  exige provas externas: clientes reais com teto de custo, Linux com Bubblewrap, execução
  multiagente com serviços reais e parecer de auditor independente. Mesmo com tudo
  aprovado, o resultado máximo é `AWAITING_HUMAN_RELEASE`.
- A CLI não anonimiza dados nem detecta todos os dados pessoais ou credenciais. Os filtros
  são parciais.

Relacionado: [Referência do protocolo](harness-v3.md) ·
[Homologação](harness-v3-qualification.md) · [Serviço medidor](harness-v3-medidor.md) ·
[Fábrica com o Orca](harness-v3-orca.md) ·
[Grok Build](harness-v3-grok-build.md) · [Hermes](harness-v3-hermes.md)
