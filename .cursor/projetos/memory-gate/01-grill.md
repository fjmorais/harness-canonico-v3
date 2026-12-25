# Memory Gate — Grill & Requisitos

Slug: `memory-gate`  
Branch: `feat/memory-gate`  
Grill fechado em: 2026-10-11  
SI: **a** · Tipo: **e** (evolução do canônico)  
Fontes: `00-ideia.md`, `00b-codebase.md`, `sketch/harness-evolution/plan.md` (Loop 1), `sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md` §6.3  
Define enriquecido em: 2026-10-11

> Decisões 1–8 fechadas no `/grill-me` — não reabrir.

## Checklist de completude (qualquer tipo)

| Dimensão | Status |
|---|---|
| Problema real (não sintoma) | OK — conhecimento morre na sessão; projetos multi-dia repetem erros |
| Usuários / personas | OK — ver seção abaixo |
| Critérios de sucesso mensuráveis | OK — ver seção abaixo |
| Out of scope | OK — ver WON'T |
| Restrições técnicas | OK — um kernel, CLI sem LLM, foundation + seed KEEP |
| SLA / performance | OK — best effort; prefetch não bloqueia o build; sem alvo numérico |

## Contexto (da sessão /grill-me)

### Problema

Conhecimento morre na sessão. Projetos multi-dia repetem erros. Sessão e continuidade hoje vivem em prosa e JSONL soltos (`tasks/{slug}/`, `metrics/entregas.jsonl`, `.claude/projetos/{slug}/`, `HANDOFF.md`, Dev Loop `progress/`). Não há `memory-gate.yaml`, `config/memory_gate/` nem `.harness/memory/`.

### Usuários

| Persona | Pain / necessidade |
|---|---|
| Mantenedor do canônico | Um kernel no formato já shipado (YAML + `config/` + CLI + seed KEEP + foundation), sem fundir com evidence-gate, fluxo-events, agent-policies ou entregas |
| `harness-build` | No enter, ler só a memória do slug atual, sem estourar o contexto e sem bloquear a task se o store não existir |
| `harness-ship` | No fechamento, persistir três bullets (funcionou / falhou / não repetir) no episódio e no `MEMORY.md` |
| Humano no repo | Ver a lição no git do próprio repositório no próximo clone/pull, sem serviço de réplica |

### Objetivos (MoSCoW)

**MUST:**

- Um kernel: `memory-gate.yaml` + `config/memory_gate/` (`load`, `append`, `prefetch`, `extract`) + CLI `prefetch \| append \| extract`
- Store versionado no git do repo: `.harness/memory/sessions.jsonl` e `.harness/memory/MEMORY.md`
- `sessions.jsonl`: teto 2 MiB, rotate keep-tail, aviso, não bloqueia o ship
- `MEMORY.md`: sem rotação automática
- `append` é a única escrita em `sessions.jsonl`
- `extract` (só no ship) chama `append` da lição e acrescenta o bloco no `MEMORY.md`
- Conteúdo dos 3 bullets redigido pelo agent `harness-ship`; a CLI não chama LLM
- `prefetch --slug` devolve os blocos `## {slug}` do `MEMORY.md` e as últimas 20 linhas JSONL daquele slug
- Store ausente: texto vazio, exit 0
- Call sites por instrução de agent, fail-soft, espelho `.claude/` e `.cursor/`: `harness-build` prefetch no enter; `harness-ship` extract no fechamento
- Seed KEEP via install foundation
- Testes pytest
- ADR 006 com escopo de um kernel

**SHOULD:**

- Cheatsheet de uma página com ortogonalidade e a regra procedural (humano promove bullet a skill/KB)
- Bloco `## {slug} — {data}` estável o bastante para o prefetch fatiar sem índice extra

**COULD:**

- Campo extra de correlação (task id) na linha JSONL, se não mudar o contrato dos 3 bullets

**WON'T:**

- Embeddings, vector DB, sync cross-machine (protocolo/serviço de réplica)
- LLM dentro da CLI
- Hook de IDE (Stop / PostToolUse) para o extract
- Dev Loop / `EXIT_COMPLETE` / `PROGRESS.md` neste kernel
- Terceiro arquivo (`.harness/memory/candidates.md`) e skill/KB nascendo sozinho
- Scanner de PII na CLI
- Chave de idempotência (um segundo extract repete a lição)
- Commit automático dos arquivos de memória
- Agent “memory officer”
- Unificar com evidence-gate, fluxo-events, agent-policies ou `metrics/entregas.jsonl`

### Out of Scope

Tudo em WON'T. Working memory continua a janela efêmera da sessão, sem arquivo. Procedural continua regra de cheatsheet, não path.

### Restrições

- Escopo ≤ 1 kernel
- SI nível **a**: dados abertos, sintéticos ou públicos. Sem `[AVISO_LGPD]` novo. A CLI não detecta PII; o agent não coloca PII nos bullets (§1.3: o gate não prova ausência de PII)
- Ortogonal aos kernels já shipados (ADR 003, 004, 005)
- Sem commit/push sem acordo. Branch local `feat/memory-gate` em `4872207`; fetch Azure falhou; remoto não tratado como sincronizado
- `.harness/` não está no `.gitignore` — os dois arquivos de memória são versionados de propósito

## Decisões (1–8) — fechadas no grill

