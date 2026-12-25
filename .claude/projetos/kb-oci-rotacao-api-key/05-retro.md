# KB OCI — rotação de API key multiusuário de SO — Retrospectiva de Ship

Ship em: 2026-11-04
Branch: `feat/kb-oci-rotacao-api-key` · commits `0e1d8c3` (entrega) e `07cfc94` (entregas/status)

## Métricas de entrega (via /scorecard — `metrics/entregas.jsonl`, issues 155–158)

| Métrica | Valor |
|---|---|
| Tasks entregues | 4 |
| Critérios de aceite atendidos | 100% (22/22 — +1 da revisão humana na 156) |
| Tentativas medianas até gate verde | 2 (1ª rodada: `ruff format` no teste novo) |
| Veredito do revisor: aprovado/ressalvas/bloqueado | 0/4/0 — auto-revisão no build **+ revisão independente** em sessão separada (aprovado com ressalvas, 0 bloqueantes) |
| Intervenções humanas no código | 0 |
| Taxa de autonomia | 100% (4/4) |
| Change-failure | 1 (156 — mudança pedida em revisão humana) |
| Eval-gate | 9/9; `ship-gate` → `proceed` |
| Evidence-gate | 4/4 `check` verde na revalidação do ship |
| Custo estimado (budget-gate) | 14 turnos / 106 min no trecho (atribuído à 1ª linha) |

## O que funcionou bem

- O grill transformou a ênfase do usuário ("não bastou gerar a key e editar um config; mudei o
  `.oci` do `airflow` e do `hadoop`") em âncora testável: a lição central fica antes de
  `## Checklist` e o pytest falha se ela for removida.
- O guardrail de SI foi provado com valores sintéticos (OCID, fingerprint e fatiamento de
  secret) antes de confiar nele.
- O runbook de origem tinha dados do produto (usernames OCI de pessoas, hostname, tenancy
  OCID, DAG, paths); nenhum chegou ao KB — varredura no diff limpa.
- O define acrescentou três itens que o runbook não trazia: smoke sem imprimir trecho do
  secret, rotação sem downtime (sobreposição de keys) e limpeza do PEM antigo.

## O que melhorar

- **Revisão independente não aconteceu.** O hook do context-builder nega `Agent` nas fases
  0–3, então `harness-define`, `revisor-codigo` e a skill `to-tasks` não puderam ser
  delegados; o fluxo foi seguido manualmente e o revisor virou auto-revisão.
- Afirmações marcadas como documentação OCI ("até 3 API keys por usuário", `403` vs
  `404 NotAuthorizedOrNotFound`) não foram validadas com Context-7 (`mcp_validated: null`).

## Armadilhas encontradas (para o próximo projeto)

- `uv` ausente na máquina: o `/validar` documentado (`uv run ...`) não roda; usar `.venv/bin`.
- `.venv` sem `PyYAML`: 6 erros de coleta na suíte global (memory_gate, tool_registry, loop3).
- 2 falhas pré-existentes fora do slug: `test_data_engineering_yaml_unchanged`
  (`data-engineering.yaml` fora do HEAD) e `test_stack_map_pipeline_dados_espelho_skill_prosa`
  (prosa do install-harness). Nenhuma toca arquivos deste slug.
- Working tree com 25+ mudanças não relacionadas: stage sempre por path explícito.

## ADRs desta implementação

- Nenhum — conteúdo de KB dentro de domínio existente, sem decisão arquitetural contestável
  (registrado no `02-prd.md` e no `03-harness.md`).

## Harness — o que aprendemos

- **Candidato a ajuste no context-builder:** o gate de tools por fase bloqueia os próprios
  subagents do SDD (`harness-define` na fase 0, `revisor-codigo` na fase 3) e a skill
  `to-tasks` na fase 2. Ou a lista das fases inclui `Agent`/`Skill` para esses alvos, ou os
  agents devem renderizar a fase antes de serem chamados. Hoje a DoD ("revisor aprovou")
  fica dependente de contornar o próprio harness.
- **Candidato a ajuste no `/validar`:** fallback para `.venv/bin` quando `uv` não existe, e
  `PyYAML` como dependência de dev declarada.
- Sem drift de contexto no `/sync-context`.

## Revisão independente (2026-11-04)

Sessão separada, `aprovado com ressalvas`, sem bloqueante. Ressalvas e destino:

| Ressalva | Ação |
|---|---|
| Teste de permissão ancorado em "700"/"600" soltos no texto | `test_rotacao_permissoes_por_usuario` ancora nos comandos (`install -d -m 700`, `chmod 600` em `config` e PEM, `chown <os_user>:<os_user>`); mutação provada; evidence 156 recoletada |
| Notes 155–158 com "commit pendente" | Atualizadas com `0e1d8c3` / `07cfc94` e o veredito independente |
| `entregas.jsonl` com auto-revisão | `revisor` revisto (156: 3 ressalvas, 7 critérios). O schema não distingue revisão independente de auto-revisão — a diferença fica nas notes e nesta retro |
| ruff ausente na `.venv` | Ambiente: usado o `ruff` do sistema; fica como armadilha |
| Working tree com escopos misturados | Commits só com paths do slug; sketch, CSS e `sessions.jsonl` fora |

Divergência achada: o formato lagging `change_failure` do `metrics/README.md` não tem `commit`,
mas `tests/fluxo_events/test_backfill_commits.py::test_other_issues_untouched` exige `commit` em
toda linha. A linha foi retirada e o change-failure ficou registrado aqui e na task 156 —
candidato a ajuste no README ou no teste.

## Pendências

- Follow-up no repo do produto (detalhes específicos), em sessão própria.
- Push e PR: só com acordo.
