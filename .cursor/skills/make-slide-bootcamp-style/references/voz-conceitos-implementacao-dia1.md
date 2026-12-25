# Voz — conceitos e implementação (referência Dia 1 Bootcamp)

Use **antes** de redigir `formato: estudo` com `perfil: estudo-dark-factory`.
Referência visual: `dia1-conceitos-implementações.html` (Bootcamp Dark Factory).
**Não copie o HTML.** Replique a divisão **conceito na cabeça → mão na bancada**.

Um guia longo e um estudo com beats são **dois roteiros e dois builds** — não misture
`:::imagine`/`:::leve` de leitura com `:::beat` no mesmo arquivo.

## Dois andares

| Andar | Bloco | Conteúdo |
|---|---|---|
| Conceito | `:::estudo` / faixa de conceito | O que é, por que importa, premissas (worktree, ambiente). **Sem comando.** |
| Bancada | `:::beat` | Passo executável, prova no disco, o que fazer se falhar. |

## Tom

- Direto, respeitoso, “estude sozinho sem o vídeo”.
- **Deu certo no chat não conta** — `prova` é o que uma terceira pessoa confere
  fora da sala (arquivo, exit code, diff, eval).
- Comandos literais em `comando:`; não embuta shell dentro da faixa de conceito.

## Beats (`:::beat`)

Cada beat precisa:

- **`titulo`** — verbo + objeto (“Subir o ambiente”, “Rodar o eval”).
- **`porque`** — uma razão curta; liga ao conceito da faixa.
- **`comando`** — literal indentado; copiável.
- **`prova`** — observável no disco ou no terminal; sem “o agente disse que sim”.
- **`se_falhar`** — ação concreta (ler log X, não editar Y, parar e pedir ajuda).
  “Investigue até entender” **não** conta.
- **`escreve`** — `nao` | `sim` | `so-leitura`; se `sim`, `se_falhar` diz o que **não** editar.
- **`fonte`** — papel `operacao` apontando para roteiro de bancada, Makefile, README.

Ordem sugerida na faixa: beats numerados; prova/falha visíveis (borda verde/vermelha no HTML).

## Premissas e worktree

- Declare no conceito: pasta limpa, branch, Docker/Make, o que já deve existir.
- Se o beat assume worktree ou clone separado, diga **antes** do primeiro comando.
- Não invente script ou path que não esteja na fonte citada.

## Honestidade

- MATCHED / eval / receipt: celebrar só com artefato citado na `prova`.
- Falha soft (fail-open) vs hard (fail-closed): nomeie o comportamento real do kernel,
  sem dramatizar proteção que §1.3 nega.

## Checklist rápido

Ver também [rubrica-narrativa.md](rubrica-narrativa.md) (estudo).

- [ ] Faixa de conceito sem comando?
- [ ] Prova verificável por terceiro?
- [ ] `se_falhar` acionável?
- [ ] Fontes `estudo` vs `operacao` corretas no frontmatter?

## Referência externa

Ver [bootcamp-referencias.md](bootcamp-referencias.md).
