# KB OCI — rotação de API key com múltiplos usuários de SO
Slug: kb-oci-rotacao-api-key
Iniciado em: 2026-11-04

## SI Assessment: Nível b (credenciais; só placeholders)

## Tipo: e — evolução do canônico (KB `oci-vault`)

## Git
- Branch: `feat/kb-oci-rotacao-api-key` (criada no brainstorm a partir de `master` @ `9999034`)
- Sync não verificado: `git fetch` sem credencial na sessão
- Working tree contém 25 mudanças não relacionadas herdadas do master — fora dos commits deste slug
- Tronco: nunca commitar SDD direto no master/main

## Fase atual: CONCLUÍDO — Projeto arquivado

## Checklist
- [x] 0. Ideia + SI assessment (2026-11-04)
- [x] 1. Grill concluído (2026-11-04) — `01-grill.md`; adversarial-judge não executado (escolha do usuário)
- [x] 2. PRD gerado (2026-11-04) — `02-prd.md`; judge pulado
- [x] 3. Harness montado (/harness-architect) (2026-11-04) — `03-harness.md`; sem agent/rule/ADR
- [x] 4. Tasks criadas (2026-11-04) — 155–158 em `tasks/kb-oci-rotacao-api-key/`; índice `04-tasks-index.md`
- [x] 5. Implementação concluída (2026-11-04) — 155–158 done; gate/evidence verdes; auto-revisão (revisor bloqueado pelo hook); commit `0e1d8c3`; entregas 155–158 gravadas
- [x] 6. Ship / retrospectiva (2026-11-04) — `05-retro.md`

## Acordos

| Decisão | Escolha |
|---|---|
| Escopo | híbrido — genérico no canônico; específico no repo do produto |
| Destino no canônico | estender KB `oci-vault` (+ espelho `.cursor/`) |
| Branch | `feat/kb-oci-rotacao-api-key` |
| Cofre | só OCI Vault (confirmado no grill) |
| Estrutura KB | 3 arquivos: `concepts/api-key-signing.md`, `patterns/api-key-rotation-multi-os-user.md`, `patterns/auth-troubleshooting.md` |
| Título PR sugerido | `feat(kb-oci-rotacao-api-key): rotação de API key OCI multiusuário no oci-vault` |

## Próximo passo

Revisão independente feita (aprovado com ressalvas; ajustes aplicados). Push/PR com acordo.

## Resultado final

KB `oci-vault` ganhou concept `api-key-signing` e patterns de rotação multiusuário de SO e de troubleshooting de auth, com a lição central (editar o `config` em cada usuário de SO — ex.: `hadoop` e `airflow`) testada por pytest; skill `cloud-secrets` e KB `airflow` apontam para o conteúdo. 4/4 tasks, 22/22 critérios, eval 9/9.
