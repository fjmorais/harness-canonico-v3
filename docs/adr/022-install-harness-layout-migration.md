# ADR 022 — Install-harness: migração de layout no update

- **Status:** Aceita
- **Data:** 2026-10-22
- **Decisores:** mantenedores do Agent Harness Canônico

## Contexto

Installs antigos deixaram contratos YAML e guias na raiz (ou em `docs/` sem
`get-started/`). O layout atual concentra contratos em `config/contracts/` e guias em
`docs/get-started/`. O update copiava o layout novo mas **não realocava** legados
(documentado em `INSTALL-HARNESS-CLI.md`). No **ATUALIZACAO**, o menu de stacks (ADR 021)
já vale com TTY; faltava migração mecânica de paths.

## Decisão

1. Módulo `layout_migration.py` + catálogo versionado `layout_migrations/v1.json`.
2. Planejar migrações em modos `SEM_HARNESS` e `ATUALIZACAO` (não em `NOVO` greenfield).
3. Regras: mover se destino ausente; remover duplicata se origem == canônico e destino
   canônico; **CONFLICT** se destino customizado — interativo ou chaves `layout:` no
   JSON de decisões (`move_overwrite`, `keep_legacy`, `remove_source`).
4. Manifest ganha `layout_version` após movimentos aplicados.
5. Flag `--skip-layout-migrate` para CI/fixtures que precisam do layout legado.
6. Plano `--json` inclui `layout_migrations`; decisões estendidas `{ "artefacts": {}, "layout": {} }`
   ou prefixo `layout:<origem>`.

## Consequências

- Update interativo pode tocar só layout (sem artefatos novos no stack_map).
- `--yes` aplica `MOVE`/`REMOVE_DUP`; conflitos de layout viram `keep_legacy`.
- Novos paths legados exigem nova versão do catálogo (v2), não editar v1 in place.

## Impacto em SI/LGPD

Nenhum. Migração não loga conteúdo de arquivo; não move entradas `customized: true` no manifest.
