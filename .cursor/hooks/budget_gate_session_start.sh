#!/usr/bin/env bash
# Sessão nova. Falha do engine não recusa o prompt.
python -m config.budget_gate.hook_entry session-start || exit 0
