# Harness V3 — execução assinada

Fase 3. Alterações locais implementadas. Autonomia B. Classificação SI C. Destino declarado produção, operação permitida apenas em cópia local e diretórios de teste.

- 94 testes distintos aprovados nas três rodadas complementares finais. 91 no conjunto principal, dois testes de isolamento nativo executados fora do sandbox da sessão e um teste adicional de migração com manifesto V2.
- Nove casos do eval-gate aprovados. Ruff, mypy e verificação dos espelhos passaram.
- As execuções por tarefa repetem partes desse conjunto, sem aumentar o total.
- O diagnóstico deste canônico informa ausência de chaves públicas de responsáveis reais. Imagens e credenciais de provedores externos não foram provisionadas. O instalador permite informar os cadastros do filho.
- Pendentes a qualificação em clientes reais, a verificação dos ambientes Git e Linux e o aceite independente da entrega. Nenhuma publicação, commit ou acesso a produção.

[Provas e limites](03-harness.md) · [Plano aprovado](02-prd.md) · [Guia](../../../docs/harness-v3.md)
