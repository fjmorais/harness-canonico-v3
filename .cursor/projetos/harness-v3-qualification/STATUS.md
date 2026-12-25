# Harness V3 Qualification

## Fase atual: CONCLUÍDO COM BLOQUEIOS (ship em 2026-12-25)

> **Homologação incompleta.** Gate `BLOCKED`, `production_authorized: false`. Cinco pendências
> em aberto (P1 a P5), detalhadas em [PENDENCIAS.md](PENDENCIAS.md). Estado congelado da
> rodada em [qualificacao-2026-12-24.json](qualificacao-2026-12-24.json). Retrospectiva em
> [05-retro.md](05-retro.md). Para reabrir, siga a seção "Retomada" de PENDENCIAS.md.

- [x] 0. Ideia e SI assessment
- [x] 1. Requisitos (grill)
- [x] 2. PRD e harness
- [x] 3. Build: 12 tasks comprovadas localmente, 5 parciais, 1 bloqueada
- [x] 4. Ship / retrospectiva (2026-12-25), com bloqueios
- [ ] Homologação completa: depende de P1 a P5

SI C. Autonomia B. Sem autorização para produção.

Rodada local de 2026-12-24 (relatório `e3a0d8e7`): gate `BLOCKED`, `production_authorized: false`. As provas do Claude de 2026-12-22 venceram em 2026-12-23, então o Claude também aparece `BLOCKED` até a nova rodada do caderno (P5).

- **Comprovado localmente (12):** 177, 178, 179, 181, 182, 185, 188, 190, 191, 192, 193 e 194 (concluída com bloqueios). Git descartável, instalação nova, existente e V2, sandbox macOS e contêiner Linux com limites passaram.
- **Parcial (5):** 180 (Bubblewrap em Linux real), 183 (nenhum cliente configurado), 184 (só Claude, com provas vencidas; 2 de 10 chamadas usadas), 187 e 189 (dependem do auditor).
- **Bloqueado (1):** 186 (multiagente com serviços reais).
- **Testes:** 984 aprovados na suíte completa (inclui o caso de uso `textkit-01` dos guias de agentes e o executável `scripts/v3-agente`, entregue pelo install). A única falha restante é `test_silver_checklist_kb::test_data_engineering_yaml_unchanged`, que lê `git show HEAD` e não roda enquanto o repositório não tiver commit. Os hooks em `.githooks/` voltaram a ser executáveis e `tests/context_builder/test_contract.py` foi alinhado ao contrato atual, que inclui os nomes de tools do Cursor. Ruff, mypy e os 9 casos do eval-gate passaram.

## Pendências em aberto

Por decisão do responsável em 2026-12-22, ficam pendentes para validação posterior (detalhes e passos de retomada em [PENDENCIAS.md](PENDENCIAS.md)):

- **P1** serviço medidor com teto de custo para Codex, Copilot, Cursor e Hermes ([especificação](../../../docs/harness-v3-medidor.md)).
- **P2** Linux real com Bubblewrap.
- **P3** multiagente com serviços reais (depende de P1 e P2).
- **P4** auditor independente com chave própria.
- **P5** decisão sobre a nova rodada do caderno de provas (as provas do Claude venceram em 2026-12-23).

Liberação de escrita ou exclusão em produção continua sempre humana e externa.

[Tasks](../../../tasks/harness-v3-qualification/) · [Guia de homologação](../../../docs/harness-v3-qualification.md)
