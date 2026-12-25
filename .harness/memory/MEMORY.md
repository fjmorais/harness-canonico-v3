## memory-gate — 2026-10-11
- Funcionou: O kernel fechou com 24 criterios e evidence-gate verde nas oito tasks.
- Falhou: O scorecard so fechou depois do commit, porque entregas.jsonl exige o SHA.
- Não repetir: Nao arquivar o fluxo sem a linha de entrega resolvida a partir de metrics.

## context-engineering — 2026-10-11
- Funcionou: Evidence-gate 107-116 verde no ship e o drift de contexto veio limpo.
- Falhou: Scorecard nao ve 107-116: entregas.jsonl sem linha e sem SHA de commit.
- Não repetir: Nao emitir telemetria no slug visao-grafica nem na pasta solta context-builder.

## eval-gate — 2026-10-11
- Funcionou: Evidence-gate das tasks 117-125 passou no ship e o pino expect separou a prova do judge.
- Falhou: entregas.jsonl nao viu 117-125 porque nao houve commit nem SHA.
- Não repetir: Nao tratar o scorecard como se as issues do fluxo estivessem no JSONL sem commit.

## budget-gate — 2026-10-12
- Funcionou: Grill com teste nomeado antes do codigo e evidence check verde nas sete tasks.
- Falhou: Revisor bloqueou hook, call site do custo e install no meio do gate.
- Não repetir: Nao fechar entrega sem SHA e nao gravar evidencias_ref absoluto.

## governance-reforcada — 2026-10-12
- Funcionou: Evidence-gate das tasks 133 a 139 ficou verde e a severidade pr ficou coberta por teste.
- Falhou: As linhas de entrega so entraram no ship, e as tasks 136, 138 e 139 ficaram sem veredito de revisor anotado.
- Não repetir: Nao afirmar que o remote deste repositorio esta protegido e nao inventar run_id nem tentativa de gate.

## tool-registry — 2026-10-13
- Funcionou: Dispatcher local validou a chamada sem invocar a tool; evidence 140-147 revalidou; drift do contexto ficou limpo.
- Falhou: Ressalvas 144-146: o teto de argv nao cabe em subprocess e o OSError de arquivo existente virou diretorio no teste.
- Não repetir: Nao testar o teto de 2 MiB via argv de subprocess; nao commitar o ship sem acordo explicito.

## reliability-dev-session — 2026-10-14
- Funcionou: Kernel reliability-gate isolado, evidence 148-154 verde e ADR 012 no mesmo ciclo.
- Falhou: As sete tasks precisaram de duas tentativas ate o gate verde e o revisor repetiu a ressalva do lock so em check e pending.
- Não repetir: Nao commitar budget-gate.yaml alheio ao loop e nao tratar fetch 403 do Azure como branch atras do tronco.

## ide-kernel-hooks — 2026-10-14
- Funcionou: O gate de tools só nega com fase ativa gravada por render ou write. Sem .harness/context/active-phase o Cursor segue. O stop pede o extract e o sessionEnd só audita, sem inventar lição.
- Falhou: A ressalva do sketch foi lida como bug. A ADR 007 já dizia que a lista não bloqueia o IDE, e o Memory não tem lista de tools. O primeiro desenho misturou os dois.
- Não repetir: Não reabrir WON'T de ADR como gap de código sem pedido explícito de hook. Não chamar extract sem os três textos. Não deixar o gate fail-closed quando não há fase ativa.

## kb-oci-rotacao-api-key — 2026-11-04
- Funcionou: Ancorar a enfase do usuario (editar config em cada usuario de SO) em pytest antes do checklist; provar guardrail SI com valores sinteticos
- Falhou: Hook do context-builder nega Agent e Skill nas fases 0-3; revisor virou auto-revisao
- Não repetir: Nao depender de uv ou yaml sem checar a venv; stage sempre por path explicito com working tree suja

## kb-oci-rotacao-api-key — 2026-11-04
- Funcionou: Revisao independente da branch feat/kb-oci-rotacao-api-key saiu aprovado com ressalvas, sem bloqueante. Espelho .claude e .cursor identico, SI so com placeholder, 46 testes do KB e 10 de regressao verdes, mypy limpo.
- Falhou: ruff nao rodou porque uv e o modulo ruff faltam na venv. Notes das tasks 155-158 ainda dizem commit pendente depois do SHA. entregas.jsonl registra auto-revisao. A working tree mistura a feature OCI, o sketch e a limpeza de marcadores de conflito em sessions.jsonl.
- Não repetir: Nao contar auto-revisao como revisor independente. Nao misturar sketch, CSS e correcao de memory no commit da feature. Nao ancorar o teste de permissao so em 700 e 600 soltos no texto.
