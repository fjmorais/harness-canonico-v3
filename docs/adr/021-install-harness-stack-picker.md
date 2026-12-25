# ADR 021 — Install-harness: escolha de stacks no terminal

- **Status:** Aceita
- **Data:** 2026-10-22
- **Decisores:** mantenedores do Agent Harness Canônico

## Contexto

O `./install-harness` só perguntava se forçava **todas** as categorias. O motor já tinha
`--force-category` e `--force-all`, mas não havia menu, opt-out de stack detectada nem
whitelist explícita para CI.

## Decisão

1. Política única `enabled_categories` em `category_selection.py` (preset, whitelist, exclude, force).
2. Núcleo (`foundation`, `dev_workflow`, `git_hygiene`, `code_quality`) sempre entra; demais
   categorias são `ui.tier: optional` no `stack_map.json`, incluindo **`pipeline_dados`**.
3. Presets no TTY: padrão (detected), todas, só núcleo, personalizado.
4. Flags: `--category-preset`, `--categories`, `--exclude-category`; legado `--force-all` /
   `--force-category` preservados.
5. `--json` inclui `category_selection` com catálogo e `selected` por categoria.
6. `./install-harness` delega a seleção ao Python; não duplica menu no bash.

## Consequências

- Pipeline/dados deixa de ser obrigatório no install mínimo (`core_only`).
- Preset **detected** continua incluindo pipeline/dados por padrão (condition `always`).
- Testes de regressão DE que assumem `build_plan()` sem flags continuam válidos.

## Impacto em SI/LGPD

Nenhum. Sem PII no menu ou no JSON de seleção.
