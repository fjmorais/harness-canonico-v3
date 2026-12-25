---
domain: oci-vault
topic: api-key-rotation-multi-os-user
---

# Rotação de API key OCI com múltiplos usuários de SO

Para quem troca a API key usada por jobs (PySpark, tasks de DAG) que leem secrets do OCI
Vault com `~/.oci/config` + PEM, num host onde **mais de um usuário de SO** executa esses jobs.

## Lição central — leia antes do checklist

> **Gerar o par de chaves novo, salvar o PEM no `.oci/` e editar o `config` de um usuário de
> SO não resolve.** Cada usuário de SO que executa jobs lê o **próprio**
> `$HOME/.oci/config`. É preciso editar o `config` — `user`, `fingerprint` **e** `key_file`
> da mesma API key — em **cada usuário de SO**. Enquanto um deles ficar com o trio antigo,
> os jobs desse usuário continuam com `401 NotAuthenticated`.

No incidente de referência, no **nó de borda (edge node) do cluster**, os usuários de SO
alterados foram **`hadoop`** (execução manual, scripts) **e** **`airflow`** (tasks da DAG).
Atualizar só o `hadoop` deixou a execução manual funcionando e a DAG falhando.

> Fonte: observado em produção (2026-11-03)

## Papéis de usuário de SO

Os comandos abaixo usam placeholders por papel. Mapeie para os usuários do seu host.

| Papel | Placeholder | Exemplo típico | Quando executa |
|---|---|---|---|
| Orquestrador | `<os_user_orquestrador>` | `airflow` | Tasks Bash/Python da DAG |
| Execução manual | `<os_user_manual>` | `hadoop` | Scripts, testes, desenvolvimento |
| Outros | `<os_user>` | — | Só se executarem jobs que leem o vault |

Liste quem executa jobs antes de começar: quem roda a DAG, quem roda scripts por cron ou
na mão. Todos entram no checklist.

## Pré-requisitos

- Acesso ao console OCI no usuário dono da API key (Identity → Users → API Keys).
- `sudo` no host para editar o `$HOME/.oci` dos outros usuários de SO.
- Policy IAM que permite ao grupo do usuário OCI ler os secret bundles do vault:

```text
allow group <grupo> to read secret-bundles in compartment <compartimento>
```

> Fonte: documentação OCI

Sem essa policy a autenticação passa, mas a leitura volta `403` — ver
[auth-troubleshooting.md](auth-troubleshooting.md).

## Checklist

Rotação **sem downtime**: a OCI aceita mais de uma API key ativa por usuário (até 3). A key
antiga continua ativa até o teste passar em todos os usuários de SO; só então é revogada.

> Fonte: documentação OCI

1. **Gerar o par** num host seguro e guardar a private key no cofre corporativo:

   ```bash
   openssl genrsa -out <key>.pem 2048
   openssl rsa -pubout -in <key>.pem -out <key>_public.pem
   chmod 600 <key>.pem
   ```

2. **Cadastrar a public key** no usuário OCI (API Keys → Add API Key). Anotar o
   `fingerprint` exibido e o OCID do usuário. **Não remover** a key antiga ainda.
3. **Para cada usuário de SO** do quadro de papéis (`<os_user>` abaixo), repetir:

   ```bash
   sudo install -d -m 700 -o <os_user> -g <os_user> /home/<os_user>/.oci
   sudo cp /caminho/seguro/<key>.pem /home/<os_user>/.oci/
   sudoedit /home/<os_user>/.oci/config   # user + fingerprint + key_file da key NOVA
   sudo chown -R <os_user>:<os_user> /home/<os_user>/.oci
   sudo chmod 600 /home/<os_user>/.oci/config /home/<os_user>/.oci/<key>.pem
   ```

   - Editar **os três campos**, não só copiar o PEM.
   - `key_file=/home/<os_user>/.oci/<key>.pem` — path absoluto do próprio usuário, sem
     comentário na linha (`# ...` na linha → `InvalidKeyFilePath`).
   - Diretório `.oci` em 700; `config` e PEM em 600; dono = o próprio usuário de SO.

   > Fonte: observado em produção (2026-11-03)

4. **Teste rápido por usuário de SO** (ver abaixo). Todos precisam passar.
5. **Re-disparar** as tasks que falharam ou aguardar o próximo schedule; conferir nos logs que
   não há mais `401 NotAuthenticated`.
6. **Revogar a key antiga** no console OCI — só depois dos passos 4 e 5 em **todos** os
   usuários de SO.
7. **Limpeza:** remover o PEM antigo do `$HOME/.oci` de cada usuário de SO. É destrutivo —
   confirme o arquivo antes de apagar. Registrar a data da rotação e os usuários de SO
   atualizados, **sem** fingerprint, OCID ou conteúdo de key.

## Teste rápido por usuário de SO

Reproduz o contexto real da task: ambiente limpo, sem profile (evita pyenv/shims) e Python
absoluto da venv do projeto. Imprime só `OK` e se o valor veio preenchido — **nunca** trecho
do secret.

```bash
sudo -u <os_user> env -i \
  HOME=/home/<os_user> \
  PATH=<projeto>/.venv/bin:/usr/bin:/bin \
  bash --noprofile --norc -c 'cd <projeto> && <projeto>/.venv/bin/python -c "
from <pacote_facade> import <funcao_leitura>
v = <funcao_leitura>(\"<NOME_LOGICO_DO_SECRET>\")
print(\"OK\", len(v) > 0)
"'
```

Esperado: `OK True` sem traceback. Rodar para `<os_user_orquestrador>` **e**
`<os_user_manual>` (ex.: `airflow` e `hadoop`).

> Fonte: observado em produção (2026-11-03)

### Opcional — ponta a ponta via Spark

Depois do teste em Python, o smoke do próprio projeto via `spark-submit` prova o caminho real
do job no YARN:

```bash
spark-submit --properties-file <conf> --py-files <deps.zip> <script_smoke>
```

Use o script de smoke do seu projeto; ele também não deve imprimir valor de secret.

## Reiniciar serviços?

| Mudança | Reiniciar Airflow / YARN / Spark? |
|---|---|
| Atualizar `~/.oci/config` e PEM | **Não reiniciar** — cada task/job é um processo novo e relê o arquivo |
| Mudar `Environment=` / `OCI_CONFIG_FILE` na unit **systemd** do Airflow | Sim — scheduler e webserver (ou workers) |
| Mudar OCIDs no config do projeto | Não é rotação de API key; validar com o smoke do projeto |

> Fonte: observado em produção (2026-11-03)

## Ver também

- Conceito do trio e de `$HOME/.oci` por usuário: [../concepts/api-key-signing.md](../concepts/api-key-signing.md)
- Sintoma → causa → ação: [auth-troubleshooting.md](auth-troubleshooting.md)
