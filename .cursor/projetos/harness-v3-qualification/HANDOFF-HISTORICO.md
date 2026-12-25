# Handoff — harness-v3-qualification

Fase: 0

## Decisões tomadas

Homologação local V3. Fluxo Mesh, SI C, B. Git sintético temporário autorizado.

## Pendências

Qualificação real e aceite independente.

## Arquivos alterados

00-ideia.md, 01-grill.md, 02-prd.md, 03-harness.md

## Próximo passo

Executar 177–194 com provas.

---

# Handoff — harness-v3-qualification

Fase: 1

## Decisões tomadas

Homologação local V3. Fluxo Mesh, SI C, B. Git sintético temporário autorizado.

## Pendências

Qualificação real e aceite independente.

## Arquivos alterados

00-ideia.md, 01-grill.md, 02-prd.md, 03-harness.md

## Próximo passo

Executar 177–194 com provas.

---

# Handoff — harness-v3-qualification

Fase: 2

## Decisões tomadas

Homologação local V3. Fluxo Mesh, SI C, B. Git sintético temporário autorizado.

## Pendências

Qualificação real e aceite independente.

## Arquivos alterados

00-ideia.md, 01-grill.md, 02-prd.md, 03-harness.md

## Próximo passo

Executar 177–194 com provas.

---

# Handoff — harness-v3-qualification

Fase: 3

## Decisões tomadas

Retomada após o fim dos tokens do Codex. Rodada local refeita sem chamadas a modelos (relatório cdbb8dc7). Inventário congelado e contagem de skills atualizados para incluir harness-v3; frase 'pacote completo' restaurada no install-harness.

## Pendências

Serviço com teto para quatro clientes; Bubblewrap em Linux real; multiagente real; auditor independente; liberação humana. Divergência pré-existente em tests/context_builder/test_contract.py; hooks sem bit de execução nesta cópia.

## Arquivos alterados

tasks/harness-v3-qualification/177-194; STATUS.md; .claude e .cursor skills/install-harness/SKILL.md; tests/data_engineering/test_freeze_stackmap_regressao.py; CLAUDE.md; AGENTS.md

## Próximo passo

Organização provisionar medidor, Linux com Bubblewrap e auditor; depois nova rodada e gate.

---

# Handoff — harness-v3-qualification

Fase: 3

## Decisões tomadas

Responsável decidiu deixar P1 (medidor), P2 (Linux com Bubblewrap), P3 (multiagente real) e P4 (auditor) pendentes para validação posterior. Criados docs/harness-v3-guia.md (guia completo, com Grok Build e Hermes) e docs/harness-v3-medidor.md (especificação do serviço medidor). Fluxo do modo C validado num projeto descartável. Relatório local 47832d51.

## Pendências

P1 a P4 conforme PENDENCIAS.md. P5: decidir como abrir nova rodada do caderno de provas, pois as provas do Claude vencem em 2026-12-23. Teste test_data_engineering_yaml_unchanged exige clone com Git.

## Arquivos alterados

docs/harness-v3-guia.md; docs/harness-v3-medidor.md; docs/harness-v3.md; docs/harness-v3-qualification.md; README.md; CLAUDE.md; AGENTS.md; docs/get-started/HARNESS-GUIDE.md; skills harness-v3 e install-harness (.claude e .cursor); PENDENCIAS.md; STATUS.md; tasks 180, 183, 184, 186, 187, 189

## Próximo passo

Quando houver recursos: resolver P5, depois P1 e P2, depois P3 e por último P4, seguindo PENDENCIAS.md.

---

# Handoff — harness-v3-qualification

Fase: 3

## Decisões tomadas

Adicionado guia da fábrica autônoma com o Orca (docs/harness-v3-orca.md) e funções scripts/v3-orca.sh (v3, v3_assinar, v3_entregar, v3_conferir), entregues pelo instalador e cobertas por tests/factory/test_orca_helpers.py em bash e zsh. Comandos do Orca vêm de orca.dev; Orca não instalado nesta máquina. Relatório local b1c1f42b.

