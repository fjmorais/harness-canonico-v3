# Architecture Decision Records

Registro de decisões arquiteturais significativas deste projeto.

Criadas via `/new-adr` (skill `.claude/skills/new-adr/`). ADRs são **imutáveis**: uma decisão
revista não é editada — ganha uma ADR nova que a substitui.

## Decisões

| # | Título | Status | Data |
|---|---|---|---|
| [001](001-sincronia-de-contexto-no-fechamento.md) | Sincronia de contexto no fechamento do fluxo | Aceita | 2026-08-05 |
| [002](002-pacote-e-keyvault-cloud-dual-install.md) | Pacote E keyvault-cloud + skill dual + install vault | Aceita | 2026-08-12 |
| [003](003-kernel-agent-policies-dual-runtime.md) | Kernel agent-policies dual-runtime (deny/ask + foundation) | Aceita | 2026-08-13 |
| [004](004-kernel-evidence-gate.md) | Kernel evidence-gate (collect/check + foundation) | Aceita | 2026-08-13 |
| [005](005-kernel-fluxo-events.md) | Kernel fluxo-events (telemetria live SDD) | Aceita | 2026-08-13 |
| [006](006-kernel-memory-gate.md) | Kernel memory-gate (memória episódica e semântica) | Aceita | 2026-10-11 |
| [007](007-kernel-context-builder.md) | Kernel context-builder (contexto por fase SDD) | Aceita | 2026-10-11 |
| [008](008-kernel-eval-gate.md) | Kernel eval-gate (eval offline + judge separado) | Aceita | 2026-10-11 |
| [009](009-kernel-budget-gate.md) | Kernel budget-gate (contador local) | Aceita | 2026-10-11 |
| [010](010-governance-reforcada.md) | Governance reforçada (severidade pr) | Aceita | 2026-10-12 |
| [011](011-kernel-tool-registry.md) | Kernel tool-registry (dispatcher local) | Aceita | 2026-10-13 |
| [012](012-kernel-reliability-dev-session.md) | Kernel reliability-gate (Dev Loop durável) | Aceita | 2026-10-14 |
| [013](013-hooks-ide-memory-context.md) | Hooks de IDE: gate de tools e pedido de extract | Aceita | 2026-10-14 |
| [014](014-eval-ship-ask.md) | Eval no ship: exit 1 do run pede humano | Aceita | 2026-10-14 |
| [016](016-context-sessao-handoff.md) | Context Builder: sessão, ferramentas da tarefa e handoff obrigatório | Aceita | 2026-10-14 |
| [017](017-memory-aprovacao.md) | Memory Gate: aprovação, run-id e bloqueio de dado pessoal | Aceita | 2026-10-14 |
| [018](018-eval-forte.md) | Eval Gate: prova fresca no fechamento e waiver completo | Aceita | 2026-10-15 |
| [019](019-reliability-pipeline-fluxo.md) | Reliability: pipeline e fluxo perguntam na volta | Aceita | 2026-10-15 |
| [020](020-tools-extras-sob-demanda.md) | Tools: extras só quando a fase pede | Aceita | 2026-10-15 |
| [021](021-install-harness-stack-picker.md) | Install-harness: escolha de stacks no terminal | Aceita | 2026-10-22 |
| [022](022-install-harness-layout-migration.md) | Install-harness: migração de layout no update | Aceita | 2026-10-22 |
