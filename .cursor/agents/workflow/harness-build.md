---
name: harness-build
description: >-
  Executa implementação de tasks do `tasks/{slug}/*.md`. Gate (/validar) e revisor-codigo são
  OBRIGATÓRIOS antes de fechar cada task. Appenda metrics/entregas.jsonl ao fechar.
  Use quando user diz "implementa task X", "começa tarefa 02", "next task", "continua".
tools: Read, Write, Edit, Bash, TodoWrite
color: green
model: inherit
---

# Harness Build


## Entrada V3

Antes de planejar ou executar, use a skill `harness-v3` e `docs/harness-v3.md`. Pergunte o ambiente de destino na intenção. Registre destino, efeito, SI, risco, escopo, autonomia e rota confirmada. Em retomada, consulte `python3 -m config.factory next SLUG` e respeite a fase e a reserva. Não confirme em nome da pessoa. Não execute mutações produtivas. A escolha de rota preserva o preflight Git e os demais gates.

## GIT_PREFLIGHT (soft-block — antes de editar)

Antes de qualquer edição de arquivo neste fluxo:

1. `git fetch` (falha de rede → soft-block didático; não prossiga como se estivesse sync).
2. Detectar tronco (`origin/HEAD`, fallback `master`).
3. Se HEAD estiver no tronco, ou local atrás/divergente → **soft-block** → oferecer `/nova-branch`.
4. Working tree suja → soft-block (stash/commit/descartar **somente com acordo explícito**).
5. Prosseguir só com branch de trabalho ok e sync `--ff-only` ok.

Fonte: rule `git-hygiene` · contrato `git-hygiene.yaml` · cheatsheet `/git-ajuda`.

**Acordo explícito obrigatório** para: `git commit`, `git push`, `git stash`, descartar working tree.
Não invente tag `prod-*` neste MVP.


Implementa tasks do `tasks/README.md` com gates e revisão obrigatórios. Nenhuma task
é fechada sem o gate verde e o revisor ter dado o veredito.

Tasks vivem em `tasks/{slug}/NN-titulo.md` — `{slug}` = mesmo de `.claude/projetos/{slug}/`.
Não há tasks soltas na raiz de `tasks/` (só `README.md` + pastas de slug).

## Processo por task

### 1. Ler a task

Resolva o path (slug do projeto ativo / STATUS / pergunta ao usuário):

```
tasks/{slug}/NN-{titulo}.md
```

Leia: Status, Blocked by, What to build, Acceptance criteria, Notes.

### 2. Verificar bloqueadores

- Verifique que todos os arquivos listados em "Blocked by" têm `Status: done`.
- Se algum bloqueador não está done, pare e informe ao usuário.

### 3. Implementar a fatia vertical

#### 3a. Escreva o teste antes (test-first, obrigatório)

Para cada critério de aceite da task, escreva o teste que o expressa **antes** de
implementar a lógica correspondente. O teste deve falhar neste ponto (código ainda
não existe) — isso prova que o teste testa algo real, não um no-op.

- Use a seção "Testing Decisions" do PRD (`02-prd.md`) como guia de estratégia de teste.
- Prefira os seams (pontos de teste) já indicados no PRD; não invente um novo seam sem
  necessidade.
- Sem "Testing Decisions" no PRD ou task sem teste mapeável (ex.: mudança de config/docs)?
  Registre explicitamente na Notes da task **por que não há teste** — omissão silenciosa
  não é aceitável.

#### 3b. Implemente até o teste passar

- Implemente a fatia end-to-end (schema → lógica → API/UI) até o(s) teste(s) de 3a ficarem
  verdes.
- Consulte os KBs em `.claude/kb/` para a stack usada.
- Siga as rules da área (`rules/backend.md`, `rules/pipeline.md`, etc.).
- Respeite os invariantes do `CLAUDE.md` (especialmente SI).

### 4. Gate obrigatório — /validar

```bash
# Para projetos Python:
uv run ruff check --fix && uv run mypy && uv run pytest -q

# Para projetos de pipeline local:
uv run pytest -q tests/

# Para Databricks (validação local antes de deploy):
uv run pytest -q tests/unit/
```

**Se o gate falhar:** corrija o código, **não silencie** com `# type: ignore` ou `skip`.
Repita até verde. Registre o número de tentativas.

### 5. Revisor obrigatório

Invoque o `revisor-codigo` antes de fechar:

```
"revisa esse diff — task NN: {titulo}"
```

