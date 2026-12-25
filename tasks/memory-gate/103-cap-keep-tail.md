# Teto do episódio com corte de cauda

**Status:** done  
**Blocked by:** tasks/memory-gate/100-cli-append-jsonl.md

## What to build

Quando o episódio passa de 2 MiB, a escrita corta as linhas mais antigas, deixa o arquivo de trabalho dentro do teto, avisa e sai 0. O Markdown semântico permanece inteiro.

## Acceptance criteria

- [x] Append acima do teto mantém a cauda e sai 0 — tested by: `tests/memory_gate/test_cap.py::test_append_over_cap_keeps_tail`
- [x] O corte do episódio não apaga bloco semântico — tested by: `tests/memory_gate/test_cap.py::test_cap_does_not_trim_semantic_file`

## Notes

Decisão 2. O histórico git antigo não é reescrito. Sem mutex nesta fatia.

Gate: verde na 1ª tentativa. Testes desta task: 2 passed.
Revisor: `aprovado com ressalvas`. Bloqueantes: 0. Ressalva: uma linha sozinha maior que o teto pode deixar JSON truncado em `rotate.py`. No teto de 2 MiB é borda; o prefetch descarta JSON inválido.
Evidence: `check` ok (critérios `keeps-tail`, `semantic-intact`).
`evidencias_ref`: `.claude/projetos/memory-gate/evidencias/tasks/103.yaml`
Commit: pendente de acordo humano. Não appendar `metrics/entregas.jsonl` sem SHA real.
