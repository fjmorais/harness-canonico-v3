# PRD — Context Engineering

Slug: `context-engineering`  
Repo: Agent Harness Canônico (framework — não produto)  
Branch: `feat/context-engineering`  
Data: 2026-10-11  
Tipo: **e** — evolução do harness canônico  
SI: **a** (dados abertos, sintéticos ou públicos)  
Fontes: `00-ideia.md`, `00b-codebase.md`, `01-grill.md` (decisões 1–21 fechadas; judge do grill pulado)

> Decisões do grill/define estão fechadas. Este PRD as materializa e preenche o catálogo que o grill deixou para o design.

---

## Problem Statement

A sessão do agent carrega contexto demais e, quando fica longa, degrada. Rules transversais e os 21 KBs estão disponíveis o tempo todo. Não há um recorte por fase e por task. O handoff que existe hoje ou vai para o diretório temporário do sistema, ou é o `HANDOFF.md` da raiz, que o `/sync-context` trata como estado de sessão. Nenhum dos dois é o handoff da fase SDD.

O sintoma é chat inchado. O problema real é a ausência de um kernel que grave, por slug, o handoff da fase que está saindo e o manifesto da fase que está entrando. Memória, aceite, telemetria e deny de shell já têm dono. O recorte de contexto não tem.

---

## Solution

Um kernel `context-builder`, no mesmo formato dos kernels já shipados, ortogonal ao memory-gate:

1. Contrato versionado na raiz, com o default de KB, skill e tools por fase SDD 0–4.
2. Engine com duas operações públicas: `render` e `write`. Sem chamada de modelo.
3. `render` grava o manifesto de paths da fase. Não cola o corpo dos KBs.
4. `write` grava as quatro seções que o agent redigiu. Seção vazia ou só com espaço sai 1. Sem teto de bytes.
5. Um arquivo de handoff por slug, substituído a cada write. Um manifesto por slug, substituído a cada render.
6. `render` no enter de `harness-define` (fase 1) e de `harness-build` (fase 3, com `--task`).
7. `write` no exit de brainstorm, define, design, build e ship. O exit cita o path.
8. A fase de implementar cita o comando de prefetch do memory-gate. O pacote não importa esse kernel.
9. A task pode trazer uma seção `## Context`. Chave presente substitui o default daquela lista. Chave ausente mantém o default. Seção ausente mantém o default inteiro.
10. Path listado que não existe: `render` sai 1 e não grava o manifesto.
11. Install foundation sem seed. A skill `context-handoff` só roteia o write.
12. Sem agent novo, sem hook de IDE, sem Dev Loop, sem compaction por LLM.

A sessão nova lê o handoff do slug. O manifesto nasce de novo no enter seguinte. Isso não é um resumo automático do chat.

### Costas de teste (seams)

A costura mais alta é a CLI e as funções públicas `render` e `write`, no mesmo estilo de `tests/memory_gate/` e `tests/evidence_gate/`. O teste não inspeciona helper privado. O wiring é teste de texto nos agents e na skill.

Essas costas já foram fechadas nas decisões 1–21. O catálogo abaixo é o preenchimento que o grill reservou ao design. O PRD não reabre o mecanismo.

### Catálogo por fase

O contrato instalado vale para qualquer projeto filho. KB de domínio (Databricks, Airflow, FastAPI e os outros dezoito além de testing) não entra no default. Se entrasse, o install devolveria o problema que este loop resolve. Esses KBs entram na seção `## Context` da task.

Cada path de KB é o `index.md` do domínio, não a pasta inteira. Cada path de skill é o `SKILL.md`. O manifesto lista caminhos em `.claude/`. O espelho `.cursor/` é cópia do manifesto e do handoff, não uma segunda lista.

A skill `context-handoff` ainda não existe. Ela entra na fase 4. A task que cria a skill vem antes do teste que dá `render --phase 4` no repo real. Enquanto o arquivo não existir, esse render sai 1, como a decisão 20.