## Pendências

P1 a P5 conforme PENDENCIAS.md. Validar o guia do Orca com o Orca instalado e a orquestração experimental ativa.

## Arquivos alterados

docs/harness-v3-orca.md; scripts/v3-orca.sh; tests/factory/test_orca_helpers.py; stack_map.json e install_harness.py (.claude e .cursor); skill harness-v3 (.claude e .cursor); docs/harness-v3-guia.md; docs/harness-v3.md; README.md; CLAUDE.md; AGENTS.md

## Próximo passo

Ensaiar a fábrica no Orca num projeto de teste e ajustar o guia ao que a versão instalada do Orca aceitar; depois seguir PENDENCIAS.md.

---

# Handoff — harness-v3-qualification

Fase: 3

## Decisões tomadas

Guias dedicados para Grok Build (condutor, planner, worker, worktrees com grok -w; sem executor em contêiner) e Hermes (condutor com approvals.mode manual e approvals.deny; executor em contêiner com proposal null). Seção 11.4 no guia do Orca para os dois como workers. Instalador entrega os dois guias em projetos com docs/ próprio. Relatório de qualificação refeito: 1e14fbc2 (BLOCKED esperado).

## Pendências

P1–P5 em PENDENCIAS.md. Validar os guias do Grok e do Hermes com sessões reais (nenhuma sessão com modelo foi aberta; Hermes não instalado). Ids de agente do Grok e do Hermes no Orca não confirmados.

## Arquivos alterados

docs/harness-v3-grok-build.md, docs/harness-v3-hermes.md, docs/harness-v3-orca.md, docs/harness-v3-guia.md, docs/harness-v3.md, README.md, CLAUDE.md, AGENTS.md, .claude|.cursor/skills/harness-v3/SKILL.md, .claude|.cursor/skills/install-harness/scripts/install_harness.py

## Próximo passo

Testar o guia do Grok numa pasta confiada (grok inspect deve listar AGENTS.md e hooks de .claude/) e o do Hermes após instalação.

---

# Handoff — harness-v3-qualification

Fase: 3

## Decisões tomadas

Guias do Orca, do Grok Build e do Hermes reescritos como guias de agentes independentes com o mesmo caso de uso textkit-01 (três tarefas, duas em paralelo em worktrees, uma dependente). Removida a seção de Grok/Hermes como workers do Orca (redundante). Grok: sessões grok --worktree por worker. Hermes: um perfil por agente, approvals manual + deny, worktree_sync false; executor em contêiner virou apêndice. Caso executado de ponta a ponta num projeto Git descartável e fixado em tests/factory/test_orca_helpers.py (fluxo + plano idêntico nos três guias). Rodada de qualificação 2026-12-24: relatório 3064f86c, Claude BLOCKED por provas vencidas (P5).

## Pendências

P1–P5 em PENDENCIAS.md. Comandos do Orca, sessões do Grok e do Hermes não executados com modelo; Hermes não instalado. Formato das regras .grok/config.toml e opções de perfil do Hermes vêm da documentação.

## Arquivos alterados

