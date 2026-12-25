---
name: pii-scan
description: Falha se o diff preparado para commit tiver CPF ou e-mail, mostrando arquivo, tipo e valor mascarado. Use quando for olhar o stage antes do commit, "pii-scan", "varre CPF no diff", "e-mail no git diff --cached". Não é git hook e não substitui o pre-commit de segredo.
---

# pii-scan

Olha só o diff preparado para commit. CPF ou e-mail falham. O valor cru não aparece. Diff vazio e legível passa. Se o git não devolve o diff, a skill sai 1 e não imprime conteúdo.

```bash
python -m config.agent_policies.pii_scan --repo . --profile .harness/policies/project_profile.yaml
```

O motor é `config.agent_policies.pii_scan`. A entrada é `git diff --cached`.

- CPF → arquivo, tipo `cpf`, máscara `***.***.***-**`
- E-mail → arquivo, tipo `email`, máscara `***@***`
- `pii_allow` no perfil isenta glob de caminho. Lista vazia não isenta `tests/`
- Telefone, nome, endereço, IP e segredo ficam fora. Segredo continua no `.githooks/pre-commit`
- Esta skill não é git hook
