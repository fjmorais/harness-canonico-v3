# Harness Canônico V3

## Ideia

> Eu quero que o meu canonivo fique o mais perto possível do converge+seamwise+task-spec.
>
> Para o processo saber de fato se é ambinete produtivo ou não, solicitar no gate de entrada essa informacao já no processo de intencao.

A V3 deve receber uma intenção, recomendar uma rota e expor a próxima decisão a uma pessoa ou a um executor externo. A base para uma fábrica de agentes entra nesta evolução. Raccoon, Hermes, OpenBot e outros executores devem poder consumir o mesmo contrato local. Evitar dependência dos motores de referência.

## Decisões da entrevista

1. Implementação nativa. A coordenação decide a próxima fase. O planejamento define responsabilidades e dependências. A autorização decide o que pode ser executado. O aceite é independente.
2. A pessoa escolhe autonomia assistida, supervisionada, autônoma ou adaptativa por iniciativa. Uma política do projeto pode restringir essa escolha.
3. Perguntar pelo ambiente e destino na intenção. Qualquer escrita ou exclusão produtiva exige autorização humana específica, inclusive em retomadas. Nunca inferir ambiente pela branch, pelo nome do agente ou pelo nível de SI.
4. Combinar C e D. Recomendar Vibe Coding, Dev Loop, SDD ou fluxo completo. Permitir escolha explícita e preservar as restrições em todas as rotas.
5. Decomposição completa por fronteiras (seams), responsáveis (swimlanes), entregas verificáveis (legs), grafo, revisão, detecção de conflitos e replanejamento controlado.
6. Aceite humano, por supervisor independente ou por painel, conforme política, risco e autonomia. Aceitar uma entrega não autoriza produção.
7. Instalação em projeto novo e existente via /install-harness, com preservação de estado. Claude Code, Cursor, Codex e GitHub Copilot.

## SI Assessment

Nível C. Pode haver dados pessoais ou sensíveis em entradas e evidências. Usar identificadores opacos e referências a artefatos sanitizados. Evitar dados pessoais em logs, telemetria e exemplos. Prever aviso de privacidade e regras de PII no filho.

## Tipo de projeto

E. Framework de engenharia de agentes. Python com biblioteca padrão e CLI local. Sem pipeline de produto.

## Git

Cópia sem metadados Git. Exceção expressa do responsável em 2026-12-22 para esta evolução, sem criar repositório, branch ou commit. Preservar o preflight dos projetos instalados.

## Referências

- data-make-ppts-personal/sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md
- sketch/harness-vs-converge-seamwise-task-spec/01-converge.md a 06-como-aproximar.md
- O pedido atual inclui a fábrica e substitui a exclusão do plano histórico.