| Fase | Quem chama render | Quem chama write | KB | Skills | Tools | Fonte extra |
|---|---|---|---|---|---|---|
| 0 IDEIA | ninguém | brainstorm, no exit | nenhum | nenhuma | Read, Write, Edit, Bash, AskUserQuestion, Task | nenhuma |
| 1 REQUISITOS | harness-define, no enter | harness-define, no exit | nenhum | grill-me | Read, Write, Edit, Bash, AskUserQuestion | nenhuma |
| 2 PRD_HARNESS | ninguém | harness-design, no exit | nenhum | to-prd, harness-architect, new-adr | Read, Write, Edit, Bash, AskUserQuestion | nenhuma |
| 3 IMPLEMENTAR | harness-build, no enter, com `--task` | harness-build, no exit | testing (só o index) | gen-tests | Read, Write, Edit, Bash, TodoWrite | comando de prefetch do memory-gate |
| 4 ENCERRAR | ninguém | harness-ship, no exit | nenhum | sync-context, context-handoff | Read, Write, Edit, Bash | nenhuma |

Paths do contrato:

```text
fase 1 skills:
  .claude/skills/grill-me/SKILL.md

fase 2 skills:
  .claude/skills/to-prd/SKILL.md
  .claude/skills/harness-architect/SKILL.md
  .claude/skills/new-adr/SKILL.md

fase 3 kb:
  .claude/kb/testing/index.md
fase 3 skills:
  .claude/skills/gen-tests/SKILL.md
fase 3 sources:
  python -m config.memory_gate prefetch --slug {slug}

fase 4 skills:
  .claude/skills/sync-context/SKILL.md
  .claude/skills/context-handoff/SKILL.md
```

Exemplo de task que pede domínio. As chaves presentes substituem. Tools omitido mantém o default da fase 3.

```text
## Context

kb:
  - .claude/kb/databricks/index.md
  - .claude/kb/pipeline/index.md
skills:
  - .claude/skills/de-conformidade/SKILL.md
```

---

## Goals (MoSCoW)

### MUST

- Contrato + engine + CLI `render` e `write`, sem LLM
- Defaults da tabela acima, com listas vazias explícitas onde a tabela diz nenhum
- `## Context` opcional: chave presente substitui; chave ausente mantém o default
- Path ausente ou fase desconhecida: `render` sai 1 e não grava
- Quatro seções redigidas pelo agent. Vazio ou só espaço: `write` sai 1. Sem teto de bytes
- Handoff e manifesto substituídos, nunca acumulados
- Call sites da tabela. Exit cita o path do handoff
- Prefetch só como texto no manifesto da fase 3. Sem import de `memory_gate`
- Rules always-on fora do manifesto e sem mudança de `alwaysApply`
- Lista de tools orienta e não bloqueia tool no IDE
- Espelho `.cursor/projetos/` na mesma chamada, se a pasta existir. Se não existir, sai 0
- Skill `context-handoff` só para o write. Skill `handoff` e o handoff da raiz permanecem
- Foundation sem seed
- Pytest do kernel
- Spec `docs/context-builder.md` com write, select, compress e isolate
- ADR 007 curto, referenciando o memory-gate e o limite da lista de tools
- Cheatsheet de uma página

### SHOULD

- Stderr nomeia a seção vazia, a fase desconhecida ou o path ausente

### COULD

- Nada neste loop

### WON'T

- Compaction por LLM e subcomando que resume o chat
- Tool registry, dispatcher e MCP on-demand
- Dev Loop
- Seed em `.harness/`
- Import do memory-gate
- Tirar always-on de segurança, git hygiene ou definição de pronto
- Colar corpo de KB no handoff ou no manifesto
- KB de domínio no default instalado para todo filho
- Substituir a skill `handoff` ou o handoff da raiz
- Teto de bytes
- Hook de IDE
- Agent “context officer”
- Fundir com os outros kernels
- Andaimar um `.claude/` de projeto-filho por cima do canônico

---

## User Stories