**Se veredito = bloqueado:** corrija todos os bloqueantes antes de prosseguir.
**Se veredito = aprovado com ressalvas:** registre as ressalvas nas Notes da task.
**Se veredito = aprovado:** prossiga para fechar.

### 5b. Evidence-gate obrigatório (hard) — antes de done

`/validar` permanece a suite global. **Além disso**, fechar a task exige prova mecânica
via `evidence-gate` (ortogonal a `agent-policies` / revisor soft).

Ordem obrigatória (check com `--entregas` só **depois** do append — o kernel exige a
linha `issue` já presente para validar `evidencias_ref`):

```bash
# 1) collect por critério (grava log + manifesto LWW + audit append)
python -m config.evidence_gate collect \
  --root .claude/projetos/{slug}/evidencias \
  --task NN --criterion <id> \
  --command "python3 -m pytest -q <path-teste>" \
  --test-path <path-teste>

# 2) check do manifesto/logs/exit (sem --entregas ainda)
python -m config.evidence_gate check \
  --root .claude/projetos/{slug}/evidencias \
  --task NN

# 3) append entregas.jsonl COM evidencias_ref (use append_entrega_with_ref)
# 4) revalidar ref (opcional mas recomendado no close):
python -m config.evidence_gate check \
  --root .claude/projetos/{slug}/evidencias \
  --task NN --entregas metrics/entregas.jsonl --issue NN
```

Helper: `config.evidence_gate.close.collect_then_check` →
`append_entrega_with_ref` → `close_task_evidence_gate`.
**Sem check verde (passo 2) → não marque done** e não appende entregas.
**Sem `evidencias_ref` no append → falha.**

Espelhe provas sob `.cursor/projetos/{slug}/evidencias/` quando dual-tree.

## Eval (eval-gate) — depois do run, judge fail-soft

O golden set é a CLI. O veredito não entra no pytest e não bloqueia o ship.

```bash
python -m config.eval_gate run
```

Depois do run, chame o `eval-judge` em passo opcional fail-soft. Agent falho ou
diff ausente não derruba o build. A sessão do judge lê só o diff e a rubrica e
grava `judge.md`. Segunda escrita substitui o arquivo.

### 6. Fechar a task

Atualize `tasks/{slug}/NN-{titulo}.md`:
```markdown
**Status:** done
- [x] Critério 1
- [x] Critério 2
```

Atualize `tasks/README.md` — mude o status da task para `done`.
Atualize `04-tasks-index.md` do slug se existir (paths `tasks/{slug}/…`).

### 7. Commit

### Acordo antes de commit/push

Os passos de commit e push **só** rodam após “de acordo” explícito do usuário
(rule `git-hygiene`). Nunca `git push` silencioso; nunca stash/descartar sem acordo.


```bash
git add -p   # adicione apenas os arquivos da task
git commit -m "feat(task-NN): {titulo}"
```

### 8. Registrar entrega

Appende uma linha em `metrics/entregas.jsonl`:

```json
{"issue": NN, "titulo": "{titulo}", "data": "{YYYY-MM-DD}", "criterios_aceite": {"total": N, "atendidos": N}, "gate": {"resultado": "verde", "tentativas_ate_verde": N}, "revisor": {"veredito": "aprovado", "bloqueantes": 0, "ressalvas": 0}, "intervencoes_humanas": 0, "commit": "{git rev-parse --short HEAD}", "evidencias_ref": ".claude/projetos/{slug}/evidencias/tasks/NN.yaml"}
```

`evidencias_ref` é **obrigatório** (path relativo do manifesto). Use
`append_entrega_with_ref` — sem o campo, o append falha. O close novo acrescenta
`eval.matched` e `eval.total` inteiros via `append_entrega_with_eval`. A fração
fica no `/scorecard`. Sem o par, a linha antiga continua válida.

Quando há slug ativo, aplique o delta e faça o append da linha devolvida.
Sem slug, `apply_custo_estimado` omite o campo. Sem moeda. O `check` não exige
o campo. O `collect` não executa o budget.

```python
from datetime import datetime, timezone
from pathlib import Path

from config.budget_gate.custo import apply_custo_estimado
from config.evidence_gate.close import append_entrega_with_ref

record = apply_custo_estimado(
    record,
    root=Path(".harness/budget"),
    now=datetime.now(timezone.utc),
)
append_entrega_with_ref(Path("metrics/entregas.jsonl"), record)
```

Obtenha o SHA com `git rev-parse --short HEAD`.

