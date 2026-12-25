---
domain: oci-vault
topic: auth-troubleshooting
---

# Troubleshooting de autenticação OCI (API key)

Para quem vê um job ou task falhar ao ler secret do OCI Vault com `~/.oci/config` + PEM.
Diagnostique **autenticação antes de autorização**, e as duas antes de suspeitar do OCID do
secret no config do projeto.

## Matriz sintoma → causa → ação

| Sintoma | Causa provável | Ação |
|---|---|---|
| `401 NotAuthenticated` em `get_secret_bundle` | Trio incoerente: `user`, `fingerprint` e PEM não são da mesma API key; ou a key foi revogada / não está Active | Alinhar os três campos no `~/.oci/config` do usuário de SO que executa o job; conferir no console que a key está Active |
| **Manual OK, DAG falha** (401 só nas tasks) | Só o `$HOME/.oci` do usuário de execução manual foi atualizado; o do usuário do orquestrador ficou com o trio antigo | Repetir o passo por usuário de SO para o orquestrador (ex.: `airflow`) — ver [api-key-rotation-multi-os-user.md](api-key-rotation-multi-os-user.md) |
| `403` ou `404 NotAuthorizedOrNotFound` ao ler o bundle | Autenticou, mas falta policy IAM para o grupo do usuário OCI (a OCI pode responder 404 para não revelar se o recurso existe) | Policy `allow group <grupo> to read secret-bundles in compartment <compartimento>` |
| `InvalidKeyFilePath` | `key_file` relativo, apontando para o home de outro usuário, ou com comentário na mesma linha | Path absoluto do próprio usuário de SO, sozinho na linha |
| Permission denied ao ler `config` ou PEM | Dono ou modo errado | `chown -R <os_user>:<os_user>`; `.oci` 700; `config` e PEM 600 |
| `pyenv: cannot rehash` / avisos do profile no teste | Ruído do shell de login, não da OCI | Testar com `bash --noprofile --norc` e Python absoluto da venv |

> Fonte: documentação OCI — linhas 401, 403/404 e permissões.

As demais linhas ("Manual OK, DAG falha", `InvalidKeyFilePath` por comentário inline e ruído
de pyenv) vêm do incidente de referência.

> Fonte: observado em produção (2026-11-03) — linhas "Manual OK, DAG falha", `InvalidKeyFilePath` e pyenv.

### 401 vs 403

- **401** = a assinatura não confere → problema no `~/.oci/config` / PEM (quem autentica).
- **403 / 404 `NotAuthorizedOrNotFound`** = assinatura ok, sem permissão (ou OCID inexistente)
  → problema de IAM (o que o usuário pode ler); só então confira o OCID do secret.

Conserte o 401 primeiro: enquanto ele existir, a policy IAM nem chega a ser avaliada.

> Fonte: documentação OCI

## Anti-patterns de rotação

### Anti-pattern 1 — só um usuário de SO atualizado

Atualizar `config` + PEM só no usuário de execução manual (ex.: `hadoop`) e esquecer o usuário
do orquestrador (ex.: `airflow`). Sintoma: o teste manual passa e a DAG continua com 401.
Correção: o mesmo trio em **cada** usuário de SO que executa jobs.

> Fonte: observado em produção (2026-11-03)

### Anti-pattern 2 — PEM copiado sem editar user/fingerprint

Copiar o PEM novo para o `.oci` **sem editar** `user` e `fingerprint` no `config`. O PEM
novo é assinado com o fingerprint da key antiga → 401 mesmo no usuário que "foi atualizado".
Correção: editar os três campos juntos.

> Fonte: observado em produção (2026-11-03)

### Anti-pattern 3 — reiniciar o orquestrador como primeiro passo

Reiniciar Airflow/YARN/Spark não resolve um trio incoerente: cada task já relê o
`~/.oci/config`. Só reinicie se mudou `Environment=` / `OCI_CONFIG_FILE` na unit systemd.

> Fonte: observado em produção (2026-11-03)

## Ver também

- [../concepts/api-key-signing.md](../concepts/api-key-signing.md) — trio e `$HOME/.oci` por usuário de SO
- [api-key-rotation-multi-os-user.md](api-key-rotation-multi-os-user.md) — checklist e teste rápido
