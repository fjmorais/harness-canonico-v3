# Voz — guia de leitura (referência Dia 1 Bootcamp)

Use este arquivo **antes** de redigir um roteiro `formato: guia` com
`perfil: leitura-dark-factory`. O HTML de referência visual é
`guia-leitura-dia1-dark-factory.html` (Bootcamp Dark Factory, Dia 1).
**Não copie frases desse HTML.** Copie ritmo, distância e tipo de cena.

O build (`build.py`) só renderiza markdown → HTML. A “skill gerar” é o agente
seguindo esta voz ao escrever o roteiro.

## Para quem é

Leitor sozinho, 15–25 minutos, sem vídeo. Deve sair entendendo **por que**
a ordem importa e **o que fica no disco** quando algo “deu certo”.

## Tom

- **Lúdico-técnico:** analogia de planta, cozinha, turno, recibo — não piada solta.
- **Conversa educada:** frases completas, Newsreader no ouvido; evite telegráfico de manual.
- **Honestidade §1.3:** verde no chat ≠ prova; recibo local pode ser forjado; não prometa
  trava remota que o repositório não tem.
- **Termos do domínio** (MATCHED, eval, harness, Capture, Intent) ficam no original;
  **explicação** em português ao redor.

## Hero

- Título em duas linhas (`titulo` + `destaque`), lede com **negrito** na tese.
- `citacao` + `glosa`: uma regra memorável (ex.: verde pelo motivo certo, não verde cego).
- `papel`, `lentes`, `limite`: quem lê, com que óculos, até onde vai **este** guia.
- `ritmo:` no hero desenha a régua **Imagine → Por dentro → Na planta → Leve daqui**
  (cores gold, accent, cyan, green no exemplo do bootcamp).

## Ordem por seção de ensino

Cada `:::secao` que ensina segue:

1. **`:::imagine`** — cena concreta (turno, planta, arquivo que mente). Ensina o conceito
   **sem** ser o conceito. Uma analogia, não glossário.
2. **`:::conceito`** — ideia em prosa (`p:`). O render coloca **Por dentro.** na primeira
   frase. Poucos nomes de módulo; preferir “prova no disco”, “ordem do trabalho”.
3. **`:::caso`** — história contínua ou fato ancorado na `fonte:` citada. **Na planta.**
   na primeira frase. Números e nomes de artefato só se a fonte permitir.
4. Componentes opcionais (`cards`, `tabela`, `fluxo`, `painel`) — no máximo o necessário;
   paths longos vão no `:::painel`, não no corpo narrativo.
5. **`:::leve`** — uma frase, uma ideia. Fecha a seção na memória.

Seções de revisão/fecho: `:::checagem`, `ritmo: fecho`, sem pular o contrato do perfil.

## História contínua

- Um fio narrativo atravessa capítulos (ex.: pedido de relatório, planta NorthWind).
- Cada capítulo **retoma** o fio; não reinicia do zero a cada seção.
- Inventar cena é permitido se `fontes:` no frontmatter declarar que a analogia é do guia.

## O que evitar

- Seção só glossário (`evidence-gate`, `fluxo-events` em fila) sem Imagine/caso.
- Contradizer a `fonte:` do bloco `:::caso`.
- `:::leve` com parágrafo ou lista.
- Prometer “impossível pular fase” ou proteção server-side sem ADR e confirmação humana.

## Checklist rápido (humano)

Antes do `build.py --check`, leia também [rubrica-narrativa.md](rubrica-narrativa.md).

- [ ] Imagine ensina o conceito da mesma seção?
- [ ] Caso cita fonte e não contradiz o material?
- [ ] Tom entre conversa e técnica?
- [ ] Leve cabe numa respiração?

## Referência externa (opcional)

Paths típicos fora do canônico: ver [bootcamp-referencias.md](bootcamp-referencias.md).
