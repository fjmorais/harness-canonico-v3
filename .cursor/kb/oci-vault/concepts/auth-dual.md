---
domain: oci-vault
topic: auth-dual
---

# Auth dual — local vs Resource Principal

## Local / CI

- Usar config OCI ou variáveis de ambiente.
- **Nunca** versionar chave PEM ou passphrase.
- Facade lê config; consumidores não conhecem o mecanismo.

- API key: o trio `user` + `fingerprint` + PEM e o `$HOME/.oci` de cada usuário de SO estão em
  [api-key-signing.md](api-key-signing.md); rotação em
  [../patterns/api-key-rotation-multi-os-user.md](../patterns/api-key-rotation-multi-os-user.md);
  erros 401/403 em [../patterns/auth-troubleshooting.md](../patterns/auth-troubleshooting.md).

## Runtime cloud (OCI)

- Preferir **Resource Principal** (ou Instance Principal) no workload.
- Mesma assinatura de facade — só a construção do client muda.

## Regra

SDK OCI Vault **somente** dentro do facade. Fora = violação `DE-E003`.
