# Harness canônico v2

Fonte de verdade de agents, skills, bases de conhecimento e rules. Não é um produto de aplicação. O que nasce aqui chega nos projetos filhos por um único mecanismo: `/install-harness`.

Leitura de 16 de outubro de 2026 na raiz `/DATALAKE/workspace/fabiano/agent-harness-canonico-v2`, a partir de `CLAUDE.md`, dos contratos em `config/contracts/`, dos agentes em `.claude/agents/workflow/` e da skill `.claude/skills/install-harness/SKILL.md`. O espelho `.cursor/` acompanha agents, skills, rules, KBs e commands. `CLAUDE.md` e `AGENTS.md` ficam na raiz.

## Problema que resolve

Um projeto novo precisa de um jeito repetível de trabalhar com agente: entrevista, requisitos, desenho, tasks, implementação, fechamento, mais freios para não destruir dado e provas de que a task fechou. O canônico empacota esse método e propaga o pacote. O filho executa o método. O canônico não vira o código do filho.

## Peças que o leitor precisa reconhecer

**Catálogo propagável.** Agents em quatro categorias (`workflow/`, `architect/`, `dev/`, `data-engineering/`), skills, doze rules, KBs de domínio, commands. A regra do repositório é: agents e skills genéricos, sem acoplar a um produto.

**Instalador único.** A skill `install-harness` mostra um Install Plan e espera confirmação antes de copiar. O motor é `scripts/install_harness.py`. A tabela stack → artefato é `scripts/stack_map.json` (foundation, fluxo de dev, git hygiene, qualidade de código, e blocos condicionais). Ações: `COPY`, `GENERATE`, `SCAFFOLD`, `AUTO_UPDATE`, `UP_TO_DATE`, `KEEP`, `SKIP_STACK`, `CONFLICT`. Seed com `seed: true` (data-check, policies, evidence-gate, fluxo-events, memory) no reinstall fica `KEEP`. Examples de Databricks e de Key Vault ficam fora do install.

**Fluxo SDD, cinco fases, cinco agents.**

| Fase | Agent | O que grava |
|---|---|---|
| 0 | `harness-brainstorm` | ideia, SI, tipo; em pipeline, runtime e gates de medallion |
| 1 | `harness-define` | grill estruturado |
| 2 | `harness-design` | PRD e montagem do harness do filho |
| 3 | `harness-build` | tasks, com gates de prova |
| 4 | `harness-ship` | sync de contexto, revalidação, retrospectiva |

Há também `harness-iterate` para corrigir um artefato e propagar a cascata. Dev Loop (`.claude/dev/`) é outro circuito, para tarefa pontual, separado das tasks de slug do SDD.

**Kernels locais (CLI Python, sem serem o produto do filho).**

| Kernel | CLI | O que segura |
|---|---|---|
| agent-policies | `python -m config.agent_policies` | freio de shell destrutivo (`deny` / `pr` / `ask`) |
| evidence-gate | `python -m config.evidence_gate collect\|check` | prova de aceite por task: manifesto, log, `evidencias_ref` |
| fluxo-events | `python -m config.fluxo_events emit\|render` | telemetria do fluxo; fail-soft, não bloqueia |
| memory-gate | `prefetch\|append\|extract` | memória episódica em `.harness/memory/`; sem LLM |
| context-builder | `render\|write` | contexto da fase 0–4; handoff |
| eval-gate | `run\|report` e ship-gate | eval offline; o `expect` é o pino |
| budget-gate | `check\|status` | contador local de turnos e minutos; só leitura |
| tool-registry | `dispatch` | valida nome, mount e schema; não sobe processo |
| reliability-gate | `check\|record\|status\|...` | ledger do Dev Loop; no fluxo, pergunta se o passo ficou no meio |
| canonical_data_check | `validate\|baseline\|...` | conformidade de engenharia de dados, pacotes A–E |