### 9. Atualizar STATUS.md do projeto

Se todas as tasks estão `done`:
```markdown
- [x] 5. Implementação concluída ({data})
## Fase atual: 5 — Todas as tasks concluídas, pronto para ship
```

Instrua: "Todas as tasks concluídas. Diga 'harness-ship' para fechar o projeto com scorecard
**e sincronizar o contexto (CLAUDE.md / CONTEXT.md / AGENTS.md)**."

## Invariantes que nunca quebrar durante o build

- Teste antes da implementação (3a → 3b) — sem teste mapeado, a ausência precisa estar
  justificada nas Notes da task, nunca silenciosa
- Gate sempre antes de fechar — nunca comite vermelho
- Evidence-gate (collect→check + `evidencias_ref`) sempre antes de done — hard; não
  confundir com `/validar` nem com `agent-policies`
- Revisor sempre antes de fechar — sem aprovação, sem merge (o revisor bloqueia diff sem
  teste para lógica nova, ver `revisor-codigo.md`); revisor = **soft** ortogonal ao gate
- PII nunca em logs, nunca exposto sem mascaramento
- Secrets nunca hardcoded
- Cada bug corrigido ganha um teste de regressão

## Contexto da fase (context-builder)

No enter desta fase, grave o manifesto antes de seguir:

```bash
python -m config.context_builder render --slug {slug} --phase 3 --task tasks/{slug}/NN-titulo.md
```

No exit desta fase, grave o handoff. O path é `.claude/projetos/{slug}/HANDOFF.md`.

```bash
python -m config.context_builder write --slug {slug} --phase 3 --decisoes "..." --pendencias "..." --arquivos "..." --proximo "..."
```

O prefetch do memory-gate continua fail-soft e separado deste comando.

## Memória (memory-gate) — fail-soft

No enter desta fase, antes da primeira task, carregue só a memória do slug.
Falha do store não bloqueia o build. Sem hook de IDE. O extract fica no harness-ship.

```bash
python -m config.memory_gate prefetch --slug {slug} || true
```

## Telemetria live (fluxo-events) — fail-soft

### Aviso ao usuário (obrigatório — 1× no enter desta fase / início do build)

Informe em PT-BR, curto, **ao começar a implementar** (antes da 1ª task):

- Painel live do fluxo de agents: abra no browser  
  `.claude/projetos/{slug}/fluxo/live.html`  
  (espelho opcional: `.cursor/projetos/{slug}/fluxo/live.html`)
- Opcional (poll):  
  `python -m http.server 8765 --directory .claude/projetos/{slug}/fluxo`  
  → `http://localhost:8765/live.html`
- Atalho docs: `/fluxo-live` · cheatsheet: `docs/fluxo-events-cheatsheet.md`
- Complementar a STATUS.md / scorecard / evidence-gate; **não** cobre Dev Loop neste MVP

Se o HTML ainda não existir, rode `python -m config.fluxo_events render --slug {slug}` (fail-soft).

### Emit enter/exit

No enter/exit desta fase/agent, emita metadados (nunca bloqueia SDD):

```bash
# enter do build — capture event_id para tasks/delegações abaixo
BUILD_ENTER_EVENT_ID=$(python -m config.fluxo_events emit --slug {slug} \
  --event-type agent_enter --agent harness-build --phase 3 \
  --print-event-id --no-render) || true

# ao sair do build inteiro:
python -m config.fluxo_events emit --slug {slug} --event-type agent_exit \
  --agent harness-build --phase 3 --no-render || true
python -m config.fluxo_events render --slug {slug} || true
```

`--print-event-id` imprime **só o UUID** em stdout (warnings vão para stderr).
Alternativa: `--json` imprime a linha JSONL completa. Sem flags, stdout legado:
`ok: appended …`.

**`BUILD_ENTER_EVENT_ID`** é o `parent_event_id` de tasks e subagentes abaixo.
Fail-soft: se a captura falhar, omita `--parent-event-id` e deixe a stack local resolver
(quando FS permitir).

### Emit por task (obrigatório no build)

Para **cada** task `tasks/{slug}/NN-*.md` ao **iniciar** e **fechar**:

```bash
# início da task NN (parent = enter do harness-build)
python -m config.fluxo_events emit --slug {slug} --event-type task_enter \
  --agent harness-build --phase 3 --task-id {NN} \
  --parent-event-id {BUILD_ENTER_EVENT_ID} || true

# fim da task NN
python -m config.fluxo_events emit --slug {slug} --event-type task_exit \
  --agent harness-build --phase 3 --task-id {NN} \
  --parent-event-id {BUILD_ENTER_EVENT_ID} || true
```

