# Playbook, docs e ADR

**Status:** done  
**Blocked by:** tasks/governance-reforcada/137-policy-block-run-id.md, tasks/governance-reforcada/138-install-seed-keep.md

## What to build

O loop fecha com o playbook dos dois portais, a regra de segurança e o espelho, o guia didático, a cheatsheet e o ADR. O playbook ensina a desligar push direto em `main` e `master`, a exigir pull request e a exigir um revisor humano que não seja o autor. Não há pipeline obrigatório, code owners, tag de produção nem chamada de API. A documentação nomeia freio local, playbook e remote aplicado, e não afirma que o remote deste repositório está protegido.

## Acceptance criteria

- [x] O playbook cobre os dois portais e as três policies, sem tag de produção e sem API — tested by: `tests/agent_policies/test_docs_governance.py::test_playbook_two_portals_three_policies`
- [x] A regra e o espelho nomeiam os três estados e não afirmam o remote deste repositório — tested by: `tests/agent_policies/test_docs_governance.py::test_seguranca_three_states_without_remote_claim`
- [x] O guia e a cheatsheet repetem os três estados — tested by: `tests/agent_policies/test_docs_governance.py::test_guide_and_cheatsheet_three_states`
- [x] O ADR 010 entra no índice e registra o que ficou de fora — tested by: `tests/agent_policies/test_docs_governance.py::test_adr_010_indexed_with_wonts`

## Notes

Decisões 1 e 12 do grill. ADR 010 é o próximo depois do 009. Sem tag `prod-*`. Sem agent policy officer. `AGENTS.md` sai do sync a partir do `CLAUDE.md` se o build editar o guia. Commit só com acordo humano.
