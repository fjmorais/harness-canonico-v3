# Playbook — tronco só por pull request

Passo a passo para um humano. O agente não chama API de portal. Tag `prod-*` fica fora. Pipeline obrigatório e code owners ficam fora.

O mesmo resultado vale no Azure DevOps e no GitHub.

| Policy | Estado |
|---|---|
| Push direto em `main` e em `master` | Desligado |
| Entrada no tronco | Só por pull request |
| Aprovação | No mínimo 1 revisor humano, e o autor do pull request não conta |

## Azure DevOps

1. Abra o projeto → Repos → Branches → `main` (repita em `master` se o branch existir).
2. Branch policies → desligue o push direto.
3. Exija pull request para concluir a entrada no tronco.
4. Minimum number of reviewers = 1.
5. Marque a opção em que o autor do pull request não conta como revisor.
6. Não marque build validation nem code owners neste loop.

## GitHub

1. Settings → Branches → Add branch ruleset (ou classic protection) para `main`.
2. Repita para `master` se o branch existir.
3. Desligue o push direto.
4. Exija pull request antes do merge.
5. Required approvals = 1.
6. Marque a opção em que o autor não aprova o próprio pull request.
7. Não marque status checks obrigatórios nem code owners neste loop.

Este playbook não afirma que o remote deste repositório está protegido. Isso só vale depois que um humano confirmar as três policies no portal.