1. Como mantenedor do canônico, quero um contrato só de contexto, para o recorte não se misturar com memória, aceite, telemetria ou deny de shell.
2. Como `harness-define`, quero no enter o manifesto da fase 1, para a sessão de requisitos ver a skill de grill e as tools dessa fase.
3. Como `harness-build`, quero no enter o manifesto da fase 3 mais a task, para a implementação ler o index de testing e a skill de testes.
4. Como `harness-build`, quero o comando de prefetch citado no manifesto, para saber que a memória do slug se lê à parte, sem este kernel gravar memória.
5. Como autor de uma task de pipeline, quero uma seção `## Context` com os index de Databricks e pipeline, para essa task carregar domínio e as outras não.
6. Como autor de uma task antiga, quero que a ausência da seção `## Context` mantenha o default da fase, para não editar as tasks já shipadas.
7. Como autor de uma task, quero que uma chave omitida no bloco mantenha o default daquela lista, para acrescentar KB sem reescrever as tools.
8. Como agent de exit, quero gravar as quatro seções no handoff do slug, para a sessão nova não herdar o chat.
9. Como agent de exit, quero o comando recusando seção vazia, para o handoff não nascer em branco.
10. Como agent, quero a CLI sem modelo, para o texto do handoff ser o que eu redigi.
11. Como humano na sessão nova, quero ler um único handoff do slug, para o compress ser esse arquivo.
12. Como humano na sessão nova de define ou build, quero o manifesto gerado de novo, para não reutilizar uma lista velha.
13. Como revisor, quero o segundo write substituindo o arquivo, para o handoff não crescer a cada fase.
14. Como revisor, quero o render da fase 4 falhando enquanto a skill nova não existe, para o manifesto não apontar arquivo fantasma.
15. Como mantenedor de um projeto de aplicação, quero o default sem KB de dados, para o install não me entregar os 21 domínios.
16. Como mantenedor, quero as rules de segurança, git e definição de pronto intocadas, para o recorte não enfraquecer invariante transversal.
17. Como operador, quero a lista de tools só como instrução, para o ADR deixar claro que o IDE não esconde tool.
18. Como instalador, quero foundation sem seed, para o handoff de projeto não ser apagado nem plantado pelo re-install.
19. Como autor da skill `context-handoff`, quero ela cobrindo só o write, para o render continuar na instrução de define e build.
20. Como autor de testes, quero pytest na CLI para default, override, path ausente, fase inválida, seção vazia, substituição e espelho opcional.
21. Como autor do ADR 007, quero a referência ao memory-gate e o limite da lista de tools, para o loop seguinte não fundir os kernels nem prometer bloqueio de IDE.
22. Como operador de Dev Loop, quero o `PROGRESS.md` intocado, para este kernel não criar outra saída de escrita.
23. Como responsável de SI, quero o nível a explícito e a CLI sem scanner, para ficar claro que PII no handoff é dever do agent.
24. Como quem commita, quero handoff e manifesto só no working tree até o acordo, para a git hygiene continuar valendo.

---

## Implementation Decisions

- Um pacote novo, ao lado dos kernels existentes. Não estende memory-gate, evidence-gate, fluxo-events, agent-policies nem o data-check.
- Duas operações públicas: montar o manifesto da fase e persistir o handoff.
- O manifesto não inclui `CLAUDE.md`, `AGENTS.md`, `CONTEXT.md`, o handoff da raiz nem o progresso do Dev Loop.
- Merge da task é por chave. Seção ausente não muda nada. Chave presente substitui a lista inteira daquela chave.
- Fase 3 é a única com KB no default, e esse KB é só o index de testing. Fase 3 é a única com a linha de prefetch.
- Tools da fase 3 são as que o `harness-build` já declara. Tools da fase 1 são as do `harness-define`. O mesmo vale para as outras fases e os agents que escrevem o handoff.
- Call sites por instrução, sem `|| true` em `render` e `write`. O prefetch do memory-gate continua fail-soft no agent de build, separado deste comando.
- Install: categoria foundation, sem `seed: true`. A skill nova entra na mesma categoria.
- Sem agent novo. Um “context officer” ficaria acima de 60% de overlap com define, build e a CLI.
- Este loop evolui o canônico. O architect não rebinda `CLAUDE.md` para um produto-filho e não substitui o `.claude/` do framework por um harness verde.
- ADR 007. O último aceito é o 006. O número 007 está livre.
- Commit de handoff e manifesto continua exigindo acordo humano.

