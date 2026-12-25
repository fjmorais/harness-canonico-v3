# 180 — Provar isolamento macOS e Linux com cenários negativos

Critério verificável do ciclo harness-v3-qualification. Usar somente dados sintéticos e registrar o resultado. Evidências simuladas não comprovam chamada real ou aceite humano.

## Resultado

Estado: PARCIAL

macOS (`native`) e contêiner Linux PASS: 1 CPU, 128 MiB, 32 processos, rede desligada, raiz somente leitura, remoção após timeout. Bubblewrap em Linux real continua BLOQUEADO. Rodada local de 2026-12-24, relatório `e3a0d8e7`.

## Pendência

Em aberto por decisão do responsável em 2026-12-22: P2 — Linux real com Bubblewrap. Ver `.claude/projetos/harness-v3-qualification/PENDENCIAS.md`.
