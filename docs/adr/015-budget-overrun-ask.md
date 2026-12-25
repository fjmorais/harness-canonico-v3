# ADR 015 — Estouro do budget-gate pergunta ao humano

- **Status:** Aceita
- **Data:** 2026-10-14
- **Decisores:** mantenedores do Agent Harness Canônico
- **Contexto:** estouro de turns ou minutos no hook do `budget-gate`

## Contexto

A ADR 009 aceitou o contador local e a recusa do prompt seguinte quando a
sessão ou o slug chega ao teto. Essa recusa era silenciosa: o hook saía 2 e
o prompt não passava. O humano não escolhia entre deixar este prompt seguir
uma vez ou parar.

O restante da ADR 009 continua aceito. Os tetos seguem os de
`budget-gate.yaml`. Não há moeda. Fail open permanece. Esta ADR cobre só a
pergunta no estouro.

## Decisão

1. Abaixo do teto de turns ou de minutos, o prompt segue, o hook soma e sai 0.
2. No teto ou acima, sem carimbo, o hook não soma. A ação é `ask`. O stdout
   é um JSON `permission: ask` com `user_message` e `agent_message`, e o
   processo sai 0 para o Cursor mostrar a pergunta. As duas opções são
   seguir uma vez ou parar.
3. Parar recusa este prompt, sai 2 e não soma. O ledger não é zerado.
4. Seguir uma vez grava `.harness/budget/allow-once` com a CLI
   `python -m config.budget_gate allow-once`. O arquivo só tem `granted_at`.
   A próxima decisão no teto consome o carimbo, soma uma vez e não altera
   `max_turns` nem `max_minutes`. O estouro seguinte, sem carimbo, volta a
   perguntar. Um segundo `allow-once` substitui o carimbo.
5. Falha de leitura ou comando desconhecido deixa o prompt passar e não soma.

### Alternativas

- Recusar em silêncio no teto. Rejeitada: o humano não vê a escolha.
- Aumentar o teto ao seguir. Rejeitada: o teto do YAML permanece.
- Zerar o ledger ao parar. Rejeitada: parar só recusa este prompt.

### WON'T

- Moeda
- `Makefile`
- Agent novo para a pergunta
- Texto de prompt no carimbo ou no ledger

## Consequências

- A frase da ADR 009 que recusa o prompt seguinte vale só na opção parar.
- Seguir não muda o contrato. A passagem é uma, e a próxima pergunta de novo.
- O estado do carimbo fica gitignored com `.harness/budget/`.

## Impacto em SI/LGPD

SI **b**. O hook não grava o texto do prompt. O carimbo não tem PII: só
`granted_at`. Sem cofre e sem rede. Honesty §1.3: o carimbo e o ledger são
locais e forjáveis. Parar não impede merge.
