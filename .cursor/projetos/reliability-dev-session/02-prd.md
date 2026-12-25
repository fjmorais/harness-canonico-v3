# PRD — Reliability dev-session

Slug: `reliability-dev-session`  
Repo: Agent Harness Canônico (framework — não produto)  
Branch: `feat/reliability-dev-session`  
Base: `7438805`  
Data: 2026-10-13  
Tipo: **e** — evolução do harness canônico  
SI: **a** (dados abertos, sintéticos ou públicos)  
Fontes: `00-ideia.md`, `01-grill.md` (decisões 1–14 fechadas)

> Decisões do grill/define estão fechadas. Este PRD as materializa. Não reabre ledger, chave, exits, lock, teto, breaker nem install.

---

## Problem Statement

O Dev Loop grava o progresso ao fim de cada task e o resume pula o que já está marcado. Se a sessão cai depois que um shell destrutivo rodou e antes dessa marca, o retry não tem como saber que o efeito já aconteceu.

O sintoma é um PROGRESS desatualizado. O problema real é a ausência de um kernel local que lembre o side effect no meio da task, pare quando o efeito está incerto, e abra um circuit breaker depois de três falhas consecutivas de validação na mesma task.

---

## Solution

Um kernel `reliability-gate` no canônico, ortogonal ao agent-policies:

1. Contrato na raiz com a versão, o teto de 2097152 bytes e o limite de 3 falhas de validação.
2. Pacote e CLI com `check`, `record`, `status`, `skip`, `rerun` e `reset`.
3. Ledger append-only, uma linha por transição. A última linha de cada chave vale. O progresso da task continua no memory bridge que o Dev Loop já grava.
4. A chave junta o PROMPT, o hash da linha da task, o `pattern_id` do agent-policies e o hash do comando com espaço colapsado.
5. Só entra shell já classificado como `deny`, `pr` ou `ask`. O ledger não autoriza o comando. Quem bloqueia ou pede confirmação continua sendo o agent-policies.
6. `pending` é gravado quando o shell vai rodar. `committed` só depois do exit 0. Outro exit deixa `pending`. Se o policies impedir a execução, não nasce `pending`.
7. O chamador só executa o shell quando o exit é 0 e a ação é `run`. `skip` também sai 0 e não executa. `ask` sai 2 e o loop para, em `hitl` e em `afk`.
8. Lock exclusivo só em volta de `check` mais a gravação do `pending`. O shell fica fora do lock. A outra sessão espera e recebe `ask`.
9. Ledger ilegível, falha ao gravar `pending`, ou append que passaria do teto: exit 2 e o shell não roda. Sem rotação.
10. `rerun` acrescenta `cleared` (equivale a chave ausente). `skip` acrescenta `committed` sem rodar. `reset` fecha o breaker. O resume não escolhe nenhum dos três.
11. Install foundation copia o contrato. O pacote viaja na cópia de `config/`. Sem seed do ledger. Os testes ficam no canônico.
12. ADR 012 registra Dev Loop durável e checkpoint depois do side effect. Este PRD não cria o arquivo do ADR.

### Costura de teste (seam)

A costura externa é a CLI `python -m config.reliability_gate`. O teste olha exit code e o JSON do stdout, e lê o ledger só para ver que o comando cru não foi parar lá. O interior do hash e do lock fica fora da asserção de mensagem.

O Dev Loop é o chamador. O teste não abre o IDE. Dois processos da CLI cobrem a corrida. Um ledger temporário cobre o teto, o I/O e o resume.

Essa costura já foi fechada no grill. Este PRD não a reabre.

---

## Goals (MoSCoW)

**MUST:** o contrato; a CLI com os seis verbos; o ledger append-only e a chave composta; o fluxo `pending` / `committed` / `cleared`; o breaker de três falhas; o lock; o fail closed de I/O e de teto; o payload sem comando cru; o gitignore dos ledgers; o pytest no canônico; o install foundation sem seed; o update do guia do Dev Loop na fase de encerrar; a ortogonalidade com o agent-policies, sem hook novo.

**SHOULD:** nada além do MUST neste loop.

**COULD:** nada neste loop.

**WON'T:** a lista da seção Out of Scope.

---

## User Stories

