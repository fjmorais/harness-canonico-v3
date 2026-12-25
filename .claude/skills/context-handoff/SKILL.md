---
name: context-handoff
description: Grava o handoff da fase SDD no slug com o comando write do context-builder. Use no exit de brainstorm, define, design, build e ship, quando for persistir decisões, pendências, arquivos e o próximo passo.
---

# Context handoff

No exit da fase, grave o handoff do slug. Esta skill cobre só o write.
O agent redige o texto. A CLI não chama modelo.

```bash
python -m config.context_builder write \
  --slug {slug} \
  --phase {fase} \
  --decisoes "..." \
  --pendencias "..." \
  --arquivos "..." \
  --proximo "..."
```

O arquivo fica em `.claude/projetos/{slug}/HANDOFF.md`.
Se a pasta `.cursor/projetos/` existir, a mesma chamada grava o espelho.

Quatro seções, todas com texto. Vazio ou só espaço recusa, sai 1 e não grava:

- Decisões tomadas (`--decisoes`)
- Pendências (`--pendencias`)
- Arquivos alterados (`--arquivos`)
- Próximo passo (`--proximo`)

Um segundo write substitui o arquivo. Sem teto de bytes.
Não use `|| true` neste comando.
