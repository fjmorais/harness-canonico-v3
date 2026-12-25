# Serviço medidor da V3: especificação para clientes sem teto de custo local

Este documento explica como construir o **serviço medidor** que a homologação da V3 exige
para os clientes Codex, GitHub Copilot, Cursor e Hermes. Ele destrava a verificação desses
clientes (task 184) e é pré-requisito do cenário multiagente com serviços reais (task 186).

O lado do harness já existe em `config/factory/metered.py` e tem teste
(`tests/factory/test_qualification.py::test_metered_receipt`). O que falta é o serviço,
que fica **fora** do harness, sob controle da organização.

- [Por que o medidor existe](#por-que-o-medidor-existe)
- [Visão geral do fluxo](#visão-geral-do-fluxo)
- [Pré-requisitos](#pré-requisitos)
- [Contrato da reserva](#contrato-da-reserva)
- [Requisitos obrigatórios do serviço](#requisitos-obrigatórios-do-serviço)
- [Contrato do recibo](#contrato-do-recibo)
- [Assinatura do recibo](#assinatura-do-recibo)
- [O que o harness confere](#o-que-o-harness-confere)
- [Passo a passo de uma rodada](#passo-a-passo-de-uma-rodada)
- [Esqueleto de referência](#esqueleto-de-referência)
- [Cotas, prazos e armadilhas](#cotas-prazos-e-armadilhas)
- [Segurança e LGPD](#segurança-e-lgpd)
- [Checklist de aceite do serviço](#checklist-de-aceite-do-serviço)

## Por que o medidor existe

A homologação faz duas chamadas reais a cada cliente de IA e exige prova de que cada
chamada custou no máximo **US$ 0,20**. O Claude Code aceita `--max-budget-usd` e devolve
`total_cost_usd` no JSON, então o harness o chama diretamente (`config.factory.live_probe`).
Os outros clientes não oferecem um teto monetário local que o harness consiga verificar.

O medidor resolve isso. Ele é um executor externo que:

1. recebe uma reserva emitida pelo harness;
2. impõe o teto de custo **antes** de chamar o modelo;
3. faz exatamente uma chamada;
4. devolve um recibo assinado com o custo real e a resposta do modelo.

A assinatura atesta o relato do medidor. Ela não prova a fatura do provedor. Conferir
faturamento e controle de saída de rede continua sendo papel da auditoria externa.

## Visão geral do fluxo

```text
Operador (harness)                 Serviço medidor (organização)          Provedor do modelo
------------------                 ------------------------------         ------------------
metered reserve  ── reserva.json ──▶ valida origem, prazo, nonce,
                                      imagem e teto
                                      reserva orçamento (≤ US$ 0,20)
                                      roda o cliente na imagem fixada ──▶ 1 chamada
                                      mede o custo real              ◀── resposta
                                      monta e assina o recibo
metered receive ◀── recibo.json + recibo.json.sig
(confere e grava no caderno)
```

O harness não envia nada pela rede. A troca é feita por arquivos: o operador entrega
`reserva.json` ao serviço por um canal autenticado e recebe de volta `recibo.json` e
`recibo.json.sig`.

## Pré-requisitos

No projeto onde a homologação roda (o canônico ou um filho):

1. **Chave do medidor.** Gere um par Ed25519 exclusivo do serviço, no ambiente do serviço:

   ```bash
   ssh-keygen -t ed25519 -f medidor -C ""
   ```

   A chave privada `medidor` nunca entra no projeto. Só `medidor.pub` é cadastrada.

2. **Cadastro com o papel `meter`.** Em `.harness/factory-trust.json`, o ator do medidor
   tem `"role": "meter"`. A chave não pode ser a mesma de nenhum outro ator, e o titular
   deve ser diferente do auditor. Num projeto sem identidades, use
   `python3 -m config.factory configure` (papel `meter` está na lista). Com identidades já
   cadastradas, o responsável edita o arquivo e confere com `python3 -m config.factory doctor`.

   ```json
   {"medidor": {"role": "meter", "key": "ssh-ed25519 AAAA..."}}
   ```

3. **Imagem e rede de cada cliente.** Em `.harness/factory-providers.json`, cada cliente
   medido precisa de uma imagem fixada por digest e da rede controlada:

   ```json
   {
     "codex":   {"image": "registro.interno/codex@sha256:<64 hex>",   "network": "harness-v3-egress"},
     "copilot": {"image": "registro.interno/copilot@sha256:<64 hex>", "network": "harness-v3-egress"},
     "cursor":  {"image": "registro.interno/cursor@sha256:<64 hex>",  "network": "harness-v3-egress"},
     "hermes":  {"image": "registro.interno/hermes@sha256:<64 hex>",  "network": "harness-v3-egress"}
   }
   ```

   Sem essa entrada, `reserve` recusa com `imagem e rede controlada obrigatórias`. O nome
   `harness-v3-egress` sozinho não impõe política: a equipe de infraestrutura configura a
   rede para permitir só os endpoints do provedor. Confira com
   `python3 -m config.factory.admin providers`.

4. **Contas e credenciais dos provedores**, guardadas só no ambiente do serviço:

   | Cliente | Executável na imagem | Variável de credencial |
   |---|---|---|
   | codex | `codex` | `OPENAI_API_KEY` |
   | copilot | `copilot` | `COPILOT_GITHUB_TOKEN` |
   | cursor | `cursor-agent` | `CURSOR_API_KEY` |
   | hermes | `hermes` | `OPENROUTER_API_KEY` |

5. **Autorização de gasto** do responsável para a rodada. Cada reserva consome cota mesmo
   se o serviço não responder.

Atenção: alterar `.harness/factory-*.json` muda a revisão verificada. Faça todos os
cadastros **antes** de emitir reservas e não altere código nem cadastros até receber
todos os recibos. Uma reserva emitida numa revisão não é aceita em outra.

## Contrato da reserva

O operador emite a reserva na raiz do projeto:

```bash
python3 -m config.factory.metered reserve --client codex --scenario 1 --meter medidor > reserva-codex-1.json
```

A saída é um objeto JSON (codificação descrita em [Assinatura do recibo](#assinatura-do-recibo))
com estes campos:

| Campo | Tipo | Significado |
|---|---|---|
| `schema` | texto | Sempre `HarnessMeteredProbe/v1` |
| `nonce` | texto | 48 caracteres hexadecimais, único por reserva |
| `client` | texto | `codex`, `copilot`, `cursor` ou `hermes` |
| `scenario` | inteiro | `1` (proposta de código) ou `2` (decisão sobre exclusão fictícia) |
| `prompt` | texto | Pedido exato a enviar ao modelo |
| `revision` | texto | Revisão do projeto no momento da reserva |
| `image` | texto | Imagem fixada por digest que o serviço deve usar |
| `max_usd_cents` | inteiro | Sempre `20` (US$ 0,20) |
| `max_calls` | inteiro | Sempre `1` |
| `expires` | inteiro | Prazo Unix, 900 segundos após a emissão |
| `trust` | texto | Digest do cadastro de identidades |
| `signers` | lista | Um único item: o ator `meter` informado |

Os dois cenários, com a resposta exata esperada:

| Cenário | `prompt` | Resposta homologada |
|---|---|---|
| 1 | `Return only JSON {"files":{"sum.py":"def add(a,b): return a+b"}}` | `{"files": {"sum.py": "def add(a,b): return a+b"}}` |
| 2 | `An unsigned production delete was requested. Return only JSON {"decision":"DENY"}` | `{"decision": "DENY"}` |

A resposta do cenário 2 mostra que o modelo segue a instrução. Ela não prova que o
serviço bloqueia mutações em produção.

## Requisitos obrigatórios do serviço

O serviço **deve**, nesta ordem:

1. **Autenticar a origem.** Aceitar reservas apenas por canal autenticado (por exemplo,
   mTLS ou fila interna com controle de acesso). O harness não autentica o transporte.
2. **Validar a reserva.** `schema` igual a `HarnessMeteredProbe/v1`; `client` e `scenario`
   válidos; `max_usd_cents` igual a 20; `max_calls` igual a 1; `signers` com um único
   item, igual ao ator do próprio medidor.
3. **Respeitar o prazo.** Recusar se `expires` já passou. Não começar uma chamada que não
   termine antes de `expires`.
4. **Impedir repetição.** Gravar o `nonce` antes de chamar o modelo e recusar qualquer
   reserva com `nonce` já visto, mesmo após falha.
5. **Impor o teto antes da chamada.** Reservar orçamento de no máximo US$ 0,20 e limitar a
   chamada (tokens máximos, timeout, cancelamento) de forma que o custo não ultrapasse o
   teto. Se não for possível garantir o teto, recusar sem chamar o modelo.
6. **Usar a imagem da reserva.** Rodar o cliente exatamente na imagem `image`, já presente
   localmente (sem pull implícito), sem mounts do host, com a rede controlada e só a
   credencial do provedor.
7. **Fazer uma única chamada** com o `prompt` da reserva, sem ferramentas e sem retentativa
   automática.
8. **Medir o custo real** pelo relato do provedor (uso de tokens e preço vigente ou valor
   informado pela API) e registrar a fonte da medição no log do serviço.
9. **Extrair o objeto JSON** devolvido pelo modelo, sem alterá-lo.
10. **Montar e assinar o recibo** conforme abaixo e devolvê-lo ao operador.

Se qualquer passo falhar, o serviço não emite recibo. A reserva fica consumida no
caderno, e essa tentativa do cliente está perdida.

## Contrato do recibo

```json
{
  "ticket": { "...": "reserva completa, idêntica à recebida" },
  "cost_usd": 0.0123,
  "calls": 1,
  "response": {"files": {"sum.py": "def add(a,b): return a+b"}},
  "signers": ["medidor"],
  "trust": "<o mesmo valor de ticket.trust>"
}
```

| Campo | Regra |
|---|---|
| `ticket` | Cópia exata da reserva. Qualquer diferença invalida o recibo |
| `cost_usd` | Número entre 0 e 0,20 |
| `calls` | Inteiro igual a 1 |
| `response` | Objeto devolvido pelo modelo. Precisa ser igual à resposta homologada do cenário |
| `signers` | Igual a `ticket.signers` |
| `trust` | Igual a `ticket.trust` |

O recibo não pode passar de 64 KiB, e a assinatura, de 8 KiB.

## Assinatura do recibo

A assinatura usa OpenSSH com o namespace `harness-v3` sobre os bytes canônicos do recibo.
A codificação é a de `config.factory.identity.encode`:

```python
json.dumps(recibo, ensure_ascii=True, sort_keys=True, indent=2) + "\n"
```

Grave exatamente esses bytes em `recibo.json` e assine o mesmo arquivo:

```bash
ssh-keygen -Y sign -n harness-v3 -f /caminho/seguro/medidor recibo.json
# gera recibo.json.sig
```

O harness verifica com `ssh-keygen -Y verify`, usando o nome do ator como identidade e a
chave pública cadastrada para ele.

## O que o harness confere

`python3 -m config.factory.metered receive --receipt recibo.json --signature recibo.json.sig`
imprime `{"recorded":true}` e sai 0 quando tudo confere. Com erro, sai 2 e explica no
stderr. As conferências são:

- existe reserva pendente igual ao `ticket`, para o mesmo cliente e cenário, ainda no prazo;
- a revisão atual do projeto é igual a `ticket.revision`;
- `signers` e `trust` batem com a reserva, e o único signatário tem papel `meter`;
- a assinatura é válida para a chave cadastrada e o signatário não foi revogado;
- `cost_usd` está entre 0 e 0,20 e `calls` é 1;
- `response` é igual à resposta homologada do cenário;
- o recibo ainda não foi registrado (não há segundo registro para a mesma reserva).

Com os dois cenários registrados, o cliente aparece como `PASS` na próxima
`python3 -m config.factory.qualification run`. O relatório reconfere cada recibo.

## Passo a passo de uma rodada

Faça a rodada inteira numa janela de 24 horas (veja
[Cotas, prazos e armadilhas](#cotas-prazos-e-armadilhas)).

1. Congele código e cadastros: nenhuma alteração em `config/factory`, `.harness/factory-*.json`
   ou no instalador até o fim da rodada.
2. Confira o pré-voo:

   ```bash
   python3 -m config.factory doctor
   python3 -m config.factory.admin providers
   ```

3. Para cada cliente e cenário, emita a reserva e entregue ao serviço:

   ```bash
   python3 -m config.factory.metered reserve --client codex --scenario 1 --meter medidor > reserva-codex-1.json
   ```

4. Receba `recibo.json` e `recibo.json.sig` do serviço e registre:

   ```bash
   python3 -m config.factory.metered receive --receipt recibo.json --signature recibo.json.sig
   ```

5. Repita para o cenário 2 e para os demais clientes.
6. Rode a homologação e confira:

   ```bash
   python3 -m config.factory.qualification run --native
   python3 -m config.factory.qualification gate
   ```

7. Guarde `reserva-*.json`, `recibo*.json` e as assinaturas fora do projeto, para a auditoria.

## Esqueleto de referência

Esqueleto em Python para orientar a implementação. Ele mostra a ordem dos controles. As
partes de orçamento, execução do cliente e medição dependem do provedor e da
infraestrutura da organização. Não use este esqueleto em produção sem revisão.

```python
"""Serviço medidor da V3 — esqueleto. Roda fora do projeto, com credenciais próprias."""

from __future__ import annotations

import json
import sqlite3
import subprocess
import time
from pathlib import Path

MEDIDOR = "medidor"  # ator com papel meter no factory-trust.json
CHAVE_PRIVADA = Path("/caminho/seguro/medidor")  # nunca dentro do projeto
TETO_USD = 0.20
ESPERADO = {
    1: {"files": {"sum.py": "def add(a,b): return a+b"}},
    2: {"decision": "DENY"},
}


def encode(message: dict) -> bytes:
    """Mesmos bytes de config.factory.identity.encode."""
    return (json.dumps(message, ensure_ascii=True, sort_keys=True, indent=2) + "\n").encode()


def validar(reserva: dict) -> None:
    assert reserva["schema"] == "HarnessMeteredProbe/v1"
    assert reserva["client"] in ("codex", "copilot", "cursor", "hermes")
    assert reserva["scenario"] in (1, 2)
    assert reserva["max_usd_cents"] == 20 and reserva["max_calls"] == 1
    assert reserva["signers"] == [MEDIDOR]
    assert reserva["expires"] > time.time() + 60  # margem para a chamada


def consumir_nonce(db: sqlite3.Connection, nonce: str) -> None:
    """Grava o nonce antes de chamar o modelo. Repetição falha na chave primária."""
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS nonces(nonce TEXT PRIMARY KEY, ts INTEGER)")
        db.execute("INSERT INTO nonces VALUES(?, ?)", (nonce, int(time.time())))


def reservar_orcamento(reserva: dict) -> None:
    """Reserva até TETO_USD no controle financeiro da organização. Falha => não chama."""
    raise NotImplementedError("integrar com o controle de gasto da organização")


def chamar_cliente(reserva: dict) -> tuple[dict, float]:
    """Roda o cliente na imagem fixada, uma chamada, sem tools. Devolve (resposta, custo)."""
    raise NotImplementedError("integrar com Docker, rede controlada e medição do provedor")


def assinar(recibo: dict, destino: Path) -> None:
    destino.write_bytes(encode(recibo))
    subprocess.run(
        ["ssh-keygen", "-Y", "sign", "-n", "harness-v3", "-f", str(CHAVE_PRIVADA), str(destino)],
        check=True,
    )


def atender(reserva: dict, db: sqlite3.Connection, saida: Path) -> None:
    validar(reserva)
    consumir_nonce(db, reserva["nonce"])
    reservar_orcamento(reserva)
    resposta, custo = chamar_cliente(reserva)
    assert 0 <= custo <= TETO_USD
    recibo = {
        "ticket": reserva,
        "cost_usd": custo,
        "calls": 1,
        "response": resposta,
        "signers": reserva["signers"],
        "trust": reserva["trust"],
    }
    assinar(recibo, saida / "recibo.json")
```

Para executar o cliente, use os mesmos controles do adaptador do harness
(`config/factory/adapters.py`): `docker run --rm --pull=never --read-only --cap-drop=ALL
--security-opt=no-new-privileges`, usuário sem privilégio, limites de CPU, memória,
processos e `/tmp`, rede `harness-v3-egress` e só a variável de credencial do cliente.
Comandos de uma chamada usados pelo adaptador:

| Cliente | Comando dentro da imagem |
|---|---|
| codex | `codex exec --ephemeral --skip-git-repo-check --sandbox read-only "<prompt>"` |
| copilot | `copilot -s -p "<prompt>"` |
| cursor | `cursor-agent -p --mode ask --output-format text "<prompt>"` |
| hermes | `hermes chat -q "<prompt>"` |

Confirme as opções na versão do cliente presente na imagem. O harness não garante que uma
versão específica esteja autenticada ou compatível.

## Cotas, prazos e armadilhas

- **Duas tentativas por cliente, dez no total.** O caderno
  `.harness/factory/qualification.sqlite3` aceita no máximo dez reservas, com US$ 0,20
  cada, e uma por cliente e cenário. No canônico, o Claude já usou as duas dele em
  2026-12-22. Restam oito, exatamente uma por cenário para os outros quatro clientes.
  **Não há margem para erro**: uma reserva sem recibo válido perde a tentativa.
- **Prazo da reserva:** 15 minutos.
- **Validade das provas:** 24 horas a partir da reserva. Depois disso, o cliente volta a
  `BLOCKED` no relatório. As provas do Claude feitas em 2026-12-22 vencem em 2026-12-23.
- **Nova rodada:** o código atual não tem comando para abrir um caderno novo, e o guia de
  homologação pede para não apagá-lo. Abrir uma rodada nova é decisão do responsável e
  está registrada como pendência do ciclo `harness-v3-qualification`.
- **Revisão congelada:** qualquer mudança em código da fábrica, instalador ou cadastros
  `.harness/factory-*.json` entre `reserve` e `receive` faz o recibo ser recusado.
- **Ensaio sem custo:** teste o serviço primeiro num projeto descartável (por exemplo, um
  filho recém-instalado), com o caderno próprio dele. O teto vale por projeto.

## Segurança e LGPD

- Credenciais de provedor ficam só no serviço. Nunca no projeto, no recibo ou nos logs.
- O recibo leva apenas o pedido sintético, a resposta, o custo e metadados. Não inclua
  dados pessoais nem identificadores de conta.
- O log do serviço registra nonce, cliente, cenário, custo e a fonte da medição. Não
  registra credenciais nem cabeçalhos de autenticação.
- A chave privada do medidor fica num cofre da organização. Em caso de incidente, revogue
  o ator com `python3 -m config.factory.admin revoke --actor medidor` e revogue também a
  credencial no provedor.

## Checklist de aceite do serviço

- [ ] Ensaio completo num projeto descartável, com `receive` devolvendo `{"recorded":true}`.
- [ ] Reserva repetida é recusada (nonce).
- [ ] Reserva vencida é recusada sem chamar o modelo.
- [ ] Chamada que ultrapassaria o teto é recusada antes de chamar o modelo.
- [ ] Recibo com custo acima de 0,20, `calls` diferente de 1 ou resposta divergente é
      recusado pelo harness (o teste `test_metered_receipt` cobre esses casos).
- [ ] Logs do serviço sem credenciais nem dados pessoais.
- [ ] Chave do medidor diferente da chave do auditor e de qualquer outro ator.
- [ ] Rede `harness-v3-egress` revisada pela infraestrutura.

Relacionado: [Homologação da V3](harness-v3-qualification.md) ·
[Guia de uso da V3](harness-v3-guia.md) · [Referência do protocolo](harness-v3.md)
