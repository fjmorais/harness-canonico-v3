# Harness V3 Qualification — Retrospectiva de Ship

Ship em: 2026-12-25. Resultado: **CONCLUÍDO COM BLOQUEIOS**.

O ciclo entregou tudo o que podia ser provado nesta máquina. A homologação completa **não**
foi obtida: o gate termina `BLOCKED` e `production_authorized: false`. Os bloqueios estão em
[PENDENCIAS.md](PENDENCIAS.md) (P1 a P5) e na cópia versionada do relatório,
[qualificacao-2026-12-24.json](qualificacao-2026-12-24.json).

## Estado da homologação (relatório `e3a0d8e7`, rodada de 2026-12-24)

| Verificação | Estado | Pendência |
|---|---|---|
| git, native (macOS), linux_container, install | PASS | — |
| configuration (nenhum cliente configurado) | BLOCKED | P1 |
| Clientes Codex, Copilot, Cursor, Hermes | BLOCKED | P1 |
| Cliente Claude (provas de 2026-12-22 vencidas) | BLOCKED | P5 |
| linux_bwrap | BLOCKED | P2 |
| multi_agent | BLOCKED | P3 |
| production_controls, external_audit, parecer independente | BLOCKED | P4 |

## Métricas de entrega

| Métrica | Valor |
|---|---|
| Tasks do ciclo | 18 (177 a 194) |
| Comprovadas localmente | 12 (177, 178, 179, 181, 182, 185, 188, 190, 191, 192, 193, 194 com bloqueios) |
| Parciais | 5 (180, 183, 184, 187, 189) |
| Bloqueadas | 1 (186) |
| Suíte completa | 984 aprovados, 1 falha que depende de commit (`test_silver_checklist_kb`) |
| Eval no ship | `run` exit 0 · `ship-gate` `{"action":"proceed"}` |
| Drift de contexto | nenhum (`check_context_drift.py --warn`) |
| Chamadas reais a clientes | 2 de 10 (Claude, US$ 0,0003 informados) |
| Critérios de aceite, tentativas até gate verde, veredito do revisor, autonomia, lead time | sem dado |

Sem dado porque o ciclo não gravou linhas em `metrics/entregas.jsonl` nem manifestos do
evidence-gate, e o repositório ainda não tem commit (o `/scorecard` não tem git nem PR de onde
derivar). Isso é uma lacuna do próprio ciclo, registrada aqui em vez de preenchida com
número inventado.

## O que funcionou bem

- O coordenador da V3 separou de forma mecânica o que o agente assina (planner, worker) do
  que só a pessoa assina (confirm, accept, handoff). Um worker que tentou aceitar recebeu
  "ator não autorizado para a operação".
- O sandbox de prova (`sandbox-exec` no macOS, contêiner Linux com limites) rodou as provas
  das tarefas sem rede e com raiz somente leitura.
- O caso de uso `textkit-01` virou teste de ponta a ponta e trava o plano dos três guias de
  agentes (Orca, Grok Build, Hermes).
- O executável `scripts/v3-agente` resolveu a recusa de comandos do Grok Build sem
  interface: um comando só, sem `source` e sem variáveis nos argumentos, aprovável por regra.

## O que melhorar

- Registrar `metrics/entregas.jsonl` e o evidence-gate por task durante o ciclo, não no fim.
- Fazer o primeiro commit antes de rodar qualificação: o `revision` do relatório e um teste
  dependem de `HEAD`.
- Provas de clientes valem 24 horas, e o caderno não aceita segunda reserva. Rodar P1, P3 e
  as provas do Claude na mesma janela.

## Armadilhas encontradas (para o próximo ciclo)

- O relatório de qualificação fica em `.harness/factory/`, ignorado pelo Git. Sem uma cópia
  versionada, o repositório não mostra o estado. Por isso existe `qualificacao-2026-12-24.json`.
- Grok Build sem interface encerra a execução quando um comando precisa de aprovação, e não
  aprova por regra comandos depois de `source` nem argumentos com variáveis.
- O plano gratuito do Grok Build esgota a cota semanal no meio de uma execução com três
  agentes. A execução real do `textkit-01` parou depois da primeira entrega.
- O classificador do modo automático do Claude Code recusa delegar com permissões amplas a
  outro agente. Use regras de permissão estreitas.

## ADRs desta implementação

- [ADR 018](../../../docs/adr/018-eval-forte.md) — waiver do fechamento do eval-gate (motivo, responsável e
  referência). Nenhum ADR novo neste ciclo.

## Harness — o que aprendemos

- Falta um comando auditável para abrir nova rodada do caderno de provas (P5). Hoje a única
  saída seria apagar o caderno, o que o guia proíbe.
- Um ciclo de homologação precisa de evidência versionada: candidato a fazer o `export` da
  qualificação gravar um resumo fora de `.harness/factory/`.
- Nenhum invariante de segurança foi violado. Nenhuma chave de pessoa foi usada; as chaves
  sintéticas ficaram só em projetos descartáveis.

## Como validar depois

Siga a seção "Retomada" de [PENDENCIAS.md](PENDENCIAS.md). Depois de cada pendência:

```bash
python3 -m config.factory.qualification run --git --native --install --linux-image <digest>
python3 -m config.factory.qualification gate
```

Compare com `qualificacao-2026-12-24.json`. O ciclo só fecha sem bloqueios com o gate em
`AWAITING_HUMAN_RELEASE` e o parecer do auditor independente. A liberação de produção continua
humana e externa.
