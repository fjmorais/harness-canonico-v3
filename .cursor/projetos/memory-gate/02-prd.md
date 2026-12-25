# PRD — Memory Gate

Slug: `memory-gate`  
Repo: Agent Harness Canônico (framework — não produto)  
Branch: `feat/memory-gate`  
Data: 2026-10-11  
Tipo: **e** — evolução do harness canônico  
SI: **a** (dados abertos, sintéticos ou públicos)  
Fontes: `00-ideia.md`, `00b-codebase.md`, `01-grill.md` (decisões 1–8 fechadas; define enriquecido; judge do grill pulado)

> Decisões do grill/define estão fechadas. Este PRD as materializa.

---

## Problem Statement

Conhecimento morre com a sessão. Um projeto que atravessa vários dias repete o mesmo erro porque o que o agente aprendeu não sobrevive ao próximo enter. Hoje a continuidade está espalhada em prosa e JSONL sem dono único: `tasks/{slug}/`, `metrics/entregas.jsonl`, `.claude/projetos/{slug}/`, `HANDOFF.md` e a memory bridge do Dev Loop (`progress/`), que no disco só tem `.gitkeep`.

O sintoma é retrabalho. O problema real é a ausência de um kernel de framework — contrato, engine e dois call sites — que grave a lição no repositório e a devolva, filtrada pelo slug, na sessão seguinte. Aceite, telemetria, deny de shell e scorecard já têm dono. Memória não tem.

---

## Solution

Um kernel `memory-gate`, no mesmo formato dos kernels já shipados, ortogonal a eles:

1. Contrato versionado na raiz.
2. Engine com quatro operações: `load`, `append`, `prefetch`, `extract`.
3. CLI `prefetch | append | extract`, sem chamada de modelo.
4. Store no git do repo: episódio em JSONL e semântica em Markdown.
5. `append` é a única escrita do JSONL. `extract`, no fechamento do `harness-ship`, chama esse `append` com os três bullets e acrescenta o bloco no Markdown.
6. `prefetch`, no enter do `harness-build`, devolve só o slug pedido.
7. Store ausente ou ilegível: texto vazio, exit 0, aviso. Build e ship seguem.
8. JSONL com teto de 2 MiB e corte de cauda. O Markdown semântico não rotaciona sozinho.
9. Install foundation com seed KEEP. Re-install não apaga a memória do filho.
10. Sem agent novo, sem hook de IDE, sem Dev Loop, sem terceiro arquivo.

O humano no próximo clone lê a lição pelo `git pull`. Isso não é um serviço de réplica.

### Costas de teste (seams)

A costura mais alta é a CLI e as funções públicas que ela chama (`append`, `extract`, `prefetch`), no mesmo estilo de `tests/evidence_gate/` e `tests/fluxo_events/`. O teste não inspeciona helper privado. O wiring dos agents é teste de texto: o markdown do `harness-build` cita prefetch no enter; o do `harness-ship` cita extract no fechamento; não aparece hook de IDE novo para memória.

Essas costas já foram fechadas nas decisões 1–8. O PRD não as reabre.

---

## Goals (MoSCoW)

### MUST

- Contrato + engine + CLI `prefetch | append | extract`
- Store versionado: episódio JSONL e semântica Markdown
- JSONL: teto 2 MiB, rotate keep-tail, aviso, processo não falha
- Markdown semântico sem rotação automática
- `append` como única escrita do JSONL
- `extract` só no ship: chama `append` e acrescenta o bloco do slug
- Três bullets redigidos pelo agent: funcionou, falhou, não repetir. CLI sem LLM
- `prefetch --slug`: blocos daquele slug no Markdown e no máximo 20 linhas JSONL daquele slug
- Store ausente: corpo vazio, exit 0
- Call sites por instrução, fail-soft, espelho `.claude/` e `.cursor/`
- Seed KEEP na foundation
- Pytest do kernel
- ADR 006, um kernel, com os WON'T deste PRD
- Cheatsheet com ortogonalidade e a regra procedural

### SHOULD

- Cabeçalho de bloco estável o bastante para o prefetch fatiar sem índice extra
- Seed com arquivos vazios e comentário curto do formato

### COULD

- Campo opcional de correlação (id de task) na linha, sem mudar os três bullets

### WON'T

