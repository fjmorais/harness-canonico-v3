---
formato: deck
titulo: Onboard e Arqueólogo
descricao: Deck de exemplo no estilo visual do Bootcamp Dark Factory, gerado em português.
dia: Dia 1 de 5
contexto: planta de exemplo
apresentador: Nome do apresentador
cargo: Engenheiro de dados e IA
idioma: pt-BR
---

:::ato ABERTURA purple Onboard e Arqueólogo

:::titulo
tag: Agentic Engineering Bootcamp · Dia 1 de 5 · planta de exemplo
titulo: Onboard
destaque: e Arqueólogo
lede: **Um dia, duas metades.** Suba a planta até MATCHED e depois leia como arquiteto e engenheiro de IA — **Capture, depois Intent. Sem código de produto.**
citacao: Verde não é o objetivo.
citacao2: Verde pelo motivo certo é.
quem: A regra da semana
glosa: um arquivo pode compilar e ainda estar um centavo errado
nota: Todo mundo chega num brownfield — **ninguém nesta sala construiu esta planta**.
sumario: Atos · o roteiro
ato-item: 01 | purple | Palco | a planta, o centavo, o Type 01
ato-item: 02 | cyan | Ofício | o assento e qualquer agente
ato-item: 03 | green | Chão | boot até o Type 01 dizer MATCHED
ato-item: 04 | gold | Fecho | contexto na mão; o consenso é amanhã
contrato: cyan | Máquina | Git, Docker, Make e Python 3.12+. Se um falhar, pare.
contrato: red | Cerca | O agente lê tudo. Nada congelado é escrito. Sem `modern/`.
contrato: green | Prova | Type 01 MATCHED, líquido 173.45. O consenso é **amanhã**.

:::ato PALCO purple O cenário

:::divisor
numero: 01
tag: Ato 1 de 4 · Palco
cor: purple
titulo: Cinco dias, uma pergunta.
destaque: A planta está dizendo a verdade?
lede: Você chega num brownfield que não construiu. **Até sexta, a segunda planta precisa provar ou acusar.**
trilha-rotulo: A semana · uma subida
trilha: 01 | now | Hoje | boot, leitura e brief — sem código de produto
trilha: 02 | accent | Amanhã | a primeira escrita, só depois da assinatura
trilha: 05 | gold | Dia 5 | a fábrica fecha o ciclo sem ninguém ao lado

:::cards
nome: Três ideias
cor: accent
tag: Palco · o modelo mental
titulo: Uma afirmação forte.
destaque: A consequência dela.
corpo: O problema não é fazer o modelo produzir mais. É **só deixar avançar o que pode ser julgado**.
item: purple | Intenção | O que o negócio precisa? | Dor, objetivo e definição de DONE antes de qualquer stack.
item: cyan | Harness | O que o agente pode fazer? | Contexto explícito, escrita limitada em `paths/` e guardrails.
item: green | Prova | Como sabemos que está certo? | Contrato e eval julgam. **O disco guarda o recibo.**
chamada: gold | Regra para lembrar | Defina **correto** antes de construir.

:::ato CHAO green A execução

:::terminal
kicker: Execute · passo 05
titulo: Rode uma vez.
destaque: Leia o recibo.
lede: O comando terminar não é a prova. **O recibo em disco é.**
selo: MATCHED
prompt: ~/projeto · bash
comando: |
  # executa um cenário mínimo
  $ make run TYPE=01
  status   MATCHED
  net      173.45
  delta    0.00
  receipt  evidence/type01/receipt.json

:::ato FECHO gold O contrato

:::codigo
tag: Fecho · o contrato executável
titulo: “Deveria” vira
destaque: algo verificável.
lang: yaml
codigo: |
  # contrato versionado — o juiz independente
  rule: "trailer_total == sum(lines)"
  tolerance: 0.00
  on_mismatch: REJECT_BATCH
  evidence: "evidence/{type}/receipt.json"

:::ato FECHO cyan Amanhã

:::fecho
fantasma: AMANHÃ
tag: Dia 2 · o assento de tradutor
titulo: Amanhã, você
destaque: traduz.
corpo: Estrutura, decomposição e consenso — o dono assina antes da máquina construir. A primeira escrita é **Parquet de landing, não SFTP**.
passos: Estrutura → Decompor → Consenso → *Primeira escrita*
