# Install e seed KEEP

**Status:** done  
**Blocked by:** tasks/governance-reforcada/135-generate-lista-estatica.md, tasks/governance-reforcada/136-skill-pii-scan.md

## What to build

Uma instalação nova nasce com o perfil que declara a marca de produção, o sufixo de catálogo e a lista de exceção de PII vazia. Um re-install não apaga um perfil que o filho já editou. A skill de PII propagada aparece nos dois runtimes do filho. O núcleo das famílias novas continua ligado sem precisar ser listado como extra.

## Acceptance criteria

- [x] O template novo traz marca, sufixo e lista de exceção vazia — tested by: `tests/agent_policies/test_install_governance.py::test_fresh_profile_has_three_keys`
- [x] Re-install preserva o perfil editado pelo filho — tested by: `tests/agent_policies/test_install_governance.py::test_reinstall_keeps_profile`
- [x] A skill chega nos dois runtimes do filho — tested by: `tests/agent_policies/test_install_governance.py::test_install_copies_pii_scan_both_runtimes`

## Notes

Decisão 11 do grill. `seed: true` permanece KEEP. Não reabrir a semântica da marca, coberta pela 134. Commit só com acordo humano.