- Embeddings, vector DB, serviço de sync entre máquinas
- LLM dentro da CLI
- Hook de IDE para o extract
- Dev Loop, `EXIT_COMPLETE` e `PROGRESS.md` neste kernel
- Arquivo de candidatos e skill/KB nascendo sozinho
- Scanner de PII
- Chave de idempotência
- Commit automático
- Agent “memory officer”
- Unificar com evidence-gate, fluxo-events, agent-policies ou entregas
- Andaimar um `.claude/` de projeto-filho por cima do canônico

---

## User Stories

1. Como mantenedor do canônico, quero um contrato versionado só de memória, para a lição não se misturar com aceite, telemetria, deny de shell ou scorecard.
2. Como `harness-build`, quero receber no enter só a memória do slug atual, para não carregar lições de outros projetos.
3. Como `harness-build`, quero um prefetch vazio quando o store ainda não existe, para o primeiro build do repo seguir.
4. Como `harness-build`, quero que um store ilegível vire aviso e texto vazio, para um arquivo corrompido não travar a task.
5. Como `harness-ship`, quero entregar três bullets no fechamento, para a lição da sessão ficar no repositório.
6. Como `harness-ship`, quero que o extract grave o episódio pela mesma primitiva do append, para existir um único escritor do JSONL.
7. Como `harness-ship`, quero o bloco semântico acrescentado no mesmo fechamento, para a próxima leitura humana ver funcionou, falhou e não repetir.
8. Como agent, quero a CLI determinística, para o texto da lição ser o que eu redigi, não um resumo de modelo.
9. Como humano no clone seguinte, quero os dois arquivos no git, para o pull trazer a lição sem serviço de réplica.
10. Como revisor, quero o JSONL limitado a 2 MiB com corte da cauda, para o arquivo de trabalho não crescer sem teto.
11. Como revisor, quero o Markdown semântico fora dessa rotação, para uma lição antiga não sumir por causa do teto do episódio.
12. Como leitor do prefetch, quero no máximo 20 linhas JSONL do slug, para o contexto do build ter corte mesmo com o arquivo no teto.
13. Como leitor do prefetch, quero só os blocos cujo cabeçalho é o slug pedido, para o Markdown compartilhado não vazar outro projeto.
14. Como mantenedor, quero o call site escrito nos agents de build e ship, para a memória disparar como o truncate do fluxo-events, por instrução.
15. Como mantenedor, quero os dois agents espelhados em `.claude/` e `.cursor/`, para os dois runtimes receberem o mesmo contrato.
16. Como mantenedor, quero install foundation com seed KEEP, para o re-install não apagar a memória que o filho já acumulou.
17. Como autor de testes, quero pytest na CLI cobrindo append, extract, filtro de slug, store ausente e corte de 2 MiB, para o aceite ser mecânico.
18. Como leitor da cheatsheet, quero a frase de ortogonalidade e a regra de promover bullet a skill na mão, para ninguém fundir kernel nem gerar skill sozinho.
19. Como autor do ADR 006, quero o escopo de um kernel e a lista WON'T, para o loop seguinte não herdar embeddings nem Dev Loop.
20. Como operador de Dev Loop, quero a memory bridge `PROGRESS.md` intocada, para este kernel não criar uma segunda saída de escrita.
21. Como quem roda o ship duas vezes, quero a segunda lição gravada de novo, para o sistema não fingir idempotência que não existe.
22. Como responsável de SI, quero o nível a explícito e a CLI sem scanner, para ficar claro que ausência de PII nos bullets é dever do agent, não prova do kernel.
23. Como quem commita, quero a memória só no working tree até o acordo de commit, para a git hygiene continuar valendo.
24. Como instalador, quero o seed com os dois arquivos vazios e um comentário do formato, para o primeiro prefetch ter um store válido.

---

## Implementation Decisions

