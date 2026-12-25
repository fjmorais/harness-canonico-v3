# Reliability dev-session — Retrospectiva de Ship

Ship em: 2026-10-14

## Métricas de entrega (via /scorecard)

Fonte: `metrics/entregas.jsonl` issues 148–154 e `git log 7438805..HEAD`.
`gh` não está no PATH. O remote é Azure DevOps. Change-failure, lead time de issue e revisão de PR ficam **sem dado**.

| Métrica | Valor |
|---|---|
| Tasks entregues | 7 |
| Critérios de aceite atendidos | 100% (26/26) |
| Tentativas medianas até gate verde | 2 |
| Veredito do revisor: aprovado/ressalvas/bloqueado | 0/7/0 |
| Intervenções humanas | 0 |
| Taxa de autonomia | 100% (7/7) |

Média de tentativas até o gate verde: 2 (todas as linhas registram `tentativas_ate_verde: 2`).

Eval: 9/9 em cada issue. O campo repete a suíte; não é soma 63/63.

Custo (`custo_estimado`, sem moeda): issue 148 = 4 turns / 1139 minutes; issues 149–154 = 0/0. Soma dos pares presentes: 4 turns / 1139 minutes.

`run_id` nas linhas 148–154: sem dado.

Invariantes violados: o JSONL não tem esse campo. Sem dado.

Change-failure rate: sem dado (`gh` ausente; nenhuma reabertura registrada neste arquivo).

Lead time: sem dado (sem `createdAt`/`closedAt` do tracker).

Commits do loop, ambos em 2026-10-14: `a345c58` feat(reliability-dev-session): lembrar side effect do Dev Loop; `4d3e63b` chore(reliability-dev-session): registra entregas 148-154. Base `7438805`. Diff desse intervalo: 78 arquivos, 3802 inserções.

### Por issue

| # | Título | Aceite | Gate (tent.) | Revisor | Eval | Custo | Autônoma |
|---|---|---|---|---|---|---|---|
| 148 | Contrato, check ausente e pending | 3/3 | verde (2) | aprovado com ressalvas | 9/9 | 4 / 1139 | sim |
| 149 | Skip, ask, rerun e skip humano | 5/5 | verde (2) | aprovado com ressalvas | 9/9 | 0 / 0 | sim |
| 150 | Breaker de validação | 4/4 | verde (2) | aprovado com ressalvas | 9/9 | 0 / 0 | sim |
| 151 | Teto e falha de I/O | 4/4 | verde (2) | aprovado com ressalvas | 9/9 | 0 / 0 | sim |
| 152 | Lock de duas sessões | 2/2 | verde (2) | aprovado com ressalvas | 9/9 | 0 / 0 | sim |
| 153 | Wiring do executor e do Dev Loop | 3/3 | verde (2) | aprovado com ressalvas | 9/9 | 0 / 0 | sim |
| 154 | Install, cheatsheet e ADR | 5/5 | verde (2) | aprovado com ressalvas | 9/9 | 0 / 0 | sim |

Bloqueantes do revisor: 0 em todas. Ressalvas: 1 em todas (lock só em check + pending).

### Leitura para stakeholders

As sete tasks fecharam com aceite completo e evidence-gate revalidado no ship. O revisor não bloqueou; a ressalva única é a do desenho do lock, já escrita no ADR 012. O que falta medir é change-failure e lead time, porque não há `gh` neste clone Azure.

## O que funcionou bem

- O kernel ficou isolado: contrato `reliability-gate.yaml`, CLI sem rede e sem shell, ledger sem comando cru.
- Evidence-gate das tasks 148–154 revalidou com exit 0 no ship (3, 5, 4, 4, 2, 3 e 5 critérios).
- ADR 012, cheatsheet, install foundation e o espelho `.cursor` entraram no mesmo ciclo da implementação.
- O wiring do Dev Loop não fundiu este kernel com agent-policies nem com o `circuit_breaker` de progresso.

## O que melhorar

- As sete tasks precisaram de duas tentativas até o gate verde.
- A mesma ressalva (lock só em `check` + gravação de `pending`) foi copiada nas sete linhas de entrega. O desenho é um só; o registro parece sete achados.
- O custo estimado ficou quase todo na issue 148. As outras seis linhas estão 0/0, então o scorecard não vê o esforço delas.

## Armadilhas encontradas (para o próximo projeto)

- `git fetch` no sandbox devolveu HTTP 403 do proxy. Fora do sandbox, o Azure pediu senha e o fetch saiu 128. As refs locais de `origin/master` (`7438805`) mostraram a branch 0 atrás e 2 à frente. Isso não é “atrás do tronco”.
- `budget-gate.yaml` estava sujo (minutos da sessão e do slug) e é alheio a este loop. O ship não reverte, não faz stash e não commita esse arquivo.
- O lock do sistema operacional não cobre o shell. Quem retomar a task no meio de um efeito cai em `ask`, não num lock ainda segurado.

## ADRs desta implementação

- [ADR-012](../../../docs/adr/012-kernel-reliability-dev-session.md): um kernel `reliability-gate` para o side effect do Dev Loop, com ledger append-only, breaker de `/validar` e lock só no check com pending. Sem hook, sem officer e sem seed.

## Harness — o que aprendemos

- `check_context_drift.py --warn` disse “Contexto em sync”. Ele compara stack, serviços e env. Não lê o glossário.
- `CLAUDE.md` e `AGENTS.md` já descreviam o reliability-gate (task 154). O script de espelho confirmou `AGENTS.md` em sync. Esses dois arquivos não mudaram neste ship.
- Drift aplicado na mão: `CONTEXT.md` não listava o reliability-gate implementado. Também não listava budget-gate (ADR 009) nem tool-registry (ADR 011), já presentes no código. O glossário passou a nomear os três. Números do budget-gate são os do commit (`480` / `960`), não os do working tree sujo.
- Nota do script, fora do sync: 26 variáveis de ambiente detectadas e não citadas no `CLAUDE.md`; 2 commits desde a última alteração do `CLAUDE.md`.
- Nenhum invariante chegou perto de quebra que peça deny rule nova. A ressalva do lock já é WON'T de hook e está no ADR.
