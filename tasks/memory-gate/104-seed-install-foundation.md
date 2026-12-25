# Seed KEEP na foundation

**Status:** done  
**Blocked by:** tasks/memory-gate/99-contrato-yaml-loader.md

## What to build

O install do harness copia um seed vazio do store na foundation. No primeiro install os dois arquivos nascem. No re-install, se o destino já existe, a ação é KEEP e o conteúdo do filho permanece.

## Acceptance criteria

- [x] O primeiro install cria o store vazio a partir do seed — tested by: `tests/memory_gate/test_install_seed.py::test_first_install_copies_seed`
- [x] O re-install não sobrescreve store já existente — tested by: `tests/memory_gate/test_install_seed.py::test_reinstall_keeps_existing_store`
- [x] A entrada de install está na foundation — tested by: `tests/memory_gate/test_install_seed.py::test_stack_map_foundation_includes_memory_seed`

## Notes

Padrão `seed: true` KEEP, como policies, evidence-gate e fluxo-events. Sem skill nova.

Gate: verde na 1ª tentativa. Testes desta task: 3 passed.
Revisor: `aprovado`. Bloqueantes: 0. Ressalvas: 0.
Evidence: `check` ok (critérios `first-install`, `reinstall-keep`, `stack-map`).
`evidencias_ref`: `.claude/projetos/memory-gate/evidencias/tasks/104.yaml`
Commit: pendente de acordo humano. Não appendar `metrics/entregas.jsonl` sem SHA real.
