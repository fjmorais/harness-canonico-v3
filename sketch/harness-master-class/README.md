# Master class — evolução do Agent Harness

Estudo do próprio canônico. Cada arquivo desta pasta é a fonte de uma leitura em slides.
O texto mistura o que o anel significa, como era antes, como está hoje e como foi construído.

Quadro usado: 15 de outubro de 2026, em `sketch/harness-evolution/`.
O “antes” vem do deck de 17 de setembro de 2026 em
`data-make-ppts-personal-tips-main/slide-deck/harness-evolution-completo/`.

| Arquivo | Anel | Status |
|---|---|---|
| [00-introducao.md](00-introducao.md) | Introdução (mapa) | Forte |
| [01-orquestracao.md](01-orquestracao.md) | Orquestração | Forte |
| [02-contexto.md](02-contexto.md) | Contexto | Forte |
| [03-memoria.md](03-memoria.md) | Memória | Forte |
| [04-ferramentas.md](04-ferramentas.md) | Ferramentas | Forte |
| [05-confiabilidade.md](05-confiabilidade.md) | Confiabilidade | Forte |
| [06-avaliacao.md](06-avaliacao.md) | Avaliação | Forte |
| [07-custo.md](07-custo.md) | Custo | Forte |
| [08-governanca.md](08-governanca.md) | Governança | Forte |

O Loop 8, ontologia de negócio, não começou. Este estudo só registra a ausência.

## Leitura

Cada capítulo tem um guia HTML de leitura contínua, no perfil `leitura-dark-factory`.
O roteiro fica em `roteiros/`. O HTML gerado fica em `html/`. Não edite o CSS do HTML.
Para regenerar: `python3 .cursor/skills/make-slide-bootcamp-style/scripts/build.py roteiros/NN.md -o html/NN.html --check`.

**Painéis live de demonstração** (SVG real do `fluxo_events`, eventos sintéticos):

| Demo | Abrir |
|---|---|
| SDD · `relatorio-mensal` | [demo-fluxo/relatorio-mensal/fluxo/live.html](demo-fluxo/relatorio-mensal/fluxo/live.html) |
| Dev Loop · `dev-loop-export-csv` | [demo-fluxo/dev-loop-export-csv/fluxo/live.html](demo-fluxo/dev-loop-export-csv/fluxo/live.html) |

Regenerar demos: `python3 sketch/harness-master-class/scripts/seed_demo_fluxo.py` (na raiz do canônico).

| Sessão | Guia |
|---|---|
| **Introdução (leia primeiro)** | [html/00-introducao.html](html/00-introducao.html) |
| Orquestração | [html/01-orquestracao.html](html/01-orquestracao.html) |
| Contexto | [html/02-contexto.html](html/02-contexto.html) |
| Memória | [html/03-memoria.html](html/03-memoria.html) |
| Ferramentas | [html/04-ferramentas.html](html/04-ferramentas.html) |
| Confiabilidade | [html/05-confiabilidade.html](html/05-confiabilidade.html) |
| Avaliação | [html/06-avaliacao.html](html/06-avaliacao.html) |
| Custo | [html/07-custo.html](html/07-custo.html) |
| Governança | [html/08-governanca.html](html/08-governanca.html) |

Cada guia leva de 15 a 25 minutos, conforme o ritmo. O tom segue o guia de leitura do Bootcamp Dark Factory: **Imagine**, **Por dentro**, **Na planta**, callouts e **Leve daqui**, com o pedido de exemplo do relatório (`relatorio-mensal`, fictício) atravessando as oito sessões. Todos os capítulos trazem a seção **No disco** (tabela de paths, trechos de exemplo) para estudar sem abrir o repositório a cada parágrafo.

A **sessão 0** não usa mapa orbital de camada (1–8); ela abre o mapa de arquivos `.md`, IDEs e geração dos HTML. Depois siga **01 → 08**. O texto não afirma que o remoto está protegido.

## O que este estudo não faz

Não abre o SDD do Loop 8. Não afirma que o remoto deste repositório está protegido.
Não promove o anel de Custo: o contador existe e o quadro o deixa fora da fila.
