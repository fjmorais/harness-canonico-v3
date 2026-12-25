# Eval Gate — Grill & Requisitos

Slug: `eval-gate`  
Branch: `feat/eval-gate`  
Grill fechado em: 2026-10-11  
SI: **b** · Tipo: **e** (evolução de framework no canônico, sem produto)  
Fontes: `00-ideia.md`, `00b-codebase.md`, sessão `/grill-me` de 2026-10-11  
Define gravado em: 2026-10-11

> Decisões 1–16 fechadas no `/grill-me` e na lacuna da fase 4 — não reabrir.

## Checklist de completude (qualquer tipo)

| Dimensão | Status |
|---|---|
| Problema real (não sintoma) | OK — gate verde não é regressão; mudança no harness não tem prova mecânica de qualidade |
| Usuários / personas | OK — ver seção abaixo |
| Critérios de sucesso mensuráveis | OK — ver seção abaixo |
| Out of scope | OK — ver WON'T |
| Restrições técnicas | OK — um kernel, CLI sem LLM e sem rede, sem seed, golden só no canônico |
| SLA / performance | OK — best effort, sem alvo de latência; o gate é o `run` no pytest; o judge não bloqueia |

Pipeline, Medallion e AI-DEV-KIT: N/A — tipo **e**, sem escopo de pipeline.

## Contexto (da sessão /grill-me)

### Problema

Gate verde não é regressão. `/validar` prova lint, tipo e pytest. O evidence-gate prova que um comando saiu 0 e que o log cabe no manifesto. O `revisor-codigo` emite parecer no mesmo runtime. O `adversarial-judge` contesta grill ou PRD via OpenRouter e não trava o fluxo. Nenhum deles prova, com asserção determinística, que uma mudança no harness ainda respeita a rubrica. Hoje não existem `eval-gate.yaml`, `config/eval_gate/`, agent `eval-judge`, `tests/eval_golden/` nem ADR 008.

### Usuários

| Persona | Pain / necessidade |
|---|---|
| Mantenedor do canônico | Um kernel no formato já shipado (YAML na raiz + `config/` + CLI + pytest), sem fundir com evidence-gate, `/validar`, revisor ou adversarial-judge, e sem seed |
| `harness-build` | Depois do `run`, chamar o judge como passo opcional fail-soft: se o agent falhar ou não houver diff, o build segue |
| Humano que lê o resultado | Ver a fração do `report` e o veredito em `judge.md`, sem que o veredito mude o exit do `run` nem trave o ship |

### Objetivos (MoSCoW)

**MUST:**

- Contrato `eval-gate.yaml` na raiz
- CLI `python -m config.eval_gate run|report`: só asserções determinísticas do golden set; sem LLM e sem rede
- Caso = mini-árvore congelada + asserções; `run` não chama agente
- Três rubricas, com as asserções fechadas:
  - DE: `no_live_sdk_import`, `no_secret_literal`, `rule_id_in_norm`
  - infra: `dual_tree_mirror`, `stack_map_entry`, `seed_flag_matches_template`
  - refactor: `cli_verbs`, `yaml_public_keys`, `pytest_nodeids`, contra `surface` declarada no caso; uma árvore só, sem par before/after