1. Como operador do Dev Loop, quero um ledger de side effects além do progresso da task, para um crash no meio da task não apagar a memória do que já rodou.
2. Como operador, quero que leitura, dry-run e validação sejam recompute, para esses comandos não ocuparem o ledger.
3. Como operador, quero que só o shell classificado como `deny`, `pr` ou `ask` entre no ledger, para Edit, Write e o git da branch de trabalho continuarem fora.
4. Como operador, quero o agent-policies na frente do shell, para o ledger não virar um bypass do freio.
5. Como operador, quero `pending` gravado antes do shell e `committed` só no exit 0, para o resume distinguir efeito feito de efeito incerto.
6. Como operador, quero que um `pending` pare o loop e pergunte, para o resume não repetir o shell sozinho.
7. Como operador, quero que um `committed` seja pulado, para o retry não repetir o side effect.
8. Como operador, quero chave ausente tratada como shell que não começou, para a primeira passagem poder rodar.
9. Como operador, quero a mesma chave em `pending` e `committed`, para as duas fases falarem do mesmo efeito.
10. Como operador, quero a chave composta pelo PROMPT, pelo hash da linha da task, pelo `pattern_id` e pelo hash do comando normalizado, para outra task ou outro comando ser outro efeito.
11. Como operador, quero o ledger append-only em que a última linha vale, para um `committed` posterior vencer um `pending` anterior.
12. Como operador, quero três falhas consecutivas de validação na mesma task abrindo o breaker, para o loop parar onde hoje a regra é manual.
13. Como operador, quero o contador zerado quando essa task passa, para uma validação verde reabrir a task.
14. Como operador, quero que o resume não zere o breaker, para a parada sobreviver ao crash.
15. Como operador, quero `hitl` e `afk` parados em `ask`, para o modo autônomo não escolher `skip` nem `rerun`.
16. Como operador, quero `skip` marcando `committed` sem rodar, para eu encerrar um efeito incerto quando sei que ele já aconteceu.
17. Como operador, quero `rerun` acrescentando `cleared` sem truncar o arquivo, para a próxima passagem poder executar de novo, ainda sob o agent-policies.
18. Como operador, quero `reset` explícito para fechar o breaker, para essa ação não acontecer sozinha.
19. Como operador, quero o JSONL sem a linha de comando, sem secret e sem PII, para o checkpoint respeitar o SI nível a.
20. Como operador, quero o ledger fora do git, para o estado da sessão não entrar no histórico.
21. Como dev-loop-executor, quero a CLI `check`, `record`, `status`, `skip`, `rerun` e `reset`, para o exit e o JSON bastarem.
22. Como dev-loop-executor, quero exit 0 e `action: run` só quando a chave está ausente ou `cleared`, o breaker está fechado e o `pending` coube no teto, para esse ser o único sinal de executar.
23. Como dev-loop-executor, quero exit 0 e `action: skip` quando a última linha é `committed`, para eu não executar.
24. Como dev-loop-executor, quero exit 2 e `action: ask` com `reason` `pending`, `breaker`, `cap` ou `io`, para eu parar sem executar.
25. Como dev-loop-executor, quero gravar `pending` somente quando o shell vai rodar, para um bloqueio do policies antes da execução não deixar `pending` para trás.
26. Como dev-loop-executor, quero gravar `committed` só depois do exit 0, para falha do shell permanecer `pending`.
27. Como dev-loop-executor, quero o lock só em volta de `check` e da gravação do `pending`, para o shell não segurar a outra sessão.
28. Como dev-loop-executor, quero a segunda sessão esperando nesse lock e saindo com `ask` ao ver `pending`, para dois shells iguais não correrem juntos.
29. Como dev-loop-executor, quero fail closed quando o ledger não pode ser lido ou o `pending` não pode ser gravado, para a incerteza não virar execução.
30. Como dev-loop-executor, quero fail closed quando o append passaria de 2097152 bytes, para o histórico `committed` não ser apagado por rotação.
31. Como dev-loop-executor, quero stdout e stderr sem o texto do comando, para o hash ficar só dentro do processo.
32. Como mantenedor, quero o contrato `reliability-gate.yaml` com `version: 1`, `cap_bytes: 2097152` e `validar_failures: 3`, para esses números terem um dono.
33. Como mantenedor, quero o pacote ao lado dos outros kernels, para load, CLI e testes seguirem o mesmo desenho.
34. Como mantenedor, quero install foundation sem seed do ledger, para o estado de sessão nascer vazio no projeto filho.
35. Como mantenedor, quero os testes só no canônico, para o install não copiar `tests/`.
36. Como mantenedor, quero o guia do Dev Loop atualizado no encerramento, para o resume descrever ledger, breaker e a parada dos dois modos.
37. Como mantenedor, quero o ADR 012 com o escopo deste loop, para a decisão do kernel ficar registrada sem hook novo e sem fundir o agent-policies.
38. Como mantenedor, quero um `pattern_id` renomeado gerando chave nova, para o ledger não fingir que o pattern antigo ainda cobre o comando.

