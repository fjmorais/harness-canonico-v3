---
domain: oci-vault
topic: api-key-signing
---

# API key signing — quem autentica vs o que se lê no vault

Quando um job lê um secret com o SDK Python (`oci.config.from_file` →
`SecretsClient.get_secret_bundle`), duas coisas diferentes estão em jogo. Confundi-las é a
origem da maioria dos diagnósticos errados depois de uma rotação de API key.

## As duas metades

| Metade | Onde fica | O que responde | Muda na rotação de API key? |
|---|---|---|---|
| **Autenticação (API signing)** | `~/.oci/config` + PEM do usuário de SO que executa o processo | **Quem** está chamando a API OCI | **Sim** |
| **Conteúdo do vault** | config do projeto (map de OCIDs dos secrets, ex.: `secrets_map.yaml`) | **Qual** secret ler | Em regra, **não** |

> Fonte: documentação OCI

Na rotação de API key muda só a primeira metade. O config do projeto com os OCIDs dos secrets
continua igual — não edite o map achando que o 401 vem dele.

## O trio que precisa ser coerente

O `~/.oci/config` (perfil `[DEFAULT]` ou o perfil usado) assina cada requisição com três
campos que precisam pertencer à **mesma** API key:

| Campo | O que é |
|---|---|
| `user` | OCID do usuário OCI dono da API key |
| `fingerprint` | Fingerprint da public key cadastrada nesse usuário |
| `key_file` | Path do PEM (private key) correspondente a essa public key |

> Fonte: documentação OCI

Se qualquer um dos três vier de outra key (ex.: PEM novo com fingerprint antigo), a
assinatura não confere e a API responde `401 NotAuthenticated`.

Modelo, só com placeholders:

```ini
[DEFAULT]
user=ocid1.user.oc1..<PLACEHOLDER>
fingerprint=xx:xx:xx:xx:xx:xx:xx:xx:xx:xx:xx:xx:xx:xx:xx:xx
tenancy=ocid1.tenancy.oc1..<PLACEHOLDER>
region=<region>
key_file=/home/<os_user>/.oci/<key>.pem
```

`key_file` com path absoluto e **sem comentário na mesma linha**: um `# ...` depois do path
é lido como parte do valor e o SDK falha com `InvalidKeyFilePath`.

> Fonte: observado em produção (2026-11-03)

## Cada usuário de SO tem o próprio `$HOME/.oci`

`oci.config.from_file()` sem argumentos lê `~/.oci/config`, ou seja,
`$HOME/.oci/config` **do usuário de SO que executa o processo**.

> Fonte: documentação OCI

Num mesmo host, jobs podem rodar sob usuários de SO diferentes — por exemplo, o usuário do
orquestrador (tasks da DAG) e o usuário de execução manual (scripts, testes). Cada um lê o
**seu** `$HOME/.oci/config` e o **seu** PEM. Atualizar um não atualiza o outro.

> Fonte: observado em produção (2026-11-03)

## Onde seguir

- Rotação passo a passo: [../patterns/api-key-rotation-multi-os-user.md](../patterns/api-key-rotation-multi-os-user.md)
- Sintoma → causa → ação: [../patterns/auth-troubleshooting.md](../patterns/auth-troubleshooting.md)
- Auth local vs Resource Principal: [auth-dual.md](auth-dual.md)

## SI

- PEM e `~/.oci/config` nunca no git; private key no cofre corporativo.
- Nunca imprimir nem logar o valor de um secret lido no teste.
