# Eval judge — budget-gate

- slug: `budget-gate`
- rubrica: `infra`
- veredito: `ressalvas`
- evidência: `git diff` da working tree (sem commit)
- escopo do diff: 36 arquivos rastreados, +544 / −12

Este parecer fica fora do pytest. Não altera o exit de `eval-gate run`. Não bloqueia o ship.

## Por que esta rubrica

O diff descreve um contador local de prompts (`budget-gate`), com estado em `.harness/budget/`, CLI `check|status` e install foundation. As asserções de `de` (`no_live_sdk_import`, `no_secret_literal`, `rule_id_in_norm`) não são o centro da entrega: não há import de SDK live, literal de secret nem `rule_id` de norma DE.

A rubrica `refactor` (`cli_verbs`, `yaml_public_keys`, `pytest_nodeids`, `surface_on_case: true`) pede a superfície do caso (verbos, chaves públicas do YAML e node ids). Esses artefatos não aparecem neste diff.

A rubrica `infra` é a mais próxima: espelho das duas árvores, entrada no `stack_map` e contrato de seed contra template.

## Asserções

### dual_tree_mirror — atende

Pares `.claude/` e `.cursor/` recebem o mesmo bloco de budget no enter (`write_active_slug`) em agents, skills e `/scorecard`. `harness-build` ganha `apply_custo_estimado` nos dois runtimes. `harness-ship` ganha `close_active_slice` e a remoção do ponteiro `active-slug` nos dois. `install_harness.py` ganha `_add_budget_claude_hooks` e `_with_budget_cursor_hooks` nos dois. `CLAUDE.md` e `AGENTS.md` ganham o mesmo invariante (sessão 15/90, slug 80/480, soft 0.8, fail open, delta sem moeda, sem seed de estado).

Os ganchos de IDE divergem de propósito, no formato de cada runtime:

- Claude: `SessionStart`, `SessionEnd`, `UserPromptSubmit` em `.claude/settings.json`
- Cursor: `sessionStart`, `sessionEnd`, `beforeSubmitPrompt` com `failClosed: false` em `.cursor/hooks.json`

`beforeShellExecution` permanece no `hooks.json`. O Python do install usa `failClosed: False`, que `json.dumps` emite como `false`.

### stack_map_entry — atende com ressalva

Os dois `stack_map.json` incluem a mesma entrada:

```yaml
path: budget-gate.yaml
kind: copy
```

A ressalva é de propagação. O delta do mapa só registra o YAML. Os scripts citados pelo install (`.claude/hooks/budget_gate_session_start.sh`, `budget_gate_session_end.sh`, `budget_gate_user_prompt.sh` e os equivalentes `.cursor/hooks/budget_gate_session_start.sh`, `budget_gate_session_end.sh`, `budget_gate_before_submit.sh`) não entram no `stack_map` neste diff. O `generate_content` grava os ponteiros nos hooks gerados e não lista a cópia desses scripts. Um install de projeto filho pode apontar o hook para um script que este delta não registra.

### seed_flag_matches_template — atende no que o diff mostra

O invariante e o gitignore declaram estado local sem seed: `.harness/budget/` fica fora do versionamento, e o texto de install diz “sem seed do estado”. O diff não adiciona template de seed nem `seed: true`. Flag ausente e template ausente ficam alinhados.

O arquivo `budget-gate.yaml` em si não está neste `git diff`, então a chave de seed dentro do contrato não foi lida aqui.

## Ressalvas

1. **Scripts de hook fora do `stack_map`.** O YAML entra no mapa; os seis scripts referenciados por `settings.json`, `hooks.json` e `install_harness.py` não. A cópia foundation fica incompleta neste delta.
2. **Status do slug em `tasks/README.md`.** A linha do índice marca `budget-gate` 126–132 como `not started`. A tabela da seção marca 126–131 como `done` e 132 como `not started`.
3. **ADR 009 só no índice.** `docs/adr/README.md` aponta para `009-kernel-budget-gate.md`. Esse arquivo não aparece no `git diff`.
4. **Espaçamento em `install_harness.py`.** Há uma linha em branco entre o fim de `generate_content` e `_with_budget_cursor_hooks`. Ruff costuma exigir duas (E302). O mesmo trecho está nos dois runtimes.

## O que o diff sustenta além da rubrica

- `.gitignore` cobre `.harness/budget/`.
- `fluxo-events.yaml` acrescenta `budget_warning` e `budget_exhausted`. `emit.py` aceita `ledger`, `metric`, `value` e `limit`. `render.py` ignora esses dois tipos ao derivar a fase ativa.
- O scorecard mostra `custo_estimado.turns` e `custo_estimado.minutes` quando o par existe, declara sem dado quando a linha antiga não traz o par, e não usa moeda.
- O wiring do slug pede o ponteiro em `active-slug` e dispensa a leitura do texto do prompt. Não há PII nem secret neste diff.

## Limite da evidência

`git diff` lista só arquivos já rastreados. Engine, testes, hooks, `budget-gate.yaml` e o corpo do ADR, se forem arquivos novos, ficam fora desta leitura. O veredito não inventa o conteúdo deles.

## Veredito

`ressalvas`
