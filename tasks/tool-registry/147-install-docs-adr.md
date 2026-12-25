# Install, cheatsheet e ADR

**Status:** done  
**Blocked by:** tasks/tool-registry/146-ordem-unica-recusa.md

## What to build

O install da foundation passa a copiar o contrato deste kernel, sempre, sem seed e sem levar a suíte de testes. O arquivo de MCP que já sobe os dois servidores permanece como está. A cheatsheet de uma página diz que esse arquivo continua always-on e que a entrada do registry não sobe processo. O ADR registra dispatcher local, ortogonalidade e o que ficou de fora. O guia do canônico e o espelho passam a citar o kernel. O pacote não chama o freio de shell nem cliente de MCP, e o ADR do Context Builder segue dizendo que a lista de tools não bloqueia o IDE.

## Acceptance criteria

- [x] A foundation copia o contrato, sem seed e sem item novo da suíte de testes — tested by: `tests/tool_registry/test_install.py::test_foundation_copies_contract_without_seed`
- [x] O arquivo de MCP segue com os dois servidores já existentes — tested by: `tests/tool_registry/test_install.py::test_mcp_servers_unchanged`
- [x] O pacote não referencia o freio de shell nem cliente de MCP — tested by: `tests/tool_registry/test_install.py::test_package_does_not_call_policies_or_mcp`
- [x] O ADR do Context Builder segue dizendo que a lista de tools não bloqueia o IDE — tested by: `tests/tool_registry/test_docs.py::test_adr_007_list_does_not_block_ide`
- [x] A cheatsheet registra always-on e que a entrada não sobe processo — tested by: `tests/tool_registry/test_docs.py::test_cheatsheet_always_on_and_no_process`
- [x] O ADR 011 registra dispatcher local e os WON'T do loop — tested by: `tests/tool_registry/test_docs.py::test_adr_011_scope_and_wonts`
- [x] O guia do canônico e o espelho citam o kernel — tested by: `tests/tool_registry/test_docs.py::test_guides_mention_tool_registry`

## Notes

Decisões 6, 12 e 14–17. ADR 011 nasce nesta task. Sem agent tool officer, sem hook novo, sem seed. Espelho do guia na mesma sessão em que o guia for editado. Commit só com acordo humano.

Revisor: aprovado, sem bloqueantes e sem ressalvas. ADR 007 não foi editado. `AGENTS.md` foi regravado por `.claude/skills/sync-context/scripts/sync_agents_from_claude.py --apply`. Evidence check: verde (7 critérios: foundation, mcp-unchanged, no-policies-mcp, adr-007, cheatsheet, adr-011, guides). Commit pendente de acordo humano. Sem SHA. `metrics/entregas.jsonl` não foi appendado.