---

## Implementation Decisions

- O kernel novo é `reliability-gate`. O agent-policies permanece o freio de shell. Não há hook novo e um kernel não chama o outro para autorizar.
- A função pura do `check` é `estado(chave, breaker, io) → skip | ask | run`.
- Transições do ledger: `pending`, `committed`, `cleared`. A última linha vale. `cleared` se comporta como ausência. `committed` na última linha pula.
- O breaker é outra família de linha, por hash da linha da task. Três falhas consecutivas abrem. Uma passagem zera. `reset` fecha. O resume não zera.
- O nome do ledger acompanha o nome que o Dev Loop já usa no arquivo de progresso da mesma sessão.
- A fonte da verdade é o diretório de progresso do runtime Claude, inclusive quando o agent Cursor executa o loop. O gitignore cobre os dois caminhos para o caso de uma cópia aparecer.
- O lock é do sistema operacional e morre com o processo. Não existe timeout de aplicação em volta do shell.
- O contrato carrega o teto e o limite de falhas. O código não reutiliza o cap de outro kernel.
- O CLI não ecoa o comando. O JSON de parada cita só `action` e `reason`.
- O install é foundation, no `stack_map`, sem seed. O update do guia do Dev Loop e o ADR 012 são entregas do loop, o ADR ainda sem arquivo neste PRD.
- Módulos tocados: contrato do kernel, pacote da CLI, gitignore, guia do Dev Loop, instrução do executor para chamar a CLI, testes do canônico, install foundation, ADR 012.

## Testing Decisions

- Um bom teste olha o comportamento externo: exit, JSON e a ausência do comando cru no ledger. Não afirma ordem interna de funções.
- O módulo testado é a CLI do `reliability-gate`, com ledger em diretório temporário.
- Prior art: `tests/tool_registry/` para exit e JSON, `tests/evidence_gate/` para teto de arquivo e install, `tests/agent_policies/` para o freio que este kernel não substitui.
- Casos mínimos: `committed` → skip; `pending` → ask e o resume não resolve; ausente ou `cleared` → run; exit 0 grava `committed`; outro exit deixa `pending`; teto e I/O → ask sem shell; duas CLI simultâneas → uma `pending` e a outra `ask`; três falhas abrem o breaker e uma passagem zera; `reset` fecha; stdout sem o texto do comando; o contrato default traz 2097152 e 3.
- O teste de teto pode pré-preencher um ledger temporário até o limite. Não precisa gerar 2 MiB de linhas pequenas uma a uma se o arquivo já está no teto.
- O install é teste de texto e de foundation. Não copia `tests/`.

## Out of Scope

- Recovery de pipeline de dados.
- Recovery do fluxo SDD.
- Snapshot do workspace.
- Edit, Write e git da branch de trabalho dentro do ledger.
- Hook novo ou ledger dentro do hook do agent-policies.
- Comando cru, secret ou PII no ledger, no stdout ou no stderr.
- Rotação, expiração ou seed do ledger.
- Reinventar evidence-gate ou context-builder.
- Agent “reliability officer”.
- Rate limit e quota por usuário.
- Cofre de secrets, pipeline, Medallion e AI-DEV-KIT.

## SI Considerations

- Nível **a**. Sem `[AVISO_LGPD]` e sem rule de PII nova.
- O checkpoint guarda hashes, `pattern_id`, status e timestamps. Não guarda a linha de comando.
- O stdout de erro também não devolve o comando.
- A trilha é local e forjável. Exit 0 não prova ausência de PII. Não há scanner neste kernel.
- O agent-policies continua responsável por bloquear o shell destrutivo. Este kernel não amplia nem reduz esse freio.

## Further Notes

- O judge do grill foi recusado em 2026-10-13.
- O judge do PRD foi recusado em 2026-10-13. O harness-architect apresenta o plano antes de gerar arquivo.
- O remote deste repositório é Azure DevOps. Este PRD fica em `02-prd.md` do slug. Não foi aberto issue no GitHub.
- O ADR 012 ainda não existe. O próximo número livre no momento do brainstorm era 012.
- Working tree desta branch contém os artefatos do slug, ainda sem commit.