| # | Tema | Escolha | Notas |
|---|---|---|---|
| 1 | Persistência | **ambos no git** | `MEMORY.md` e `sessions.jsonl`. Pull é o transporte. Sem serviço de sync |
| 2 | Teto do episódio | **2 MiB, keep-tail, fail-soft** | `MEMORY.md` não rotaciona sozinho |
| 3 | Destino do extract | **JSONL + MEMORY.md, sem LLM** | Agent redige funcionou / falhou / não repetir. Skill/KB não nasce sozinho |
| 4 | Quem escreve | **append é a primitiva** | extract no ship chama append e atualiza `MEMORY.md`. `harness-build` neste loop só faz prefetch |
| 5 | Forma do prefetch | **filtra por slug** | Blocos `## {slug}` + últimas 20 linhas JSONL do slug. Store ausente = vazio, exit 0 |
| 6 | Call site | **instrução de agent** | Sem hook de IDE. Fail-soft. Espelho `.claude/` e `.cursor/` |
| 7 | Dev Loop | **fora** | Escrita só no SDD. Dev Loop segue em `PROGRESS.md` |
| 8 | Procedural | **sem arquivo** | Dois paths no store. Promoção a skill/KB é humana, fora do kernel |

## Vault / secrets cloud

- Usa cofre cloud?: **não**
- Provedor: N/A
- SI nível **a** — sem key vault

## Especificações implícitas detectadas

| Lente | Registro |
|---|---|
| **I1** Falha de dependência | Prefetch com store ausente ou ilegível: warning, texto vazio, exit 0. Não bloqueia o build |
| **I2** Concorrência | Sem mutex neste loop. Duas escritas seguidas podem intercalar; aceito no mesmo espírito do fluxo-events |
| **I3** Idempotência | Sem chave. Segundo extract grava de novo |
| **I4** Auth / multi-tenant | N/A — arquivos locais do repo, filtrados por `slug` |
| **I5** PII | SI **a**. Sem scanner. Proibido colocar PII nos bullets; a CLI não prova isso |
| **I6** Abuso / limites | JSONL: 2 MiB keep-tail. Prefetch: 20 linhas do slug. `MEMORY.md`: sem teto automático |
| **I7** Auditoria | A trilha é o próprio `sessions.jsonl` versionado. Não duplicar `audit.jsonl` do evidence-gate |
| **I8** Erro UX | Warning stderr. Ship e build seguem |
| **I9** Ciclo de vida | Extract só no `harness-ship`. Working memory não é persistida |
| **I10** Terceiros | N/A — sem API de modelo e sem vault |

## Esboço de contrato

```text
.harness/memory/sessions.jsonl    # git; cap 2 MiB; rotate keep-tail
.harness/memory/MEMORY.md         # git; sem rotate automático

Linha JSONL (somente append):
  ts: ISO-8601
  slug: string obrigatório
  funcionou: string
  falhou: string
  nao_repetir: string

Bloco MEMORY.md (extract acrescenta):
  ## {slug} — {data}
  - Funcionou: ...
  - Falhou: ...
  - Não repetir: ...

CLI:
  python -m config.memory_gate append
  python -m config.memory_gate extract    # append da lição + bloco MEMORY.md
  python -m config.memory_gate prefetch --slug {slug}

Call sites (fail-soft, instrução, espelho .claude e .cursor):
  harness-build enter  → prefetch --slug
  harness-ship close   → extract
```

## Critérios de sucesso mensuráveis

- **pytest** `tests/memory_gate/`: append escreve uma linha; extract acrescenta bloco `## {slug}` e a linha; prefetch devolve só aquele slug e no máximo 20 linhas; store ausente sai 0 com corpo vazio; estouro de 2 MiB corta a cauda e não falha o processo
- **Wiring:** `harness-build` cita prefetch no enter; `harness-ship` cita extract no fechamento; não há hook de IDE novo para memória
- **Install:** seed `.harness/memory/` com `seed: true` (re-install = KEEP) na foundation
- **ADR 006** aceita, escopo de um kernel, com os WON'T acima
- **Ortogonalidade** escrita no contrato e no cheatsheet: memória ≠ aceite, ≠ telemetria, ≠ deny de shell, ≠ scorecard

## Invariantes que se mantêm

- Um kernel, uma autoridade
- CLI determinística, sem LLM
- Fail-soft nos call sites de build e ship
- SI nível a, sem scanner novo
- Git hygiene: commit só com acordo; SDD fora do tronco
- §1.3: arquivos locais versionáveis; segundo extract duplica; CLI não detecta PII

## Define (2026-10-11)

O `harness-define` releu `00-ideia.md`, `00b-codebase.md` e este grill. Nenhuma pergunta nova.

| Gate | Resultado |
|---|---|
| Completude (passo 2) | Seis dimensões já OK no grill |
| Pipeline / Medallion / AI-DEV-KIT | N/A — tipo e, sem escopo de pipeline |
| Vault | N/A — sem key vault (já registrado; SI a) |
| Lentes I1–I10 | Já respondidas no grill; nenhuma em aberto |
| Git | Branch `feat/memory-gate` ≠ tronco. Fetch Azure segue falho; acordo de 2026-10-11 (branch local sem sync) permanece. Working tree só com este slug |

## Judge define

- Status: **pulado (b)** em 2026-10-11 — sem `01b-judge.md`

## Próximo passo

Diga `harness-design` para gerar o PRD e montar o harness. ADR 006 continua entregável da fase 0, com as decisões 1–8 fechadas.
