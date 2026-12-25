# Plano de Evolução — Agent Harness Canônico v2

> **Escopo:** melhorar o harness para **construir projetos com IA** de forma mais segura,
> consistente e repetível.  
> **Fora de escopo:** Dark Factory, monitoramento autônomo 24/7, auto-healing operacional de
> pipelines, PR automático para deploy em produção.

**Repositório alvo:** `/DATALAKE/workspace/fabiano/agent-harness-canonico-v2`  
**Referência de anéis:** [Agent Engineering Harness — Eight Pillars](https://cubxxw.com/ai-agent/posts/agent-engineering-the-98-percent-harness/)  
**Plano original:** 2026-08-21  
**Auditoria do código:** 2026-10-14

**Estado:** orquestração, contexto, memória, ferramentas, avaliação e confiabilidade são anéis fortes. Custo continua ausente nesta classificação, como no quadro anterior. O Loop 8 não começou.

---

## 1. Diagnóstico — 8 anéis hoje (2026-10-14)

Mesma ordem do quadro anterior. O status mudou onde o código já entregou o loop.

| | Anel | Status | Diagnóstico |
|---|------|--------|-------------|
| 1 | **Orchestration** | **FORTE** | Fluxo em cinco fases, Dev Loop e painel ao vivo já funcionam. Ainda falta impedir que uma etapa seja pulada, e revisar o fechamento em paralelo. |
| 2 | **Context** | **FORTE** | A tarefa só pode estreitar as ferramentas da fase. Cada sessão guarda a própria fase. A fase seguinte exige o handoff anterior. A lista do IDE continua mostrando todas as ferramentas. |
| 3 | **Memory** | **FORTE** | Cada encerramento tem uma lição aprovada ou uma dispensa. Repetir não duplica. Dado pessoal conhecido bloqueia a gravação. A leitura só devolve o que foi aprovado. |
| 4 | **Tools** | **FORTE** | O registro confere nome, permissão e tamanho. Não executa a ferramenta. context7 e postgres nascem desligados, ligam só quando a fase pede aquela, e desligam no fim. |
| 5 | **Reliability** | **FORTE** | O Dev Loop anota o comando arriscado e para depois de três falhas seguidas da validação. Pipeline e fluxo do projeto também lembram o passo e perguntam se ele ficou no meio. |
| 6 | **Evaluation** | **FORTE** | O fechamento roda a prova e só aceita resultado deste código. Prova ausente, antiga ou vermelha para, salvo waiver com motivo, nome e referência. A opinião do segundo leitor não impede o fechamento. Não há um comando único de teste. |
| 7 | **Cost** | **AUSENTE** | Continua fora desta classificação, como no quadro anterior. O contador local existe e não entra na fila de evolução. |
| 8 | **Governance** | **PARCIAL** | O freio na sessão e o manual do portal existem. No Azure DevOps deste repositório, as três regras do tronco ainda estão desligadas. A busca de CPF continua como leitura do diff antes do commit. O que falta para subir a classificação está no Loop 5. |

**Kernels já existentes:** `agent-policies`, `evidence-gate`, `fluxo-events`, `data-check`, e também `memory-gate`, `context-builder`, `eval-gate`, `tool-registry`, `reliability-gate`. O contador de custo existe e permanece fora desta fila.

**Ainda não começou:** ontologia de negócio (Loop 8). Falta o vocabulário do negócio — a dor, as fontes e o sentido das palavras — antes de desenhar o projeto.

---

## 2. Princípio de implementação

Cada evolução é entregue como **Loop SDD** no próprio canônico — mesma cadência que o harness
já usa para evoluir features:

```
Loop N
├── Fase 0 — IDEIA        → ADR + problema delimitado
├── Fase 1 — REQUISITOS   → contrato YAML + critérios de aceite
├── Fase 2 — DESIGN       → kernel em config/ + seed + install
├── Fase 3 — IMPLEMENTAR  → CLI + tests + wiring agents/commands
└── Fase 4 — ENCERRAR     → cheatsheet + propagate install-harness + retrospectiva
```

**Regra:** um loop = **um kernel ou um pacote coeso**. Não misturar memory + eval no mesmo loop.

---

## 3. Loops de evolução (ordem recomendada)

### Loop 1 — `memory-gate` (anel Memory) — P0

**Status 2026-10-14:** shipado. Fonte: ADR 006 (aceita 2026-10-11), decisão 5, superada em parte pela ADR 013. Call site por instrução e fail-soft: prefetch no enter do harness-build, extract no fechamento do harness-ship. O `stop` do Cursor pede o extract uma vez e não inventa os três textos. O `sessionEnd` não chama a CLI. Segundo extract continua duplicando. SI da lição confirmado em 2026-10-14: nível a.

**Problema:** conhecimento morre na sessão; projetos multi-dia repetem erros.

| Fase SDD | Entregáveis | Critério de sucesso |
|----------|-------------|---------------------|
| **0 — Ideia** | ADR 006; escopo: episodic + semantic mínimo | ADR aceita; escopo ≤ 1 kernel |
| **1 — Requisitos** | `memory-gate.yaml`; schema `.harness/memory/` | Contrato versionado; camadas definidas |
| **2 — Design** | `config/memory_gate/` (load, append, prefetch, extract) | Seed `KEEP` via install; orthogonality documentada |
| **3 — Implementar** | CLI `prefetch \| append \| extract`; call site de extract no fechamento do harness-ship (instrução fail-soft; o `stop` pede o extract, ADR 013) | Testes pytest; lesson extraction em ship |
| **4 — Encerrar** | Cheatsheet; wiring `harness-build`/`harness-ship` | Re-install propaga; retrospectiva no canônico |

**Camadas mínimas:**

```yaml
working:    janela atual (efêmera)
episodic:   .harness/memory/sessions.jsonl
semantic:   .harness/memory/MEMORY.md
procedural: candidatos a skill/KB (manual review)
```

**Não fazer neste loop:** embeddings, vector DB, sync cross-machine.

---

### Loop 2 — Context Engineering (anel Context) — P0

**Status 2026-10-14:** shipado com ressalva. ADR 007 aceita e referencia o memory-gate como texto no manifesto da fase 3, sem importar o pacote. `docs/context-builder.md` cobre write, select, compress e isolate. A ADR 013 supera o ponto em que a lista não tinha hook. O catálogo do Cursor continua mostrando a tool; o hook nega a execução quando há fase ativa.

**Problema:** contexto estático (rules/KBs sempre carregados); sessões longas degradam.

| Fase SDD | Entregáveis | Critério de sucesso |
|----------|-------------|---------------------|
| **0 — Ideia** | ADR 007; depende de Loop 1 (prefetch memória) | ADR referencia memory-gate |
| **1 — Requisitos** | Spec Context Builder; política de compaction | Documento com 4 estratégias: write/select/compress/isolate |
| **2 — Design** | Template `HANDOFF.md`; skill `context-handoff` | Handoff entre fases SDD padronizado |
| **3 — Implementar** | Context Builder em `harness-build`/`harness-define` | KB/tools montados por fase+task, não always-on |
| **4 — Encerrar** | Guia HTML ou cheatsheet; update agents workflow | Agents citam handoff no exit de fase |

**Não fazer neste loop:** compaction automática via LLM em runtime (só spec + handoff manual primeiro).

---

### Loop 3 — `eval-gate` (anel Evaluation) — P0

**Status 2026-10-15:** forte. ADR 018. O fechamento roda a prova. Resultado ausente, antigo, vazio ou divergente bloqueia. Waiver completo (motivo, responsável e referência) cobre a falha ou a mudança sem caso novo. Mudar o `expect` exige aprovação registrada. Exit 1 do `run` continua sendo falha. O `eval-judge` é fail-soft e o veredito não trava o ship. Não há alvo `make test`. O `evidence-gate check` não exige `eval.matched` / `eval.total` nem `eval_ship`.

**Problema:** gate verde ≠ regressão; mudança no harness não tem prova mecânica.

| Fase SDD | Entregáveis | Critério de sucesso |
|----------|-------------|---------------------|
| **0 — Ideia** | ADR 008; escopo: eval offline + judge separado | Separação geração ≠ avaliação explícita |
| **1 — Requisitos** | `eval-gate.yaml`; rubricas por tipo (DE, infra, refactor) | ≥ 3 casos golden por rubrica |
| **2 — Design** | `config/eval_gate/`; agent `eval-judge` (workflow/) | Judge não herda narrativa do builder |
| **3 — Implementar** | CLI `run \| report`; CI no canônico (`make test` + eval) | Regressão falha se score cair |
| **4 — Encerrar** | Integração evidence-gate no close; `/scorecard` estendido | Métrica eval por entrega |

**Não fazer neste loop:** eval online em produção, multi-model ensemble.

---

### Loop 4 — `budget-gate` (anel Cost) — P1

**Status 2026-10-14:** ausente nesta classificação, como no quadro anterior. O contador existe no repositório (ADR 009 e ADR 015). Este plano não pede evolução dele agora.

**Problema:** sessões longas sem limite de turns/tokens/$.

| Fase SDD | Entregáveis | Critério de sucesso |
|----------|-------------|---------------------|
| **0 — Ideia** | ADR 009 | Escopo: contador local, não billing cloud |
| **1 — Requisitos** | `budget-gate.yaml`; limites por sessão e por slug | Schema com soft-warning + hard-stop |
| **2 — Design** | `config/budget_gate/`; integração fluxo-events | Evento `budget_warning` / `budget_exhausted` |
| **3 — Implementar** | CLI `check \| status`; hook pre-turn nos agents | Loop para quando budget estoura |
| **4 — Encerrar** | Campo `custo_estimado` em `entregas.jsonl` (opcional) | Scorecard exibe custo por entrega |

**Não fazer neste loop:** model routing automático (Loop 4b futuro).

---

### Loop 5 — Governance reforçada (anel Governance) — P1

**Status 2026-10-14:** shipado com ressalva. ADR 010 aceita. Severidade `pr` em `agent-policies.yaml`, famílias `airflow` e `databricks-uc`, skill `pii-scan`, `docs/governance-playbook.md`, §1.3 em três estados em `seguranca.md` e `docs/guia/06-seguranca.html`. Freio local e playbook existem. Remote aplicado deste repositório não está confirmado. A trilha única de evidence + fluxo + entregas ficou de fora (WON'T da ADR). `pii-scan` não é git hook.

**Problema:** §1.3 — gates locais contornáveis.

| Fase SDD | Entregáveis | Critério de sucesso |
|----------|-------------|---------------------|
| **0 — Ideia** | ADR 010; matriz propose/apply por risco | Tabela: auto / ask / PR / deny |
| **1 — Requisitos** | Expandir `agent-policies.yaml`; doc branch protection | Novas famílias (Airflow prod, writes UC) |
| **2 — Design** | Playbook Azure DevOps/GitHub Edit policies | Passo a passo fora do código |
| **3 — Implementar** | PII/LGPD scan skill; audit trail unificado | evidence + fluxo + entregas correlacionados |
| **4 — Encerrar** | Update `seguranca.md`; guia `06-seguranca.html` | §1.3 atualizado com o que ficou server-side |

**Não fazer neste loop:** tag `prod-*` (já marcada Fase 2 git hygiene).

**Para sair de PARCIAL (decisão de 2026-10-15).** O anel sobe quando uma pessoa ligar, no portal, a trava do tronco e confirmar que ela está ativa. O commit num branch de trabalho continua livre. A trava é outra: `master` e `main` só mudam quando um pull request é concluído.

Este repositório está no Azure DevOps (`Infraestrutura` / `agent-harness-canonico-v2`). O caminho é Repos → Branches → o tronco → Branch policies. Repetir em `main` se esse branch existir. Marcar as três regras:

1. Push direto desligado.
2. Entrada no tronco só pela conclusão de um pull request.
3. No mínimo um revisor humano, e o autor do pull request não conta.

Senha ou token só identificam quem envia. Com a policy desligada, quem tem permissão de escrita atualiza o tronco direto. A revisão que só ocorre quando o autor pede também mostra que a terceira regra ainda está desligada.

No clone local a mesma trava não bloqueia. O `pre-push` avisa e deixa o push seguir. Na sessão do agente, a severidade `pr` pede pull request quando o comando contém `main` ou `master`. `git push origin HEAD`, feito em cima do tronco, não contém essas palavras. `--no-verify` e um clone sem ganchos também passam. O portal é o que recusa o push.

Depois que as três marcas estiverem ligadas, a pessoa confirma por escrito. Só então o texto deste repositório pode dizer que o remoto está protegido. O manual sozinho não conta. O agente não chama a API do portal. A confirmação vale só para este repositório. Outros projetos seguem `docs/governance-playbook.md`.

A busca de CPF permanece a skill `pii-scan`, no diff preparado para commit. Ela não vira gancho do Git. O gancho local continua só para segredo.

Ficam de fora deste passo: GitHub Actions, pipeline obrigatório do Azure, status check obrigatório, code owners, tag `prod-*` e API de portal.

---

### Loop 6 — Tool Registry (anel Tools) — P1

**Status 2026-10-15:** forte. ADR 020. O `dispatch` continua conferindo nome, mount, schema, teto e `--escalated`. Não invoca a tool e não sobe processo. `.mcp.json` nasce vazio. `extras-apply` grava só a integração pedida. `clear-phase` desliga as duas. A lista de tools do ADR 007 não bloqueia o IDE.

**Problema:** tools sem contrato formal; MCPs carregados em excesso.

| Fase SDD | Entregáveis | Critério de sucesso |
|----------|-------------|---------------------|
| **0 — Ideia** | ADR 011 | Escopo: registry + dispatcher, não novos MCPs |
| **1 — Requisitos** | Schema tool JSON; error shapes padronizados | `retryable`, `permission`, `schema_violation` |
| **2 — Design** | `config/tool_registry/`; mount on-demand por task | Integração Context Builder (Loop 2) |
| **3 — Implementar** | Dispatcher validate → execute; tests | Unknown tool → erro retryable |
| **4 — Encerrar** | Update MCP docs; install propaga registry | Tools de escrita exigem escalação |

---

### Loop 7 — Reliability dev-session (anel Reliability) — P1

**Status 2026-10-15:** forte. ADR 019. O Dev Loop segue com o ledger e a trava de três falhas de `/validar`. Pipeline e fluxo do projeto têm cadernos separados e perguntam quando o passo ficou no meio. Sem hook. `--resume` não escolhe `skip`, `rerun` nem `reset`. O kernel não religa job nem grava o comando.

**Problema:** recovery de sessão de dev, não de pipeline.

| Fase SDD | Entregáveis | Critério de sucesso |
|----------|-------------|---------------------|
| **0 — Ideia** | ADR 012 | Escopo: Dev Loop durável + checkpoints pós side-effect |
| **1 — Requisitos** | Política checkpoint por consequência | Lista o que checkpoint vs recompute |
| **2 — Design** | Estado Dev Loop em `.claude/dev/progress/` | Retomar PROMPT após crash |
| **3 — Implementar** | Idempotency keys em commands destrutivos; circuit breaker | Retry não repete side effect |
| **4 — Encerrar** | Update `DEV-LOOP.md`; testes recovery | Dev Loop retoma de estado consistente |

---

### Loop 8 — Ontologia de negócio (anel Context + Memory) — P2

**Status 2026-10-14:** não iniciado. Não há ADR 013, KB `ontologia-negocio` nem skill `business-context`. Não implementar até um SDD próprio.

**Problema:** harness técnico forte; camada semântica/negócio não é first-class.

| Fase SDD | Entregáveis | Critério de sucesso |
|----------|-------------|---------------------|
| **0 — Ideia** | ADR 013 | Escopo: KB + skill + gate define, não grafo runtime |
| **1 — Requisitos** | KB `ontologia-negocio`; skill `business-context` | Template entrevista dor→fontes→semântica |
| **2 — Design** | Gate em `harness-define`: ontologia mínima | Checklist antes de `harness-design` |
| **3 — Implementar** | Grafo de dependências em markdown/mermaid no PRD | Nós/arestas documentados por projeto |
| **4 — Encerrar** | Integração data contracts ODCS como gate DE | `/validar` falha sem contrato quando marker DE |

---

## 4. Mapa — anel × loop SDD de implementação

| Anel | Loop(s) | Prioridade | Estado 2026-10-14 |
|------|---------|------------|-------------------|
| Memory | Loop 1 | P0 | forte |
| Context | Loop 2, Loop 8 | P0 / P2 | forte; Loop 8 não iniciado |
| Evaluation | Loop 3 | P0 | forte |
| Cost | Loop 4 | P1 | ausente |
| Governance | Loop 5 | P1 | parcial |
| Tools | Loop 6 | P1 | forte |
| Reliability | Loop 7 | P1 | forte |
| Orchestration | Transversal (wiring em cada loop) | — | forte |

---

## 5. Mapa — evolução × fase SDD de uso

O que cada fase SDD ganha com os loops 1–7 no código. O Loop 8 ainda não entra.

| Fase SDD | Agentes | Loops que beneficiam | Capacidade nova |
|----------|---------|----------------------|-----------------|
| **0 — IDEIA** | `harness-brainstorm` | L2 | `context_builder write --phase 0` |
| **1 — REQUISITOS** | `grill-me`, `harness-define` | L1, L2 | Prefetch de memória no build; handoff da fase 1. Ontologia só no Loop 8 |
| **2 — PRD_HARNESS** | `harness-design`, `harness-architect` | L2, L6 | Context Builder grava handoff. Tools: dispatcher local; extras só se a fase pedir |
| **3 — IMPLEMENTAR** | `harness-build`, `revisor-codigo` | L1, L3, L4, L5, L7 | Prefetch; eval-gate; budget; policies `pr`; reliability no Dev Loop |
| **4 — ENCERRAR** | `harness-ship`, `/scorecard` | L1, L3, L4 | Extract da lição; `eval.matched`/`eval.total`; `custo_estimado` |

---

## 6. Dependências entre loops

```text
Loop 1 (memory-gate)          shipado
    └── Loop 2 (context)      shipado com ressalva
            └── Loop 6 (tool registry)   shipado com ressalva — mount on-demand não feito
Loop 3 (eval-gate)            forte — ADR 018
Loop 4 (budget-gate)          shipado com ressalva
Loop 5 (governance)           shipado com ressalva — remote não confirmado
Loop 7 (reliability)          forte — ADR 019
Loop 8 (ontologia)            não iniciado — depois do Loop 2
```

**Ordem que foi executada:** `1 → 2 → 3 → 4 → 5 → 6 → 7`. **Próximo:** Loop 8.

---

## 7. Evoluir em cima do existente (não reinventar)

| Kernel atual | Evolução natural | Estado |
|--------------|------------------|--------|
| `agent-policies` | Loop 5 — severidade `pr`, famílias airflow e databricks-uc | feito, com ressalva de remote |
| `evidence-gate` | Loop 3 — campos de eval no close, sem exigir no `check` | feito, com ressalva |
| `fluxo-events` | Loop 4 — eventos de budget | feito |
| `canonical_data_check` | Loop 8 — gate ontologia/contrato DE | ainda não |
| `/install-harness` | Foundation copia os YAML dos loops 1–7 | feito para 1–7 |

---

## 8. Top 8 evoluções (prioridade original)

| # | Evolução | Loop | Anel | Estado 2026-10-14 |
|---|----------|------|------|-------------------|
| 1 | `memory-gate` | 1 | Memory | forte |
| 2 | Context Builder + handoff | 2 | Context | forte |
| 3 | `eval-gate` + judge independente | 3 | Evaluation | forte |
| 4 | Governance server-side + PII gate | 5 | Governance | parcial |
| 5 | `budget-gate` | 4 | Cost | ausente |
| 6 | Tool Registry | 6 | Tools | forte |
| 7 | Checkpoints + idempotency (dev) | 7 | Reliability | forte |
| 8 | KB/skill ontologia de negócio | 8 | Context | não iniciado |

---

## 9. Próximo passo

1. Abrir o SDD do **Loop 8** — ontologia de negócio (ADR 013 ainda não existe).  
2. Não reabrir os loops 1–7 para “completar 100%” sem um critério novo e explícito. As ressalvas acima são decisão aceita nas ADRs 006–012 ou gap que o código deixou de propósito (`WON'T`).  
3. Governança continua **parcial**. O próximo passo humano está no Loop 5: ligar no Azure DevOps deste repositório as três regras do tronco (push direto desligado, pull request obrigatório, um revisor que não seja o autor) e confirmar por escrito. Até essa confirmação, este plano não afirma que o remoto está protegido.

---

## 10. Explicitamente fora de escopo

- Monitoramento autônomo 24/7 de pipelines  
- Auto-correção operacional de jobs  
- PR automático para deploy em produção  
- Agente observador de infra em runtime  
- Dark Factory / fábrica de software autônoma  
- Implementar o Loop 8 dentro de uma auditoria documental  