Esboço que o grill já fixou e este PRD completou com o catálogo:

```text
render --slug --phase [--task] → context-manifest.yaml
  kb, skills, tools, sources
  path ausente → exit 1, arquivo não gravado

write --slug --phase --decisoes --pendencias --arquivos --proximo
  → HANDOFF.md com quatro seções
  vazio ou só espaço → exit 1

fase 3 sources:
  python -m config.memory_gate prefetch --slug {slug}
```

---

## Testing Decisions

Um bom teste olha o comportamento de fora: exit code, stderr e o conteúdo dos dois arquivos do slug. Não afirma ordem interna de helpers.

Módulos cobertos: contrato carregável, render do default, override por chave, path ausente, fase inválida, write vazio, write que substitui, espelho quando a pasta `.cursor/projetos/` existe, ausência dessa pasta.

Prior art: `tests/memory_gate/` (CLI sem LLM, wiring por texto, store ausente) e `tests/evidence_gate/` (falha explícita sem gravar lixo). O wiring segue o teste de texto que exige o comando no markdown do agent.

Casos mínimos:

- Render da fase 1 grava a skill de grill e nenhuma KB.
- Render da fase 3 grava o index de testing, a skill de testes e a linha de prefetch.
- Render da fase 3 com `## Context` só de `kb` troca os KBs e mantém skills e tools do default.
- Path inexistente: exit 1 e o manifesto não aparece.
- Fase 9: exit 1.
- Write com seção só de espaços: exit 1.
- Dois writes: o arquivo fica com o texto do segundo.
- Pasta `.cursor/projetos/` presente: os dois lados ficam iguais. Ausente: exit 0 e só o lado `.claude/`.
- O pacote de context não importa memory-gate.
- O markdown de define e build cita `render` no enter. Os cinco agents de fase citam `write` no exit. A skill nova cita só o write.

Fora do CI obrigatório: E2E de IDE, chamada real de modelo e prova de que o Cursor escondeu uma tool.

---

## Out of Scope

Compaction por LLM. Registry de tools. Dev Loop. Seed global. Import do memory-gate. Mudança de always-on. Corpo de KB dentro do handoff. Domínios no default de todo filho. Troca da skill `handoff` ou do handoff da raiz. Teto de bytes. Hook. Agent dedicado. Fusão de kernels. Reescrita do `.claude/` canônico como se este fosse um projeto-filho.

---

## SI Considerations

Nível **a**. Sem `[AVISO_LGPD]` novo. Sem cofre de secrets. A CLI não lê vault e não chama rede.

As seções do handoff são texto livre. O kernel não detecta CPF, email ou segredo. O agent não coloca PII nelas. §1.3: o exit 0 do write não prova ausência de PII. Não há scanner neste loop.

Permissões: escrita só no handoff e no manifesto do slug, nos dois runtimes locais quando a pasta existir. Sem DDL, sem produção, sem credencial.

---

## Further Notes

- Git: branch `feat/context-engineering` em `cab6a89`. Fetch Azure falhou. O acordo de 2026-10-11 (branch local sem sync) permanece. Este PRD não trata o remoto como sincronizado. Working tree suja só com o slug `context-engineering`.
- Não há issue tracker declarado no `CLAUDE.md` deste framework. O PRD fica em `projetos/context-engineering/02-prd.md`, como os kernels anteriores. Não foi aberto issue no GitHub e não foi criado `PRD.md` na raiz do canônico.
- Judge deste PRD: **pulado (b)** em 2026-10-11 — sem `02b-judge.md`.
- Harness Plan confirmado em `03-harness.md` (2026-10-11). Sem código de kernel nesta fase.

## Próximo passo

`/to-tasks`, depois `harness-build`.