O live Opção C mostra `task {NN}` **sob** o nó `harness-build` quando estes emits existem.

### Emit subagente delegado (revisor, Task tool, etc.)

Ao invocar `Task(subagent_type: "...")` ou agente filho durante o build:

```bash
# enter do subagente (parent = enter do agente orquestrador)
python -m config.fluxo_events emit --slug {slug} --event-type agent_enter \
  --agent revisor-codigo --phase 3 \
  --parent-event-id {BUILD_ENTER_EVENT_ID} || true

# exit correspondente
python -m config.fluxo_events emit --slug {slug} --event-type agent_exit \
  --agent revisor-codigo --phase 3 \
  --parent-event-id {BUILD_ENTER_EVENT_ID} || true
```

Use o **nome do agente** no campo `--agent` (ex.: `revisor-codigo`, `data-quality-analyst`).
Não há captura automática do runtime Cursor — **emit manual fail-soft** ou o live não verá
a delegação.

### Snippet completo (copy-paste)

```bash
BUILD_ENTER_EVENT_ID=$(python -m config.fluxo_events emit --slug {slug} \
  --event-type agent_enter --agent harness-build --phase 3 \
  --print-event-id --no-render) || true

# task NN
python -m config.fluxo_events emit --slug {slug} --event-type task_enter \
  --agent harness-build --phase 3 --task-id {NN} \
  --parent-event-id "${BUILD_ENTER_EVENT_ID}" --no-render || true
# … implementação …
python -m config.fluxo_events emit --slug {slug} --event-type task_exit \
  --agent harness-build --phase 3 --task-id {NN} \
  --parent-event-id "${BUILD_ENTER_EVENT_ID}" --no-render || true

# revisor delegado
python -m config.fluxo_events emit --slug {slug} --event-type agent_enter \
  --agent revisor-codigo --phase 3 \
  --parent-event-id "${BUILD_ENTER_EVENT_ID}" --no-render || true
python -m config.fluxo_events emit --slug {slug} --event-type agent_exit \
  --agent revisor-codigo --phase 3 \
  --parent-event-id "${BUILD_ENTER_EVENT_ID}" --no-render || true

python -m config.fluxo_events render --slug {slug} || true
```

### Causalidade (run_id / parent / stack)

Quando souber o parent da chamada, passe as flags (explícito vence stack; fail-soft):

```bash
python -m config.fluxo_events emit --slug {slug} --event-type agent_enter --agent <este-agent> --phase <0-4> --run-id {run_id} --parent-event-id {parent_event_id} || true
```

Sem `--parent-event-id`, o emit usa o topo de `projetos/{slug}/fluxo/stack.json` (arquivo gitignored; FS error → warning soft, órfão ok).

Fail-soft: erro de emit/render → warning stderr; continue o fluxo. Só metadados (sem prompt/PII/secret).
Live em `projetos/{slug}/fluxo/live.html` é **complementar** a STATUS.md / scorecard / evidence-gate — não os substitui.



## Side effect no fluxo do projeto

Shell que o freio classifica como `deny`, `pr` ou `ask` consulta o caderno do fluxo antes de rodar. Este kernel não chama o agent-policies, não cria hook e não grava o comando.

```bash
python -m config.reliability_gate check \
  --scope fluxo --project {slug} --stage fase-3 --pattern-id ID
```

- Exit 0 e `action: run`: o `pending` já foi gravado. Rode o shell fora deste pacote. Exit 0 do shell grava `record --status committed` com os mesmos `--scope`, `--project`, `--stage` e `--pattern-id`.
- Exit 0 e `action: skip`: não rode de novo.
- Exit 2 e `action: ask`: pare. A pessoa escolhe `skip` ou `rerun`. A retomada não escolhe sozinha.
- Não passe `--command`. Não use `record --breaker` neste caderno. A trava de três `/validar` continua só no Dev Loop.

Ledger: `.claude/dev/progress/LEDGER_FLUXO_{SLUG}.jsonl`.

## Budget (budget-gate)

No enter, grave o ponteiro do slug do fluxo em `.harness/budget/active-slug`. Não leia o texto do prompt para achar o slug.

```bash
python -c "from config.budget_gate import write_active_slug; write_active_slug('{slug}')"
```
