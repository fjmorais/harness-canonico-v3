---
domain: oci-vault
topic: quick-reference
---

# OCI Vault — Quick Reference

Ponte: `data-engineering.yaml` (pacote **E**). Sem API live no CI.

### DE-E em uma linha (OCI)

| ID | O que o FS deve ter |
|---|---|
| **DE-E001** | `src/key_oci.py` (ou facade dual) |
| **DE-E002** | `config/secrets_map.yaml` com OCID/placeholder |
| **DE-E003** | Pipelines/jobs sem `from oci.secrets` |

### Marker

```yaml
profile: spark-yarn-airflow   # ou databricks-*
secret_store: oci
```

### Gate

```bash
python -m config.canonical_data_check validate examples/keyvault-oci-min
python -m config.canonical_data_check explain DE-E001
```

### Auth (resumo)

| Contexto | Preferência |
|---|---|
| Laptop / CI controlado | OCI config / env — chave fora do git |
| Runtime OCI | Resource Principal / Instance Principal |

### API key (rotação e troubleshooting)

| Pergunta | Resposta curta | Detalhe |
|---|---|---|
| O que muda na rotação? | Só `~/.oci/config` + PEM (quem autentica); OCIDs do projeto não | [concepts/api-key-signing.md](concepts/api-key-signing.md) |
| Quem precisa ser atualizado? | **Cada** usuário de SO que executa jobs (ex.: `airflow` **e** `hadoop`): `user` + `fingerprint` + `key_file` | [patterns/api-key-rotation-multi-os-user.md](patterns/api-key-rotation-multi-os-user.md) |
| Reiniciar Airflow/YARN? | Não reiniciar por padrão; só se mudar `OCI_CONFIG_FILE` no systemd | [patterns/api-key-rotation-multi-os-user.md](patterns/api-key-rotation-multi-os-user.md) |
| 401 / 403 / `InvalidKeyFilePath`? | Trio incoerente / IAM / `key_file` malformado | [patterns/auth-troubleshooting.md](patterns/auth-troubleshooting.md) |

### SI

Nunca logar secret. Placeholders only nos examples.
