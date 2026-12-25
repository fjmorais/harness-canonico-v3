# Seed memory-gate (KEEP no re-install)

Destino no filho: `.harness/memory/`

## Arquivos

```text
.harness/memory/
├── sessions.jsonl   # episódio; única escrita via append
└── MEMORY.md        # blocos semânticos; não rotaciona
```

Contrato: `memory-gate.yaml` na raiz do filho.

## Linha JSONL

`ts` (ISO-8601), `slug`, `funcionou`, `falhou`, `nao_repetir`.

## Bloco

```markdown
## {slug} — {YYYY-MM-DD}
- Funcionou:
- Falhou:
- Não repetir:
```

## Invariantes

- `seed: true` → primeiro install COPY; re-install KEEP
- Teto 2 MiB só no JSONL (rotate keep-tail). `MEMORY.md` permanece
- Sem LLM na CLI. Sem scanner de PII
- Ortogonal a evidence-gate, fluxo-events, agent-policies e entregas
