# context-builder — spec

Kernel de contexto do fluxo SDD. Quatro estratégias, sem LLM e sem import do
memory-gate. O prefetch da fase 3 é uma linha de texto no manifesto.

## write

O agent redige quatro seções e a CLI grava um único `HANDOFF.md` do slug:

- Decisões tomadas
- Pendências
- Arquivos alterados
- Próximo passo

Vazio ou só espaço sai 1 e não grava. O segundo write substitui o arquivo.
Não há teto de bytes e não há resumo de modelo.

```bash
python -m config.context_builder write \
  --slug {slug} --phase {fase} \
  --decisoes "..." --pendencias "..." --arquivos "..." --proximo "..."
```

## select

O contrato `context-builder.yaml` traz o default de KB, skills, tools e sources
das fases 0–4. O `render` grava o manifesto de paths. Não cola o corpo de um KB.

A task pode trazer `## Context`. Chave presente substitui a lista daquela chave.
Chave ausente mantém o default. Seção ausente mantém o default inteiro.

Path ausente ou fase desconhecida: o render sai 1, não grava, e o stderr nomeia
a causa.

```bash
python -m config.context_builder render --slug {slug} --phase {fase} [--task PATH]
```

## compress

O compress desta fase é o próprio `HANDOFF.md` do slug. A sessão nova lê esse
arquivo. O manifesto nasce de novo no enter seguinte. Isso não é um resumo
automático do chat.

## isolate

Cada fase carrega só o catálogo dela. KB de domínio não entra no default
instalado. Rules always-on ficam fora do manifesto. A lista de tools orienta o
agent. A tool continua no catálogo do Cursor. Sem fase ativa, o hook permite
a chamada. Com fase ativa, o hook nega a execução quando o nome não está na
lista da fase, já estreita pelas ferramentas que a tarefa declarou. `clear-phase`
remove o gate. Da fase 1 em diante, entrar exige o handoff da fase anterior.

O espelho `.cursor/projetos/` recebe a mesma cópia do manifesto e do handoff
quando a pasta existe. Se não existir, o comando sai 0 só com `.claude/`.
