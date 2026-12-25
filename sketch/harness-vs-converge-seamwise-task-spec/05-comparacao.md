# Comparação

Quatro colunas. **Fato** é o que o arquivo citado diz ou o que a função faz. **Inferência** está marcada no fim de cada bloco. Versões lidas: Converge 0.2.0 (pina Task-Spec 3.8.0), Seamwise 0.2.0, Task-Spec clone candidato 3.10.0, harness canônico v2 no estado do `CLAUDE.md` em 16 de outubro de 2026.

## Papel

| | Converge | Seamwise | Task-Spec | Harness v2 |
|---|---|---|---|---|
| Uma frase | Sequencia motores e fecha recibo | Decompõe e projeta TaskPlan | Contrata, sela, executa no mesh, aceita | Propaga método de agents e gates |
| Autoridade que reivindica | Sequência, bind, settlement | Costura, swimlane, perna, revisão, linhagem | Validação, materialização, selo, eval, aceite | Install, fase SDD, prova por task, freio de shell |
| O que recusa ser | Dono da topologia ou do selo | Materializador e despachante | Agente que escreve o produto e faz merge | Código de produto do filho |

Fato: tabela de `converge/docs/concepts/authority.md`, README do Seamwise, README do Task-Spec ("não é coding agent"), `CLAUDE.md` do canônico ("nenhum código de produto aqui").

## Como a ordem é imposta

| | Converge | Seamwise | Task-Spec | Harness v2 |
|---|---|---|---|---|
| Condutor | `cvg next` deriva o pass da evidência no `cvg/` | `seamwise next` / `next_steps_for_state` | estágios com comando próprio; skill lê o estado da CLI | agents em prosa; `render` exige handoff da fase anterior |
| Porta antes do passo | `cvg next pre N` → `PASS_PRE=OK\|MISSING` (exit 1) | `compile` sem review do digest atual bloqueia | `gate --stamp` antes do mesh; `validate` não sela | `require_previous_handoff`; sem `render`, o hook de tool não está armado |
| Barreira humana | Pass 4, objeção sem dono fecha a descida | `review --accept` explícito; `prepare` para aí | `decompose review` antes de `compile`; supervisor no aceite | SI, runtime de pipeline e AI-DEV-KIT são perguntas no brainstorm; juiz adversarial não bloqueia |
| Falha fechada em integridade | compose recusa motor que reivindica materializar ou despachar | status reconstrói projeção; artefato adulterado falha | selo HMAC; `signed_off` manual é rejeitado | evidence-gate falha manifesto/log; policies falham shell `deny` |

Fato dos mecanismos: `skills/evidence-to-next-pass/scripts/next-pass.sh`; `seamwise/src/seamwise/workspace.py` e `engine/compilation.py`; runbook `first-spec-walkthrough.md`; `config/context_builder/handoff.py` e ADR 016.

Inferência: o trio trata "qual é o próximo comando" como saída de máquina. O canônico trata "qual é a próxima fase" como combinação de instrução de agent mais um handoff textual. Quem pular o `render` não esbarra na escada.

## Instalação

| | Converge | Seamwise | Task-Spec | Harness v2 |
|---|---|---|---|---|
| Porta | `install.sh` / `cvg-install` | `uv tool install` + `seamwise install` das skills | `install.sh` (`--toolkit` ou core) | `/install-harness` + Install Plan confirmado |
| O que copia | exatamente 11 skills; não copia os motores | skills de chat; não copia Task-Spec | CLI, e com `--toolkit` mesh, skill, guias | foundation sempre; categorias por stack; seed `KEEP` |
| Destinos de skill | `.agents`, `.claude`, `.grok`. Sem Cursor no `install.sh` | Codex e Claude | inclui `.cursor/skills/task-spec/` | `.claude/` e espelho `.cursor/` |
| Dependência cruzada | exige binários externos pinados | Task-Spec não é dependência | decomposição nativa é do próprio candidato 3.10 | não chama `cvg`, `seamwise` nem `taskspec` |

Fato: seção Install dos três READMEs; `install-harness/SKILL.md` e `stack_map.json` como fonte única da tabela.

Inferência: os três produtos já escolheram instaladores separados e um coordenador que não vende o motor. O canônico já tem o instalador único do próprio método. Falta nele a característica "chamar autoridade externa", não a característica "ter um instalador".

## Prova e aceite

| | Converge | Seamwise | Task-Spec | Harness v2 |
|---|---|---|---|---|
| Prova de desenho | gates `CHECK_*` e barreira | recibo de review preso ao digest | review HMAC do plano | grill, PRD, ADR no fluxo; juiz é consultivo |
| Prova de feito | `TASK_LOOP` + eval; tier-2 é outro modelo | não aceita entrega | `AcceptanceRecord/v1`, capability proof | evidence-gate por critério + `/validar` |
| Observador | Cockpit só leitura | `report` e `agent-context` não criam autoridade | `status`, `graph` | `live.html` do fluxo-events, complementar |
| O que narração do modelo vale | não é settlement | não é review | não é selo nem aceite | não substitui manifesto nem `/validar` |

## O que um tem e os outros não

**Só o Converge.** Descida de nove passes com barreira no 4, lane que não dispensa gate, recibo de composição com `dispatch_authorized: false`, bind de contrato de runtime que a task não pode alargar, loop de uma issue até PR. Não tem a implementação da costura nem a do selo.

**Só o Seamwise.** Escada `init → map → plan → review → compile` com flags `materializes_tasks: false` e `dispatch_authority: false` dentro de `capabilities`. Compile atômico dos dois JSON. Não tem selo, mesh, nem a descida de BRD até PR.

**Só o Task-Spec (neste clone 3.10).** Selo `hmac-sha256-v3`, TaskMesh com lease e worktree, receitas pinadas antes do selo, aceite de supervisor, formato de task v3, skill para Cursor. A decomposição nativa deste candidato sobrepõe o vocabulário do Seamwise; a release que o Converge pina (3.8.0) não é este clone. Não coordena o Seamwise. Não é o instalador do método canônico.

**Só o harness v2.** Propagação por stack (`SKIP_STACK`, `KEEP` de seed), dual-runtime Claude e Cursor, kernels DE (pacotes A–E), agent-policies, budget, tool-registry, memory-gate, eval-gate com `expect` pinado, Dev Loop separado do SDD. Não tem TaskPlan, HMAC de task, nem condutor `next` cuja saída seja o único próximo comando.

**Os quatro têm, com força diferente.** Contrato versionado (schemas ou YAML). Humano numa fronteira (barreira, review, stamp, SI). Falha fechada em alguma camada (motor, digest, selo, manifesto ou shell). Skills para o chat achar o passo. Nenhum dos quatro trata o texto do modelo como aceite.

Inferência de conjunto: aproximar o canônico do trio é acrescentar autoridade separada e uma escada derivada de artefato. Não é fundir os três repositórios dentro de `install_harness.py`.