Esses kernels são ortogonais entre si. O evidence-gate não exige campo de eval nem de budget. O fluxo-events não substitui o evidence-gate. O agent-policies não é o aceite da task.

## Fluxo que o humano percorre

Ideia → grill → PRD e harness do filho → tasks locais em `tasks/{slug}/` → implementação com `/validar` (ruff, mypy, pytest, e data-check quando o marker manda) → ship com contexto sincronizado.

No brainstorm, vários hard-stops estão escritos no agent: não gravar SDD no tronco git; não avançar pipeline sem runtime declarado por humano; Databricks sem AI-DEV-KIT confirmado encerra o brainstorm. Isso é instrução do agent, conferida quando aquele agent roda.

## O que já garante ordem — e o limite

O pedaço mecânico mais próximo do `cvg next pre` é o context-builder.

- Contrato: `config/contracts/context-builder.yaml`, fases 0 a 4, cada uma com kb, skills, tools e sources.
- `require_previous_handoff` em `config/context_builder/handoff.py`: a fase 0 entra sem handoff. Da fase 1 em diante, `render` exige `HANDOFF.md` cuja linha `Fase:` seja exatamente a fase anterior. Ausente ou de outra fase levanta `RenderRejected`. A ADR 016 registra a consequência: pular da fase 0 para a fase 2 sai 1.
- Com fase ativa (arquivo gitignored `.harness/context/active-phase`), o hook `preToolUse` (`.claude/hooks/context_tools_pretooluse.sh` e `.cursor/hooks/context_tools_pretooluse.py`) nega tool cujo nome não está na lista efetiva. Sem fase ativa, a chamada é permitida. A tool continua no catálogo do IDE. ADR 013 e ADR 016.
- A lista da fase é teto. Se a task declara `tools` em `## Context`, a lista efetiva é o recorte. Tool fora da fase recusa o render.

O que isso segura: entrar no render da fase N sem o handoff da fase N−1, e executar tool fora da lista enquanto a fase está ativa.

O que isso não segura:

- Chamar o agent da fase 4 direto, se ninguém rodou `render`. Sem fase ativa o hook permite.
- Completude do conteúdo. O handoff precisa ter a fase certa e as seções. Ele não é um digest do tech-spec, nem um recibo de revisão de topologia, nem um selo HMAC da task.
- Aceite de task. Isso é o evidence-gate, por task, no build — manifesto em `evidencias/tasks/<id>.yaml`, log com teto de 2 MiB, auditoria append-only. Ortogonal à ordem das fases.
- Telemetria. `fluxo-events` emite e renderiza `live.html`. Falha de emit não bloqueia o SDD. O mapa ao vivo não é um gate.
- Shell destrutivo. agent-policies bloqueia comando, não "pular o grill".
- Ledger do fluxo no reliability-gate: pergunta se um passo ficou no meio e não guarda o comando. Não é a escada `init → map → plan → review → compile`.

Git hygiene acrescenta outra trava de sessão: branch isolada, nome `tipo/escopo`, acordo explícito antes de commit, push, stash ou descarte. Não escolhe a próxima fase do método.

## O que o canônico não faz

- Não é coordenador de dois motores externos com binário público e pin de versão.
- Não emite `TaskPlan/v1`, não sela task com HMAC, não roda TaskMesh.
- Não tem barreira "outro modelo refuta o plano e o dono assina" como gate de máquina antes do build. Existe `adversarial-judge` (OpenRouter) e `eval-judge`, ambos consultivos ou fail-soft: o veredito não impede merge, no texto do próprio invariante de eval-gate.
- Não copia código de produto para dentro de si. Examples mínimos de pipeline ficam fora do `stack_map`.
- Não afirma remote protegido. Freio local (hook, githook, manifesto) é uma coisa; policy no portal é outra; remote aplicado só entra na regra depois de confirmação humana.

Para quem vai comparar com o trio: o canônico é o método e o instalador do método. O trio é uma linha de produção com três autoridades executáveis. Os dois podem conviver. Eles não ocupam o mesmo lugar.
