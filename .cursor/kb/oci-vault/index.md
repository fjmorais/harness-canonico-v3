---
domain: oci-vault
description: OCI Vault no canônico — facade, map OCID, auth dual (config local vs Resource Principal), rotação de API key e troubleshooting de auth, decode e SI (nunca logar secret); alinhado a DE-E* sem live API
mcp_validated: null
confidence: null
---

# KB: OCI Vault

Base JIT para wiring de secrets no **Oracle Cloud Infrastructure Vault**.
Complementa a skill `cloud-secrets` e o pacote **E** (`DE-E001`–`E003`).
Checks do canônico são **filesystem only** — sem API live.

## Capability map

| Pergunta | Onde achar |
|---|---|
| Por que facade + map OCID? | [concepts/facade-and-ocid-map.md](concepts/facade-and-ocid-map.md) |
| Auth local vs cloud? | [concepts/auth-dual.md](concepts/auth-dual.md) |
| API key: quem autentica vs o que se lê? Trio user/fingerprint/PEM? | [concepts/api-key-signing.md](concepts/api-key-signing.md) |
| Rotacionar API key com vários usuários de SO (ex.: `airflow` + `hadoop`)? | [patterns/api-key-rotation-multi-os-user.md](patterns/api-key-rotation-multi-os-user.md) |
| 401 / 403 / `InvalidKeyFilePath` / manual OK e DAG falha? | [patterns/auth-troubleshooting.md](patterns/auth-troubleshooting.md) |
| Layout greenfield mínimo? | [patterns/greenfield-oci-min.md](patterns/greenfield-oci-min.md) |
| Cheatsheet? | [quick-reference.md](quick-reference.md) |

## Conformidade DE (ponte)

| Âncora | Relação |
|---|---|
| `DE-E001` | Facade `key_oci` / dual presente |
| `DE-E002` | Map só OCIDs/placeholders |
| `DE-E003` | Consumidores sem `oci.secrets` |
| `DE-A001` | Literais de secret no código — independente de E |

Fonte normativa: `data-engineering.yaml`. Este KB **não** duplica severidade.

## SI

- Nunca logar valor de secret / bundle decodificado.
- Versionar só OCID ou `<OCI_VAULT_SECRET_OCID>`.
- Chaves de API e PEM ficam fora do git (secret manager / env).

## Learning path

1. `concepts/facade-and-ocid-map.md`
2. `concepts/auth-dual.md`
3. `concepts/api-key-signing.md`
4. Pattern `greenfield-oci-min` + validate no example
5. Pattern `api-key-rotation-multi-os-user` (operação) e `auth-troubleshooting` (on-call)

## Quick Reference

Ver [quick-reference.md](quick-reference.md).

## Nota

`mcp_validated` / `confidence` = `null` até auditoria Context-7. Conteúdo alinhado aos
checks E e ao example `examples/keyvault-oci-min/`.
