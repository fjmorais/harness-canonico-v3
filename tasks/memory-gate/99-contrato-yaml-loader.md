# Contrato YAML e loader

**Status:** done  
**Blocked by:** none

## What to build

O canônico passa a ter um contrato versionado do memory-gate e um loader tipado que lê teto do episódio, limite do prefetch e os campos obrigatórios da lição. Contrato inválido falha de forma explícita. O pacote importa no mesmo padrão dos outros kernels. Esta fatia ainda não grava sessão nem Markdown.

## Acceptance criteria

- [x] O contrato carrega teto de 2 MiB e limite de 20 linhas no prefetch — tested by: `tests/memory_gate/test_contract.py::test_load_contract_limits`
- [x] Contrato inválido não vira estrutura vazia — tested by: `tests/memory_gate/test_contract.py::test_invalid_contract_fails`
- [x] O pacote é importável — tested by: `tests/memory_gate/test_contract.py::test_package_importable`

## Notes

Slug: `memory-gate`. Branch: `feat/memory-gate`. Fontes: `02-prd.md`, `03-harness.md`, decisões 1–8 do grill.
Naming: `memory-gate.yaml` na raiz e `config/memory_gate/`. Sem quarto subcomando além de `prefetch|append|extract`. Sem LLM.

Gate: verde na 1ª tentativa (`ruff` + `mypy` + `pytest -q tests/memory_gate`, 24 passed no pacote; esta task 3 passed).
Revisor: `aprovado` (subagent revisor-codigo, 2026-10-11). Bloqueantes: 0. Ressalvas: 0.
Evidence: `check` ok em `.claude/projetos/memory-gate/evidencias` (critérios `load-limits`, `invalid-fails`, `importable`). Espelho em `.cursor/projetos/memory-gate/evidencias/`.
`evidencias_ref`: `.claude/projetos/memory-gate/evidencias/tasks/99.yaml`
Commit: pendente de acordo humano. Não appendar `metrics/entregas.jsonl` sem SHA real.