- Mínimo 3 casos por rubrica, com pelo menos um `expect: pass` e um `expect: fail`
- Fixtures sintéticos, sem identificador direto (SI **b**)
- Campos do caso: `id`, `rubric`, `expect`, `assertions`; refactor acrescenta `surface`
- O `expect` é o pino; sem baseline extra
- `expect: pass` exige todas as asserções listadas; `expect: fail` exige ao menos uma quebrada; se o fail esperado passa em todas, é divergência
- `run` sai 1 se algum caso divergir; `report` imprime e sai 0
- A regressão mora no pytest via `run` (não há `Makefile` no disco)
- Agent `eval-judge` (workflow, espelho `.claude` e `.cursor`): sessão limpa, `model: inherit`; avalia a entrega (diff + rubrica), não o fixture golden; não lê transcript, HANDOFF nem prosa de quem gerou; veredito `aprovado` | `ressalvas` | `bloqueado` em `.claude/projetos/{slug}/eval/judge.md` com espelho `.cursor`; não muda o exit do `run`, não entra no pytest, não trava o ship; sem OpenRouter
- Call site: `harness-build`, depois do `run`, passo opcional fail-soft
- Sem seed e sem `.harness/eval-gate`. Foundation copia `eval-gate.yaml` e o agent `eval-judge`. `config/eval_gate/` propaga porque `config/` já é copy da foundation. `tests/eval_golden/` fica só no canônico
- Ortogonal ao evidence-gate, a `/validar`, ao `revisor-codigo` e ao `adversarial-judge`. O `collect` não executa o eval
- No close, o helper grava na linha de `metrics/entregas.jsonl` os inteiros `eval.matched` e `eval.total` (saída do `report`). O `/scorecard` mostra a fração. O `evidence-gate check` não exige esse campo

**SHOULD:**

- Nada além do MUST neste loop

**COULD:**

- Nada neste loop

**WON'T:**

- Eval online em produção
- Multi-model ensemble
- Baseline de score separado do `expect`
- Bloqueio de ship pelo veredito do judge
- `Makefile` / `make test` (ausente no disco; a regressão é o pytest via `run`)
- Seed KEEP e diretório `.harness/eval-gate`
- Fundir o eval dentro do `collect`
- OpenRouter no `eval-judge`
- Substituir o `adversarial-judge` (esse continua consultivo só para grill/PRD)
- Event type novo de fluxo-events
- Copiar o teto de 2 MiB dos outros kernels para o eval
- Agent “eval officer” além do `eval-judge` de parecer

### Out of Scope

Tudo em WON'T. ADR 008 e o kernel **não** são criados neste artefato.

### Restrições

- Um kernel. CLI determinística: `run` e `report` não chamam LLM e não abrem rede
- SI nível **b**: logs e métricas, sem PII direto. Fixture sintético, sem identificador direto. Sem `[AVISO_LGPD]`
- O próprio eval-gate não usa seed. A asserção `seed_flag_matches_template` continua valendo para o fragmento de `stack_map` do fixture
- Casos golden não propagam para o projeto-filho
- SLA: best effort, sem alvo de latência. O gate mecânico é o `run` no pytest. O judge é fail-soft
- Git: branch `feat/eval-gate` (não é tronco). Base `0a8d7b3`, igual a `origin/master` em 2026-10-11, sem commit deste fluxo. Working tree suja só com `.claude/projetos/eval-gate/` e `.cursor/projetos/eval-gate/`. Sem commit, stash, push, reset ou clean neste turno
- §1.3: manifesto e `judge.md` são locais e forjáveis; o veredito não é branch protection

## Decisões (1–16) — fechadas

