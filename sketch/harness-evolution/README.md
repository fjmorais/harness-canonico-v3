# Evolução do Harness

**Estado em 2026-10-15:** orquestração, contexto, memória, ferramentas, avaliação e confiabilidade são anéis **fortes**. Governança está **parcial**. Custo continua **ausente** no quadro (kernel `budget-gate` shipado — ver Loop 4). O Loop 8 não começou.

Documento principal: [INVENTARIO-E-EVOLUCAO-HARNESS.md](INVENTARIO-E-EVOLUCAO-HARNESS.md)

- `plan.md` — quadro dos 8 anéis, no mesmo formato do diagnóstico anterior
- `passo-a-passo.md` — o que o humano faz hoje em cada anel
- `00-ideia-guias-evolucao.md` — escopo dos guias de leitura (brainstorm)

## Guias HTML (loops 1–7)

Leitura contínua no estilo bootcamp Dark Factory (`perfil: leitura-dark-factory`). Cada guia explica **por que a classificação era baixa**, **como subiu** (tabela antes/depois + trecho citado), **no disco** (paths + código) e **classificação hoje** com ressalva honesta.

| Guia | HTML |
|------|------|
| Índice | [html/00-indice-evolucao.html](html/00-indice-evolucao.html) |
| Loop 1 · Memória | [html/loop-01-memoria-gate.html](html/loop-01-memoria-gate.html) |
| Loop 2 · Contexto | [html/loop-02-context-builder.html](html/loop-02-context-builder.html) |
| Loop 3 · Avaliação | [html/loop-03-eval-gate.html](html/loop-03-eval-gate.html) |
| Loop 4 · Custo | [html/loop-04-custo-ausente.html](html/loop-04-custo-ausente.html) |
| Loop 5 · Governança | [html/loop-05-governanca-parcial.html](html/loop-05-governanca-parcial.html) |
| Loop 6 · Ferramentas | [html/loop-06-tool-registry.html](html/loop-06-tool-registry.html) |
| Loop 7 · Confiabilidade | [html/loop-07-reliability-gate.html](html/loop-07-reliability-gate.html) |

Roteiros-fonte: `roteiros/*.md`. Master class (ordem de trabalho + live): [../harness-master-class/html/01-orquestracao.html](../harness-master-class/html/01-orquestracao.html).

### Regenerar HTML

```bash
BUILD=".cursor/skills/make-slide-bootcamp-style/scripts/build.py"
for f in sketch/harness-evolution/roteiros/*.md; do
  base=$(basename "$f" .md)
  python3 "$BUILD" "$f" -o "sketch/harness-evolution/html/${base}.html" --check
done
```

Para reescrever roteiros a partir do gerador: `python3 sketch/harness-evolution/scripts/gen_loop_roteiros.py` (edite o script antes). **Atenção:** o gerador ainda não inclui a seção `:::secao subida` — após rodá-lo, reintroduza ou mescle manualmente a partir do git.

Fora de escopo permanente: Dark Factory, monitoramento 24/7, auto-healing operacional, PR automático de deploy. O próximo passo recomendado é o Loop 8, sem implementá-lo neste sketch.
