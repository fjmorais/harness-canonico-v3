#!/usr/bin/env bash
# Fim da sessão fecha o trecho do slug. Falha do engine sai 0.
python -m config.budget_gate.hook_entry session-end || exit 0