- Um pacote novo, ao lado dos kernels existentes. Não estende evidence-gate, fluxo-events, agent-policies nem o data-check.
- Quatro operações públicas: carregar o contrato e o store, acrescentar uma linha, fatiar por slug, e orquestrar a lição do ship (linha + bloco).
- A operação de lição não escreve o JSONL por um segundo caminho. Ela chama o append.
- Forma da linha: instante ISO-8601, slug obrigatório, e os três textos (funcionou, falhou, não repetir). Campo de task é opcional e não entra no MUST.
- Forma do bloco: cabeçalho de slug e data, depois os três bullets. O prefetch reconhece o cabeçalho pelo slug.
- Teto do episódio: 2 MiB no arquivo de trabalho, keep-tail, aviso em stderr, exit 0. O histórico git antigo permanece nos commits anteriores.
- Prefetch: no máximo 20 linhas daquele slug, mais os blocos daquele slug. Sem store: exit 0 e corpo vazio.
- Call sites: enter do build chama prefetch; fechamento do ship chama extract. Fail-soft. Sem hook de IDE. Espelho dos dois runtimes.
- Install: categoria foundation, seed com `seed: true`, re-install KEEP. O filho é dono depois do primeiro install.
- Sem agent novo. O mapa de escalação já cobre build e ship. Um “memory officer” ficaria acima de 60% de overlap com esses agents e com a CLI.
- Este loop evolui o canônico. O architect não rebinda `CLAUDE.md` para um produto-filho e não substitui o `.claude/` do framework por um harness verde.
- ADR 006 registra o kernel e os WON'T. Número 006 está livre; o último aceito é o 005.
- Working memory não vira arquivo. Procedural não vira path: a cheatsheet diz que humano promove bullet a skill ou KB.
- Commit dos arquivos de memória continua exigindo acordo humano.

Esboço que o grill já fixou:

```text
linha:
  ts, slug, funcionou, falhou, nao_repetir

bloco:
  ## {slug} — {data}
  - Funcionou
  - Falhou
  - Não repetir

prefetch --slug → blocos do slug + últimas 20 linhas do slug
extract → append(linha) + bloco
```

---

## Testing Decisions

Um bom teste olha o comportamento de fora: exit code, stdout, stderr e o conteúdo dos dois arquivos do store. Não afirma ordem interna de helpers.

Módulos cobertos: contrato carregável, append, extract, prefetch, corte de 2 MiB, store ausente.

Prior art: `tests/evidence_gate/` (cap e falha explícita de tamanho; aqui o tamanho corta a cauda e não falha) e `tests/fluxo_events/` (append JSONL, fail-soft, teto 2 MiB). O wiring segue o mesmo tipo de teste de texto já usado quando um agent passa a citar um comando.

Casos mínimos:

- Append grava uma linha com slug e os três campos.
- Extract acrescenta essa linha e um bloco cujo cabeçalho é o slug.
- Prefetch de outro slug não devolve esse bloco nem essa linha.
- Prefetch devolve no máximo 20 linhas do slug pedido.
- Store ausente: exit 0 e corpo vazio.
- Arquivo acima de 2 MiB: depois da escrita, o arquivo de trabalho fica dentro do teto e o processo sai 0.
- Markdown semântico não perde bloco por causa do corte do JSONL.

Fora do CI obrigatório: E2E de IDE e chamada real de modelo.

---

## Out of Scope

Embeddings, banco vetorial e protocolo de sync entre máquinas. LLM na CLI. Hook de IDE. Dev Loop. Arquivo de candidatos e geração de skill. Scanner de PII. Idempotência. Commit automático. Agent dedicado. Fusão com os outros kernels. Reescrita do `.claude/` canônico como se este fosse um projeto-filho. Working memory persistida.

---

## SI Considerations

Nível **a**. Sem `[AVISO_LGPD]` novo. Sem cofre de secrets. A CLI não lê vault e não chama rede.

Os bullets são texto livre versionado. O kernel não detecta CPF, email ou segredo. O agent não coloca PII neles. §1.3: o exit 0 do extract não prova ausência de PII. Não há scanner neste loop.

Permissões: escrita só nos dois arquivos do store, no repo local. Sem DDL, sem produção, sem credencial.

---

## Further Notes

- Git: branch `feat/memory-gate` em `4872207`. Fetch Azure falhou. O acordo de 2026-10-11 (branch local sem sync) permanece. Este PRD não trata o remoto como sincronizado. Working tree suja só com o slug `memory-gate`.
- Não há issue tracker declarado no `CLAUDE.md` deste framework. O PRD fica em `projetos/memory-gate/02-prd.md`, como os kernels anteriores. Não foi aberto issue no GitHub e não foi criado `PRD.md` na raiz do canônico.
- Judge deste PRD: **pulado (b)** em 2026-10-11 — sem `02b-judge.md`.
- O architect apresenta o Harness Plan e espera confirmação. Não gera subagente nem código do kernel nesta confirmação.

## Próximo passo

Harness Plan confirmado em `03-harness.md` (2026-10-11). Próximo: `/to-tasks`, depois `harness-build`.
