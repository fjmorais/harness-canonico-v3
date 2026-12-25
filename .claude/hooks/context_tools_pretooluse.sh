#!/usr/bin/env bash
# Claude PreToolUse → gate de tools do context-builder. Não substitui agent-policies.
set -euo pipefail
exec python -m config.context_builder.claude_pretooluse