docs/harness-v3-orca.md, docs/harness-v3-grok-build.md, docs/harness-v3-hermes.md, docs/harness-v3-guia.md, tests/factory/test_orca_helpers.py, CLAUDE.md, AGENTS.md, tasks/harness-v3-qualification/*.md, STATUS.md, PENDENCIAS.md

## Próximo passo

Rodar o caso textkit-01 com uma das três ferramentas instalada e registrar o resultado no guia correspondente.

---

# Handoff — harness-v3-qualification

Fase: 3

## Decisões tomadas

textkit-01 rodado com o Grok Build 2.0.13 sem interface num projeto descartável: coordenador (Grok) escreveu requisitos, design, plano e briefs, registrou e enviou o plano; worker-1 (Grok, --worktree) entregou slug com prova verde (em review); worker-2 parou por cota semanal do plano Free (volta em 2026-12-28). Lições na seção 13.5 do guia do Grok: comando recusado encerra a execução headless; --allow não aprova comandos depois de source nem argumentos com variáveis; deny de Read bloqueia funções da V3; worktrees do Grok nascem com HEAD destacado.

## Pendências

Decidir se entra no canônico um executável scripts/v3-agente (chama as funções de v3-orca.sh como comando, para regras de permissão). Retomar palavras e leia-me depois de 2026-12-28. Projeto de teste em /private/tmp/claude-501/-Users-fabianomorais-workspace-agent-harness-canonico-v2/ded81408-8468-4b31-b906-2b64662d5a8e/scratchpad/grok-run (scratchpad, pode ser limpo) e worktrees em ~/.grok/worktrees/grok-run-textkit/.

## Arquivos alterados

docs/harness-v3-grok-build.md

## Próximo passo

Com cota: retomar worker-2 (palavras), revisar e aceitar slug e palavras, integrar e rodar leia-me.

---

# Handoff — harness-v3-qualification

Fase: 3

## Decisões tomadas

scripts/v3-agente entrou no canônico (aprovado pela pessoa): registrar, planejar, next, inspect, entregar e conferir sem source; recusa operações humanas, ator inválido e chave ausente (exit 2); entregue pelo install (stack_map nos dois runtimes). Os três guias de agentes (Orca, Grok Build, Hermes) usam o executável; o apêndice de contêiner do Hermes continua com v3_assinar. Rodada de qualificação refeita: relatório e3a0d8e7, gate BLOCKED, production_authorized false.

## Pendências

P1-P5 em PENDENCIAS.md. Claude BLOCKED até nova rodada do caderno (P5). Retomar a execução do textkit-01 no Grok Build depois de 2026-12-28 (cota semanal): worker-2 palavras, revisão e aceite, integração, leia-me. Repositório git sem commit: scripts/v3-agente e as edições desta sessão estão fora do stage. Ruff acusa EXE001 antigo em scripts/sync_runtime_mirrors.py.

## Arquivos alterados

scripts/v3-agente, scripts/v3-orca.sh, tests/factory/test_orca_helpers.py, .claude/skills/install-harness/scripts/stack_map.json, .cursor/skills/install-harness/scripts/stack_map.json, docs/harness-v3-orca.md, docs/harness-v3-grok-build.md, docs/harness-v3-hermes.md, .claude/skills/harness-v3/SKILL.md, .cursor/skills/harness-v3/SKILL.md, CLAUDE.md, AGENTS.md

## Próximo passo

A pessoa revisa e põe no stage os arquivos novos e alterados; depois rodar P5 e retomar o textkit-01 no Grok Build após 2026-12-28.

---

# Handoff — harness-v3-qualification

Fase: 4

## Decisões tomadas

Ciclo fechado como CONCLUÍDO COM BLOQUEIOS em 2026-12-25 por decisão da pessoa. Gate BLOCKED, production_authorized false, relatório e3a0d8e7. Estado congelado em qualificacao-2026-12-24.json (cópia do relatório ignorado pelo Git). Avisos no README, em docs/harness-v3-qualification.md e no CLAUDE.md.

## Pendências

P1 medidor e quatro clientes; P2 Linux com Bubblewrap; P3 multiagente real; P4 auditor independente; P5 nova rodada do caderno. Fora da homologação: primeiro commit, métricas e evidências do ciclo, execução do textkit-01 no Grok Build após 2026-12-28, EXE001 em scripts/sync_runtime_mirrors.py.

## Arquivos alterados

.claude/projetos/harness-v3-qualification/{STATUS.md,PENDENCIAS.md,05-retro.md,qualificacao-2026-12-24.json} (espelhos em .cursor), README.md, docs/harness-v3-qualification.md, CLAUDE.md, AGENTS.md

## Próximo passo

Validar em outro momento pela seção Retomada de PENDENCIAS.md: P5 primeiro, depois P1 e P2, P3, P4; rodar qualification run e gate; comparar com qualificacao-2026-12-24.json.
