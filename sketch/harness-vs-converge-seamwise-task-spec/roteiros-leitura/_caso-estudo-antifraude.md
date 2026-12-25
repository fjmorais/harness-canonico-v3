# Caso de estudo compartilhado (roteiros 01–03)

**Repositório de produto (exemplo):** `repo-antifraude-tempo-real/` — app onde a fábrica roda.

**Slug / iniciativa:** `iniciativa-antifraude-tempo-real`

**Intenção:** decisão antifraude <200 ms p95 na autorização de cartão, trilha LGPD, rollback de regras sem redeploy.

## Gatilho (fábrica na IDE)

1. Repo produto + Converge instalado (`cvg init` já rodou).
2. **Mensagem no chat** com a ideia (ex. antifraude complexo).
3. Agente usa skill `evidence-to-next-pass` + roda **`cvg lane`** / **`cvg next`** no terminal.
4. **Uma sessão**, várias **skills** por pass — não vários “bots de entrada” separados.

Chat = redigir · Terminal = arbitrar · Dono = assinar barreira 4 + stamp.

## Grok por sessão (HTML)

| Sessão | Grok na prática |
|--------|------------------|
| 01 Converge | Setup: host (Task-Spec/Seamwise/`CVG_*_BIN`) → `install.sh` no repo → Grok Build abre raiz → `.grok/skills/` + terminal `cvg` (≠ Grok Bot web) |
| 02 Seamwise | compose prepare/review; chat propõe recipe, terminal grava review |
| 03 Task-Spec | stamp + loop `--agent codex\|claude\|kimi` (executor ≠ Grok padrão) |
| 04 Harness | Cursor + `/install-harness` — caminho paralelo ao trio |
| 05–07 | Grok = host trio; install harness = filho Cursor |

## Ordem real (não confundir)

| # | O quê | Comando típico | Pass Converge? |
|---|--------|----------------|----------------|
| 0 | Kits no host | Task-Spec 3.8 pin → Seamwise 0.2 → Converge 0.2; `export CVG_TASKSPEC_BIN` / `CVG_SEAMWISE_BIN` | — |
| 1 | **Subir a cerca** | `cvg init` | **Não** — cria `.cvg/` + `cvg/{docs,swimlanes,tasks,…}` |
| 2 | Prontidão | `cvg setup` · `cvg setup signing` · `cvg doctor host` | — |
| 3 | Roteamento | `cvg lane "<intenção>"` | **Não** — router FAST/NORMAL/FULL |
| 4 | Condutor | `cvg next --lane FULL` · `cvg next pre N --lane FULL` | — |
| 5 | Pass 0 **opcional** | skill `idea-to-brd` → `cvg capture` | Pass **0** |
| 6 | Pass 1 | skill `brd-docs-to-tech-req` → `cvg intent` | Pass **1** |
| 7 | Pass 2 | skill `tech-req-to-adrs` → `cvg structure` | Pass **2** |
| 8 | Pass 3 | skill `reqs-to-swimlane-plans` → sketches → `CHECK_PLAN=OK` | Pass **3** |
| 9 | Pass 4 | `cvg review --adversary codex,kimi` → `cvg review --check` | Pass **4** barreira |
| 10 | Compose | `cvg compose prepare` → `review` → `preview` → `materialize` | Seamwise + Task-Spec |
| 11 | Selo | `cvg tasks gate --stamp cvg/tasks/T-….md` | Pass **5** |
| 12 | Fábrica | `cvg bind` → `cvg loop --agent codex` | Pass **7–8** |
| 13 | Aceite | `cvg tasks accept …` | Task-Spec supervisor |

**Pass 0 não é o primeiro comando.** O primeiro comando no repo de produto é **`cvg init`**. Pass 0 só entra se **não** existir BRD.

## Swimlanes

SL-ING · SL-FEAT · SL-DAPI · SL-AUD (ver roteiros HTML).

Referência bootcamp: `bootcamp-dark-factory/src/dia4` (cerca, eval, loop), `dia5` (`cvg lane`, consenso adversarial).