| # | Tema | Escolha |
|---|---|---|
| 1 | Score de CI | Só asserções determinísticas do golden set. Sem LLM e sem rede no `run`/`report` |
| 2 | O que é um caso | Mini-árvore congelada + asserções. `run` não chama agente |
| 3 | Pino | Cada rubrica tem `expect: pass` e `expect: fail`. O score cai se um pass vira fail ou se um fail esperado passa |
| 4 | Rubrica DE | `no_live_sdk_import`, `no_secret_literal`, `rule_id_in_norm`. Mini-árvore sintética |
| 5 | Rubrica infra | `dual_tree_mirror`, `stack_map_entry`, `seed_flag_matches_template` |
| 6 | Rubrica refactor | `cli_verbs`, `yaml_public_keys`, `pytest_nodeids`, contra `surface` declarada no caso. Uma árvore só, sem par before/after |
| 7 | Volume mínimo | 3 casos por rubrica, com pelo menos um `expect: pass` e um `expect: fail`. Fixtures sintéticos, sem identificador direto |
| 8 | Contrato | `eval-gate.yaml` na raiz. Caso em `tests/eval_golden/<rubrica>/<id>/case.yaml` + árvore. Campos: `id`, `rubric`, `expect`, `assertions`. Refactor acrescenta `surface`. O `expect` é o pino. Sem baseline extra. `run` sai 1 se algum caso divergir. `report` imprime e sai 0 |
| 9 | Semântica | `expect: pass` exige todas as asserções listadas. `expect: fail` exige ao menos uma quebrada. Se todas passam, o motor deixou a violação escapar (divergência) |
| 10 | Asserções nomeadas | `no_live_sdk_import` recusa import de SDK live (`databricks`, `oci`, `azure`) na mini-árvore. `rule_id_in_norm` exige a chave no YAML da norma do fixture, formato `DE-A001` (ver `data-engineering.yaml`). `seed_flag_matches_template` olha o fragmento de `stack_map` do fixture: `"seed": true` só com diretório `from` presente. O eval-gate em si não usa seed |
| 11 | Judge da entrega | Avalia diff + rubrica, não o fixture golden. Sessão limpa, `model: inherit`. Não lê transcript, HANDOFF nem prosa de quem gerou. Veredito `aprovado` \| `ressalvas` \| `bloqueado` em `.claude/projetos/{slug}/eval/judge.md` com espelho `.cursor`. Não muda o exit do `run`, não entra no pytest, não trava o ship. Sem OpenRouter. Não é o `adversarial-judge` |
| 12 | Call site | `harness-build`, depois do `run`, passo opcional fail-soft. Agent falho ou diff ausente: o build segue |
| 13 | Install | Sem seed. Foundation copia `eval-gate.yaml` e o agent `eval-judge` (workflow, espelho `.claude` e `.cursor`). `config/eval_gate/` propaga porque `config/` já é copy da foundation. Casos `tests/eval_golden/` ficam só no canônico. Sem `.harness/eval-gate` |
| 14 | Ortogonalidade | Evidence-gate (`collect`/`check` continuam provando exit 0 e log), `/validar`, `revisor-codigo` e `adversarial-judge` permanecem separados. Não fundir o eval dentro do `collect` |
| 15 | Fora deste loop | Eval online em produção, multi-model ensemble, baseline de score separado do `expect`, bloqueio de ship pelo veredito, Makefile |
| 16 | Close e scorecard | O helper grava `eval.matched` e `eval.total` (inteiros, saída do `report`) na linha da entrega. O `/scorecard` mostra a fração. O `evidence-gate check` não exige o campo. O `collect` não executa o eval. Opção **A** confirmada pelo humano em 2026-10-11 |

## Vault / secrets cloud

- Usa cofre cloud?: **não**
- Provedor: N/A
- N/A — sem key vault (a ideia e o SI não declaram cofre)

## Especificações implícitas detectadas

| Lente | Registro |
|---|---|
| **1** Falha de dependência externa | N/A — `run`/`report` sem rede; judge sem OpenRouter |
| **2** Concorrência | `run` é leitura dos fixtures. `judge.md` é um arquivo por slug; segunda escrita substitui (LWW). Sem lock |
| **3** Idempotência | Repetir `run` é seguro (não altera fixture nem pino). Repetir o judge substitui `judge.md` |
| **4** Auth | N/A — CLI local, sem tenant |
| **5** Dados sensíveis | SI **b** já coberto — fixture sintético, sem identificador direto, `no_secret_literal` |
| **6** Limites | Sem cap novo neste loop (não copiar o teto de 2 MiB dos outros kernels). Caso ilegível falha a asserção e, se `expect` era pass, vira divergência |
| **7** Auditoria | O veredito é o arquivo `judge.md`. Sem event type novo de fluxo-events neste loop |
| **8** Erro visível | `run` exit 1 na divergência; `report` exit 0; judge fail-soft não derruba o build |
| **9** Ciclo de vida | N/A — fixtures versionados no git, sem TTL |
| **10** Contrato externo | N/A — o scorer não depende de API de terceiro |

