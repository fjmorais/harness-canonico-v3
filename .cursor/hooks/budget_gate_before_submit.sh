#!/usr/bin/env bash
# Ask: o JSON permission=ask fica no stdout e o processo sai 0.
# Parar: exit 2, sem soma. Qualquer outra falha deixa o prompt passar.
python -m config.budget_gate.hook_entry prompt
code=$?
if [ "$code" -eq 2 ]; then
  exit 2
fi
exit 0
