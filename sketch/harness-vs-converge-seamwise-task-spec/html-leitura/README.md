# Guias HTML — leitura conceitual

Oito arquivos **single-file** no estilo Bootcamp Dark Factory (`formato: guia`, perfil `leitura-dark-factory`). Sessões 1–6: **conceito e relações**; sessão 7: **install no projeto filho** com mecanismos **nativos** inspirados no trio (sem instalar o harness nos repos Converge/Seamwise/Task-Spec).

**Mesma linha da master class** (`sketch/harness-master-class/`): blocos **Na planta / No disco** com tabelas path → papel, trechos `:::codigo` (CLI e transcript) e cross-link para [01-orquestracao.html](../../harness-master-class/html/01-orquestracao.html) onde o harness SDD já está detalhado.

**Fio narrativo (sessões 1–3):** **antifraude tempo real** em `repo-antifraude-tempo-real/` — começa com **`cvg init`** (não pass 0); descida FULL; Seamwise `map→review→compile` ou `cvg compose *`; Task-Spec `cvg tasks gate --stamp` + **`cvg loop --agent codex`**. Alinhado ao bootcamp `bootcamp-dark-factory/src/dia4`–`dia5`. Editor: `roteiros-leitura/_caso-estudo-antifraude.md`.

**Grok Build (sessões 1–7):** painéis **chat vs terminal** — um Grok + skills Converge/Seamwise no repo; loop de código via **`--agent codex|claude|kimi`**. Sessão **4** e **7** = caminho **Cursor + install-harness** (sem `.grok/skills/` automático).

## Ordem sugerida

| Sessão | HTML | Tema |
|---|---|---|
| 1 | [01-converge.html](01-converge.html) | Converge — coordenador |
| 2 | [02-seamwise.html](02-seamwise.html) | Seamwise — decomposição |
| 3 | [03-task-spec.html](03-task-spec.html) | Task-Spec — contrato e aceite |
| 4 | [04-harness-canonico-v2.html](04-harness-canonico-v2.html) | Harness canônico — **No disco** + **SDD · chat e terminal** (estilo master class) |
| 5 | [05-comparacao.html](05-comparacao.html) | **Harness v2 vs trio** — sessão 02 instala/uso · papéis · paths |
| 6 | [06-como-aproximar.html](06-como-aproximar.html) | Evoluir harness com princípio trio — papéis, lacunas, mapa (07 = obra) |
| 7 | [07-passo-a-passo-implementacao.html](07-passo-a-passo-implementacao.html) | Obra no canônico — **mesma ordem do 06** (mapa → install → kernels → fases → riscos → prompts → disco) |
| 8 | [08-internals-trio-simulacao-de.html](08-internals-trio-simulacao-de.html) | **Internals** + simulação medallion · espelho **antifraude** · relógio beat a beat |

Abra no browser: `file:///.../html-leitura/01-converge.html` ou use [index.html](index.html).

## Tempo de leitura

Cada guia tem cerca de **1.500–2.000 palavras** de prosa (~**15–20 min** em leitura calma), exceto o **08** (~**40–50 min** — internals, medallion, espelho antifraude, relógio terminal). Pause nos blocos *Imagine*, *Por dentro*, *Na planta* e na *Checagem* no final.

Os markdown técnicos originais continuam em `../01-converge.md` … `../06-como-aproximar.md`.

## Fontes e regeneração

Roteiros: `../roteiros-leitura/*.md`

```bash
python .cursor/skills/make-slide-bootcamp-style/scripts/build.py \
  sketch/harness-vs-converge-seamwise-task-spec/roteiros-leitura/01-converge.md \
  -o sketch/harness-vs-converge-seamwise-task-spec/html-leitura/01-converge.html \
  --check
```

Validação: `--check` com **0 erros** em todos os oito HTML (contraste, estrutura, perfil narrativo). Checagem final de cada módulo: perguntas com resposta oculta — clique no **+** para revelar (`resp:` no roteiro).
