# Converge

Coordenador fino. Ele chama os binários públicos do Seamwise e do Task-Spec. Não importa, não vende e não copia a implementação dos dois.

Leitura de 16 de outubro de 2026 em `/datalake/workspace/fabiano/bootcamp-dark-factory/app/converge/converge`. Release descrita no README: Converge 0.2.0, CLI `cvg` 0.2.0, ao lado de Seamwise 0.2.0 e Task-Spec 3.8.0.

## Problema que resolve

Um agente de chat escreve bem e mistura papéis: quem decompõe, quem autoriza a task, quem executa e quem aceita. O Converge existe para a sequência entre motores independentes, o vínculo executável, a execução limitada e o recibo de composição. A frase do README é: coordenar intenção, decomposição, autoridade da task, execução e settlement sem duplicar autoridade.

A regra que o próprio texto repete: capacidade duplicada é tolerável. Autoridade duplicada não é. Revisão do Seamwise não autoriza despacho. Recibo de materialização do Task-Spec não assina a task. Narração do modelo não é evidência de settlement.

## Peças

| Peça | Onde | Papel |
|---|---|---|
| CLI `cvg` | `bin/` | Árbitro. A skill acha o próximo passo; o comando decide |
| Onze skills | `skills/` | O instalador projeta exatamente onze skills para `.agents/skills/`, `.claude/skills/` e `.grok/skills/` |
| Contratos | `contracts/` | Matriz de 60 formas de CLI e schemas JSON. Envelope: `ConvergeCLIResult/v1` |
| Workspace | `cvg/` | Docs, ADRs, swimlanes, tasks, execution, receipts. Um path explícito vence a descoberta |
| Cockpit | `apps/cockpit/` | Superfície só de leitura sobre `cvg snapshot`. Não autoriza trabalho |
| Motores externos | env `CVG_TASKSPEC_BIN`, `CVG_SEAMWISE_BIN` | Binários de fora. `cvg tasks *` é `exec taskspec …` |

Não há destino Cursor no `install.sh` do Converge. O plugin Claude (`.claude-plugin/`) carrega as onze skills e o `cvg`. O Task-Spec entra instalado à parte, na versão pinada 3.8.

`cvg setup harness` gera um `AGENTS.md` curto, só de roteamento, sem sobrescrever o que já existe. O bind (passo 7B) emite `AGENTS.task.md` com identificadores, não com o conteúdo da task.

## Fluxo — a descida

Duas fases e uma barreira. Guia: `docs/guides/descent.md`.

**Desenho, conduzido por humano (passes 0–4).**

| Pass | Skill | Saída | Gate |
|---|---|---|---|
| 0, opcional | `idea-to-brd` | BRD na voz do dono, ou um no-go | `CHECK_BRD` |
| 1 | `brd-docs-to-tech-req` | tech-spec com requisitos falsificáveis | `CHECK_TECH_SPEC` |
| 2 | `tech-req-to-adrs` | ADRs de grounding contra o sistema real | `CHECK_ADR` |
| 3 | `reqs-to-swimlane-plans` | um sketch por swimlane, nas costuras reais | `CHECK_PLAN` |
| 4 | `sketch-plans-adversarial-review` | planos endurecidos + log de objeções + aceite do dono | `CHECK_CONSENSUS` |

O pass 4 é a barreira. É o último aceite humano antes da máquina. Objeção sem decisão do dono deixa a barreira aberta: nada depois do pass 4 é despachável.

**Construção, conduzida pela máquina (passes 5–8).**

| Pass | Quem | Saída | Gate |
|---|---|---|---|
| 5 | CLI `taskspec` avulsa. Não é skill espelhada do Converge | Task-Specs atômicas com evals executáveis | `TIER=1` (selo HMAC) |
| 6, opt-in | `task-specs-to-issues` | issues no tracker com `blocked-by` | `CHECK_REGISTER` |
| 7 | `task-to-runtime-contract` | contrato de runtime + brief da task | `CHECK_RUNTIME_CONTRACT` |
| 8 | `task-loop` | uma issue, loop limitado até eval verde, PR | `TASK_LOOP=SETTLED` (e estados de parada) |

`cvg lane` escolhe `FAST`, `NORMAL` ou `FULL`. O README e o guia dizem que a lane nunca dispensa um gate.

## Lane routing (FAST, NORMAL, FULL)

`cvg lane` **não é um pass** — classifica a intenção numa rota que o condutor (`cvg next`, `cvg next pre N`) usa ao decidir quais passes entram na ordem. Implementação delegada a `task-spec/classify-lane.py` (token `LANE=FAST|NORMAL|FULL|USAGE_ERROR`). Fonte canônica: `docs/reference/cli.md` (comando `lane`) e `docs/guides/descent.md` (seção *Lane routing*).

