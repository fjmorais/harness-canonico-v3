# Pendências da homologação V3

Registradas em 2026-12-22 por decisão do responsável. Ficam em aberto para validação
posterior. Nenhuma delas impede o uso local da V3. Todas impedem a homologação completa:
o gate continua `BLOCKED` e `production_authorized` continua `false`.

**Ciclo fechado com bloqueios em 2026-12-25** ([retrospectiva](05-retro.md)). Estado congelado
da última rodada em [qualificacao-2026-12-24.json](qualificacao-2026-12-24.json) (relatório
`e3a0d8e7`). Marque cada item abaixo só depois da prova registrada.

- [ ] P1 — serviço medidor e os quatro clientes com `PASS`, `configuration: PASS`
- [ ] P2 — `linux_bwrap: PASS` em Linux real
- [ ] P3 — `multi_agent` comprovado pelo auditor
- [ ] P4 — `production_controls`, `external_audit` e parecer independente assinado
- [ ] P5 — nova rodada do caderno decidida e provas do Claude refeitas

| # | Pendência | Tasks | Bloqueia | Depende de |
|---|---|---|---|---|
| P1 | Serviço medidor com teto de custo para Codex, Copilot, Cursor e Hermes | 183, 184 | Provas dos quatro clientes e `configuration` | Contas dos provedores, imagens fixadas, rede `harness-v3-egress`, chave `meter` |
| P2 | Linux real com Bubblewrap, fora do Docker | 180 | `linux_bwrap` | Uma máquina Linux com `bwrap` |
| P3 | Cenário multiagente com serviços reais | 186 | `multi_agent` | P1 e P2, mais teto de gasto aprovado |
| P4 | Auditor independente com chave própria | 187, 189 | `production_controls`, `external_audit` e o parecer assinado | Pessoa sem participação na implementação |
| P5 | Nova rodada do caderno de provas de clientes | 184 | Reprovar clientes após o vencimento | Decisão do responsável |

## P1. Serviço medidor

- **Situação:** o lado do harness está pronto (`config/factory/metered.py`, teste
  `test_metered_receipt`). Falta o serviço externo.
- **Como resolver:** seguir [docs/harness-v3-medidor.md](../../../docs/harness-v3-medidor.md).
- **Fechamento:** os quatro clientes com `PASS` em
  `python3 -m config.factory.qualification run` e `configuration: PASS`.
- **Atenção:** restam 8 das 10 tentativas do caderno, exatamente uma por cenário para cada
  cliente. Ensaie o serviço antes num projeto descartável.

## P2. Linux com Bubblewrap

- **Situação:** macOS (`sandbox-exec`) e contêiner Linux passaram. O sandbox nativo de um
  Linux real não foi exercitado.
- **Como resolver:** instalar o harness numa máquina Linux com `bwrap` e rodar
  `python3 -m config.factory.qualification run --native`. No Linux, esse resultado
  preenche também `linux_bwrap`.
- **Fechamento:** `linux_bwrap: PASS` no relatório e comprovação registrada pelo auditor (P4).

## P3. Multiagente com serviços reais

- **Situação:** concorrência, limites e disjuntor estão provados com processos simulados
  (`test_concurrency`, `test_capacity`, `test_circuit_stop_budget`).
- **Como resolver:** depois de P1 e P2, executar uma iniciativa com tarefas paralelas em
  clientes reais dentro do teto aprovado.
- **Fechamento:** comprovação `multi_agent` registrada pelo auditor (P4).

## P4. Auditor independente

- **Situação:** o fluxo de parecer está testado com chave temporária
  (`test_independent_gate_synthetic`). Não há auditor real cadastrado.
- **Como resolver:** cadastrar o ator com papel `auditor` e seguir a seção "Obter o parecer
  independente" de [docs/harness-v3-qualification.md](../../../docs/harness-v3-qualification.md).
- **Fechamento:** `review` assinado e `gate` com resultado `AWAITING_HUMAN_RELEASE`.

## P5. Nova rodada do caderno de provas

- **Situação:** as provas de clientes valem 24 horas. As duas provas do Claude feitas em
  2026-12-22 venceram em 2026-12-23 (na rodada de 2026-12-24 o Claude já aparece `BLOCKED`), e o caderno não aceita uma segunda reserva para o mesmo
  cliente e cenário. O código atual não tem comando para abrir uma rodada nova, e o guia
  pede para não apagar o caderno.
- **Decisão necessária:** como abrir a próxima rodada (por exemplo, arquivar o caderno atual
  fora do projeto com registro da decisão, ou evoluir a CLI com um comando de nova rodada
  auditável).
- **Recomendação:** executar P1, P3 e as provas do Claude na mesma janela de 24 horas.

## Outros itens em aberto (não bloqueiam a homologação)

- [ ] **Primeiro commit do repositório.** O `main` não tem commit. Até lá, o `revision` do
  relatório não aponta para um commit e `test_silver_checklist_kb::test_data_engineering_yaml_unchanged`
  falha porque lê `git show HEAD`. `scripts/v3-agente` está fora do Git.
- [ ] **Métricas e evidências do ciclo.** Não há linhas deste slug em `metrics/entregas.jsonl`
  nem manifestos do evidence-gate. O scorecard do ship ficou "sem dado".
- [ ] **Execução real do `textkit-01` no Grok Build.** Parou por cota semanal do plano gratuito
  depois da entrega do worker-1 (`slug`). Retomar depois de 2026-12-28: worker-2 (`palavras`),
  revisão e aceite humanos, integração e `leia-me`. Worktrees em
  `~/.grok/worktrees/grok-run-textkit/`.
- [ ] **Lint antigo.** `scripts/sync_runtime_mirrors.py` tem shebang sem bit de execução
  (ruff `EXE001`).

## Retomada

1. Ler este arquivo, `STATUS.md` e `HANDOFF.md` do slug.
2. Resolver P5 antes de qualquer nova chamada a clientes.
3. Resolver P1 e P2 (independentes), depois P3, e por último P4.
4. Rodar `python3 -m config.factory.qualification run` com as opções aplicáveis e `gate`.