## Esboço de contrato

```text
eval-gate.yaml                          # raiz; sem seed
config/eval_gate/                       # CLI run | report; sem LLM e sem rede
tests/eval_golden/<rubrica>/<id>/
  case.yaml                             # id, rubric, expect, assertions [, surface]
  <mini-árvore>

expect: pass   → todas as asserções listadas passam
expect: fail   → ao menos uma quebra; todas passando = divergência

python -m config.eval_gate run          # exit 1 se algum caso divergir
python -m config.eval_gate report       # imprime matched/total; exit 0

Close (helper, não o collect):
  metrics/entregas.jsonl → eval.matched, eval.total
  /scorecard mostra a fração
  evidence-gate check não exige o campo

Judge (fail-soft, depois do run, no harness-build):
  .claude/projetos/{slug}/eval/judge.md
  espelho .cursor/projetos/{slug}/eval/judge.md
  veredito: aprovado | ressalvas | bloqueado
```

## Critérios de sucesso mensuráveis

- **Casos:** cada rubrica (DE, infra, refactor) tem pelo menos 3 casos em `tests/eval_golden/<rubrica>/`, com pelo menos um `expect: pass` e um `expect: fail`
- **`run`:** exit 1 quando um pass vira fail ou quando um fail esperado passa em todas as asserções; não altera fixture nem pino
- **`report`:** imprime a fração e sai 0, mesmo com divergência
- **Rede e LLM:** `run` e `report` não abrem socket e não chamam modelo
- **Judge:** o arquivo `judge.md` não muda o exit do `run`, não é coletado pelo pytest e não é condição do ship
- **Close:** a linha da entrega ganha `eval.matched` e `eval.total` inteiros; `python -m config.evidence_gate check` continua verde sem esse campo; `collect` não dispara o eval
- **Install:** foundation copia o YAML e o agent `eval-judge`; não há entrada `seed: true` do eval-gate; `tests/eval_golden/` não vai para o filho
- **SI:** fixture sem identificador direto; `no_secret_literal` quebra caso com literal de segredo

## Invariantes que se mantêm

- Um kernel, CLI determinística
- `expect` é o único pino
- Fail-soft do judge no build
- Evidence-gate, `/validar`, revisor e adversarial-judge permanecem ortogonais
- SI nível b, fixture sintético
- Git hygiene: sem commit neste turno; SDD fora do tronco
- §1.3: `judge.md` e a linha de entregas são locais; o veredito não impede merge

## Define (2026-10-11)

O `harness-define` releu `00-ideia.md`, `00b-codebase.md` e o Q&A do grill. A única lacuna aberta (fase 4) foi fechada na opção **A** (decisão 16).

| Gate | Resultado |
|---|---|
| Completude (passo 2) | Seis dimensões OK |
| Pipeline / Medallion / AI-DEV-KIT (2a, 2c) | N/A — tipo e, sem pipeline |
| Vault (2b) | N/A — sem key vault; registrado sem perguntar |
| Lentes 1–10 | Já cobertas ou N/A; nenhuma pergunta nova |
| Git | Branch `feat/eval-gate` ≠ tronco. Working tree só com este slug. Sem commit |

ADR 008 não foi criado neste turno. O kernel não foi implementado.

## Judge (adversarial, grill/PRD)

- Status: **pulado** — o humano escolheu, em 2026-10-11, seguir direto para o `harness-design`. Sem `01b-judge.md`.
- Não é o `eval-judge` da decisão 11. O adversarial-judge continua consultivo, via OpenRouter, só para grill ou PRD.

## Próximo passo

Rode `harness-design` para gerar o PRD e montar o harness. ADR 008 continua entregável citado da fase 0, com as decisões 1–16 fechadas. Não foi criado neste turno.
