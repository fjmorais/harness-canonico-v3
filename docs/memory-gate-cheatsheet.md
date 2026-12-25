# memory-gate — cheatsheet (1 página)

Kernel de **memória** do fluxo SDD: episódio JSONL + bloco semântico Markdown.
Memória não é aceite, não é telemetria, não é deny de shell e não é scorecard.
Não unifica com evidence-gate, fluxo-events, agent-policies nem `metrics/entregas.jsonl`.

## CLI

```bash
python -m config.memory_gate prefetch --slug {slug}
python -m config.memory_gate append --slug {slug} \
  --funcionou "..." --falhou "..." --nao-repetir "..."
python -m config.memory_gate extract --slug {slug} --run-id {id} \
  --funcionou "..." --falhou "..." --nao-repetir "..."
python -m config.memory_gate aprovar --run-id {id}
python -m config.memory_gate dispensar --slug {slug} --run-id {id} --motivo "..."
python -m config.memory_gate pendencias
```

Sem LLM. O agent propõe. Uma pessoa aprova ou dispensa.

## Store

| Arquivo | Papel |
|---|---|
| `.harness/memory/sessions.jsonl` | episódio (`ts`, `slug`, `funcionou`, `falhou`, `nao_repetir`) |
| `.harness/memory/MEMORY.md` | bloco `## {slug} — {data}` + três bullets |

`append` escreve o JSONL sem status. `extract` propõe com `pending`.
`aprovar` reescreve `MEMORY.md` só com o que foi aprovado. O mesmo run-id não duplica.
`prefetch` ignora proposta pendente e dispensa. Linha antiga sem status continua visível.

## Leitura e teto

- `prefetch --slug`: blocos daquele slug + no máximo 20 linhas JSONL daquele slug.
- Store ausente ou ilegível: stdout vazio, aviso, exit 0.
- JSONL: teto 2 MiB, rotate keep-tail, aviso, exit 0.
- `MEMORY.md` não rotaciona.

## Quem chama

| Momento | Comando | Falha |
|---|---|---|
| enter do `harness-build` | `prefetch --slug {slug}` | `\|\| true` |
| fechamento do `harness-ship` | `extract` com os três bullets | `\|\| true` |
| `stop` do Cursor | pede o extract uma vez por `conversation_id` | não chama a CLI |
| `sessionEnd` do Cursor | audita em `pending.jsonl` se faltar carimbo | fail-open, sem lição |

O hook não inventa `--funcionou`, `--falhou` nem `--nao-repetir`. Sem Dev Loop. Sem agent novo.

## Install

Foundation, `seed: true`. Template `config/memory_gate/templates/memory/` →
`.harness/memory/`. Re-install = KEEP.

## Promoção

Skill ou KB só nasce por promoção humana. Um bullet de “não repetir” não vira
skill nem KB sozinho. O humano promove o texto na mão, fora deste kernel.

## SI

Nível **a**. O aviso de rotação não inclui o texto da lição. Exit 0 não prova
ausência de PII (§1.3). Sem scanner.