| Lane | Passes na ordem (números Converge) | Quando usar (resumo da CLI) |
|---|---|---|
| **FAST** | 5, 7, 8 | Mudança pequena e **reversível** — tasking, bind/runtime, loop |
| **NORMAL** | 1, 2, 5, 7, 8 | Desenho parcial (tech-spec + ADR) + construção |
| **FULL** | 0–8 | Descida completa; **costura nova força FULL** |

**Como a lane é calculada:** `cvg lane` executa `bin/cvg-classify-lane.py` (não é inferência do modelo). Entrada: frase de intenção + opcional `--files N` e `--paths`. Saída: token `LANE=FAST|NORMAL|FULL`, lista de passes e `reasons` / `hard_floors`. O condutor `cvg next --lane …` usa essa ordem ao sequenciar; o agente de chat **roda** o comando e **não substitui** o classificador por opinião própria (skill `evidence-to-next-pass`).

Regras **ROUTES but never WAIVES** (mesma referência de CLI):

- Tocar auth, dinheiro, migrações, segredos, API pública ou qualquer coisa **irreversível** → **nunca** FAST.
- Costura nova → FULL.
- Nenhuma lane despacha spec **não assinada** (`signed_off`).
- Cada pass que permanece na rota ainda exige seu gate; todo fim de loop ainda exige eval verde + path guard.

Ordem explícita no condutor: `skills/evidence-to-next-pass/references/folder-map.md` (FAST = 5→7→8, NORMAL = 1→2→5→7→8, FULL = 0→8). Settlement: lane FULL (ou `--verify`) liga verificação tier-2 — ver `docs/concepts/compose-and-settlement.md`.

Jornada composta, na ordem que o README mostra:

```bash
cvg compose prepare --source recipe.yaml    # COMPOSE=NEEDS_REVIEW
cvg compose review --reviewer "..." --reason "..."
cvg compose preview
cvg compose materialize                     # folhas ainda com signed_off: false
taskspec gate --stamp cvg/tasks/T-....md    # só isto autoriza a folha
cvg bind --task cvg/tasks/T-....md
cvg loop --issue T-... --agent codex
```

## O que garante a ordem

Três mecanismos distintos, todos no disco.

1. **Condutor por evidência.** A skill `evidence-to-next-pass` vira `cvg next`. Ela olha o que já está no workspace e nomeia o próximo pass. `cvg next pre N` é a porta: `PASS_PRE=OK` ou `PASS_PRE=MISSING` (sai 1). O script `skills/evidence-to-next-pass/scripts/next-pass.sh` percorre a ordem da lane; se um pass anterior não deixou evidência, o alvo não começa. Se o alvo é maior que 4 e a barreira está aberta, a mesma porta recusa. O texto do README é explícito: presença de evidência não é veredito. `cvg next` sequencia; os gates decidem.
2. **Gate do pass.** Cada pass fecha com um token estável (`CHECK_BRD`, `CHECK_ADR`, `CHECK_CONSENSUS`, …). Conversar com o agente não substitui o token.
3. **Fronteira de motor.** `docs/concepts/authority.md`: o compose pede `SeamwiseCapabilities/v1` e recusa o motor se ele declarar `materializes_tasks` ou `dispatch_authority`. Pede `TaskSpecCLIResult/v1` e exige 3.8.x. O recibo de composição grava `dispatch_authorized: false`. Só `taskspec gate --stamp` pode virar `signed_off` na folha. O pacote npm é impedido de embarcar `skills/task-spec/` ou uma implementação do Seamwise.

Chat guiado (`cvg next --guided`) oferece `CONTINUE`, `EXPLAIN`, `INSPECT` ou `PAUSE` e espera. Não cria um segundo loop e não guarda estado de chat.

## O que o Converge não faz

- Não decompõe no lugar do Seamwise e não valida o miolo do Task-Spec.
- Não escreve código de produto. Quem muda o produto é o executor, dentro do contrato. Coordenador e observador não escrevem produto. O executor não aceita o próprio trabalho.
- Não faz merge, não faz push e não abre PR no branch do usuário, salvo pedido humano explícito. O README limita o público a "factory compose + settlement", não ao caminho cotidiano de consultoria.
- Não é o manager que escolhe e espalha várias tasks. O `task-loop` pega uma issue.
- Não promete, na 0.2.0, frota de manager, confiabilidade de produção, tracker ao vivo, nem aprovação autônoma.
- O instalador do Converge não instala a implementação do Task-Spec nem a do Seamwise. A ordem de install no README é: Task-Spec pinado, depois Seamwise, depois Converge.

Tabela de autoridade (resumo do `docs/concepts/authority.md`): Seamwise é a única autoridade de costura, swimlane, perna e `TaskPlan/v1`. Task-Spec é a única autoridade de validação, materialização, selo, eval e aceite. Converge é a única autoridade da sequência entre motores, do contrato de runtime e do recibo. O humano aceita a topologia. O Cockpit só observa.
