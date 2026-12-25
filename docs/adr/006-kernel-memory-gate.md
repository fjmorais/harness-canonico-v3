# ADR 006 — Kernel memory-gate (memória episódica e semântica)

Supersedida em parte por ADR 013 — o hook Cursor `stop` pede o extract; `sessionEnd` só audita e não chama a CLI.
Supersedida em parte por ADR 017 — a lição fica pendente até aprovação, o mesmo run-id não duplica, e CPF ou e-mail conhecidos bloqueiam a gravação.

- **Status:** Aceita
- **Data:** 2026-10-11
- **Decisores:** mantenedores do Agent Harness Canônico
- **Contexto:** ship `memory-gate` (PRD `02-prd.md`, harness `03-harness.md`)

## Contexto

O build e o ship não tinham um lugar versionado para a lição da sessão. Aceite,
telemetria, deny de shell e scorecard já têm kernels próprios. A lição não pode
entrar nesses arquivos.

## Decisão

1. Um kernel só: `memory-gate` (`memory-gate.yaml` + `config/memory_gate/` + CLI
   `prefetch|append|extract`). Não fundir com evidence-gate, fluxo-events,
   agent-policies nem `metrics/entregas.jsonl`.
2. Store versionado: `.harness/memory/sessions.jsonl` e `.harness/memory/MEMORY.md`.
   `append` é a única escrita do JSONL. `extract` chama `append` e acrescenta o bloco.
3. JSONL com teto de 2 MiB, rotate keep-tail, aviso e exit 0. `MEMORY.md` não rotaciona.
4. `prefetch --slug` devolve os blocos daquele slug e no máximo 20 linhas JSONL
   daquele slug. Store ausente: corpo vazio, exit 0.
5. Call sites por instrução, fail-soft: enter do `harness-build` faz prefetch;
   fechamento do `harness-ship` faz extract. Sem hook de IDE. Espelho `.claude/` e
   `.cursor/`.
6. Install foundation com seed `seed: true` KEEP em `.harness/memory/`.
7. Sem agent “memory officer”. Sem LLM na CLI.

### WON'T deste PRD

- Embeddings, vector DB e serviço de sync entre máquinas
- LLM dentro da CLI
- Hook de IDE para o extract
- Dev Loop, `EXIT_COMPLETE` e `PROGRESS.md` neste kernel
- Arquivo de candidatos e skill/KB nascendo sozinho
- Scanner de PII
- Chave de idempotência
- Commit automático
- Agent “memory officer”
- Unificar com evidence-gate, fluxo-events, agent-policies ou entregas

## Consequências

- O agent redige os três bullets. A CLI só grava.
- Um segundo extract duplica a lição. Não há idempotência.
- Filhos herdam o seed pela foundation. Re-install não apaga a memória do filho.
- Honesty §1.3: exit 0 do extract não prova ausência de PII. O manifesto de memória
  é texto versionado e forjável como os outros artefatos locais.

## Impacto em SI/LGPD

SI **a**. Sem scanner. Sem cofre. A CLI não lê secret e não chama rede. O agent não
coloca PII nos bullets. O kernel não loga o texto da lição no aviso de rotação.
