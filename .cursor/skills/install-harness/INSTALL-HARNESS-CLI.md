# Guia passo a passo — CLI do install-harness

Guia de referência para rodar `install_harness.py` diretamente no terminal, sem depender de uma
conversa com o Claude Code. Para o fluxo conversacional (dentro do Claude Code), veja
`.claude/skills/install-harness/SKILL.md`.

## Pré-requisitos

- Python 3.11+ (usa `tomllib` da stdlib pra parse de `pyproject.toml`/lockfiles — sem dependência externa)
- Path do canônico: **raiz deste clone** (default do launcher e do script). Override:
  `--canonical <path>` ou `HARNESS_CANONICAL`

## Modo rápido (recomendado) — `./install-harness`

Em vez de digitar o comando `python3` com o path completo, rode o launcher guiado a partir da raiz
do canônico. Este arquivo e o `install-harness` são ferramentas do canônico para instalar em
qualquer lugar — **não** são copiados para o projeto de destino; para atualizar um projeto já
instalado depois, volte aqui e rode `./install-harness` de novo apontando pro mesmo destino.

```bash
./install-harness
```

Ele pergunta, em ordem:
1. `1) Criar um projeto novo do zero` ou `2) Trazer o harness para um projeto já existente` —
   informativo/orientativo; o `install_harness.py` sempre detecta o estado real da pasta
   (`NOVO`/`SEM_HARNESS`/`ATUALIZAÇÃO`) sozinho, então essa escolha não muda o comportamento, só
   contextualiza o que vem a seguir.
2. Caminho do projeto de destino (Enter usa a pasta atual).

Depois disso, o Python mostra as **stacks** (categorias do `stack_map.json`):

- **Enter** — padrão: núcleo + stacks detectadas (inclui pipeline/dados quando entra no preset detectado).
- **1** — todas as stacks opcionais.
- **2** — só núcleo (foundation, workflow, git, quality).
- **3** — personalizado: liga/desliga cada opcional, inclusive pipeline/dados.

Em seguida: Install Plan, conflitos, confirmação final — mesmo motor abaixo. O launcher defaulta para o diretório onde ele vive; se
precisar apontar outro clone, use `HARNESS_CANONICAL=/outro/path ./install-harness`. Qualquer
flag extra passada pro launcher (`./install-harness --force-category langgraph`, por exemplo)
é repassada direto pro `install_harness.py`.

## Destino explícito na V3

Passe a pasta como primeiro argumento para pular as perguntas de modo e destino. Use o mesmo comando para uma pasta vazia ou para atualizar um projeto existente.

```bash
./install-harness "/caminho/do/projeto" --dry-run --category-preset detected
./install-harness "/caminho/do/projeto"
```

Confira o plano e os conflitos antes de confirmar. No destino, execute `python3 -m config.factory --help` e confira `docs/harness-v3.md`. Em projetos com instruções próprias, revise AGENTS.md e .github/copilot-instructions.md. A opção `--yes` preserva esses arquivos personalizados e pode deixar de inserir as instruções V3. O cadastro inicial autoriza somente o alvo local `workspace`. A instalação não conecta agentes externos nem concede acesso a produção.

## Modo avançado — chamando `install_harness.py` direto (flags, `--json`, automação)

## 1. Instalar num projeto novo (pasta vazia ou inexistente)

```bash
# Na raiz deste canônico:
python3 .claude/skills/install-harness/scripts/install_harness.py \
  ~/meus-projetos/meu-projeto-novo
```

- Se a pasta não existir, a CLI pergunta se deve criar (`mkdir -p`).
- Detecta modo `NOVO` (sem `.claude/` ou vazia) → nenhum conflito, só imprime o Install Plan e pede
  confirmação final antes de escrever.
- Se o projeto já tiver dependência de uma lib conhecida (langgraph, supabase, qdrant/pgvector,
  langfuse, tenant/rls — a lista completa vive em `scripts/stack_map.json`,
  categorias `keyword_in_files`), a stack correspondente entra no plano automaticamente. **`pipeline_dados`
  é sempre instalada** (mesmo nível que foundation/dev_workflow). A detecção
  faz parse real de `pyproject.toml`/`package.json` (lista de dependências, não o arquivo inteiro) e
  também olha `uv.lock`/`poetry.lock`/`package-lock.json`/`requirements.txt` quando existem — um
  lockfile é sinal mais forte que o declarado, porque reflete o que de fato está instalado.

### Seleção sem menu — `--category-preset`, `--categories`, `--exclude-category`

```bash
# Só núcleo, sem pipeline/dados nem stacks condicionais
python3 .../install_harness.py ~/projeto --category-preset core_only --dry-run

# Whitelist: núcleo + só estas opcionais
python3 .../install_harness.py ~/projeto --categories langgraph,rag_vetorial --json --dry-run

# Preset detectado, mas sem pipeline/dados
python3 .../install_harness.py ~/projeto --exclude-category pipeline_dados --dry-run
```

Com `--json --dry-run`, a saída traz `category_selection` (`preset`, `enabled`, `category_catalog`).

Modo `--yes` ou `--json` **sem** flags de categoria usa o preset **detected** (sem menu). §1.3: em CI a intenção fica nas flags, não no TTY.

### Stack não detectada mas você quer instalar mesmo assim — `--force-category` / `--force-all`

Às vezes a stack ainda não está no `pyproject.toml`/`package.json` (projeto recém-iniciado, ou
dependência ainda não declarada) mas você já sabe que vai usar. Duas formas:

```bash
# força só as categorias específicas que quiser (repetível)
python3 .../install_harness.py ~/meu-projeto --force-category langgraph --force-category rag_vetorial

# força TODAS as categorias puladas de uma vez — não precisa listar nome nenhum
python3 .../install_harness.py ~/meu-projeto --force-all
```

Os nomes de categoria pro `--force-category` são os mesmos do `stack_map.json`
(`python_fastapi`, `langgraph`, `supabase`, `react_frontend`, `multi_tenant`, `observabilidade`,
`rag_vetorial`, `cloud_secrets`). `pipeline_dados` já entra sempre — não precisa forçar. Rode com `--dry-run` primeiro pra ver a lista de categorias
puladas (`Categorias puladas por falta de stack detectada: ...`) antes de decidir o que forçar —
ou pule direto pro `--force-all` se quiser tudo. No Install Plan, o item forçado aparece marcado
`[forçado — sem stack detectada]`, pra deixar claro que não foi detecção automática. Via
`./install-harness` (launcher guiado), o mesmo `--force-all` está disponível como pergunta
interativa (`Forçar todas as categorias...? [s/N]`), sem precisar decorar a flag.

> **Se você já tinha tentado `--force-category`/`--force-all` antes e não funcionou:** era um bug
> do próprio `./install-harness` (o wrapper bash não repassava argumentos extras pro script Python)
> — corrigido. Se ainda usa uma cópia antiga do launcher, atualize-a ou chame
> `install_harness.py` direto.

## 2. Atualizar um projeto que já existe (com ou sem harness)

```bash
# Na raiz deste canônico:
python3 .claude/skills/install-harness/scripts/install_harness.py \
  ~/meus-projetos/projeto-existente
```

- Sem `.claude/harness-manifest.json` → modo `SEM_HARNESS`: instala o que falta, **nunca** toca no
  que já existe sem perguntar.
- **Núcleo do método:** categorias core (`foundation`, `dev_workflow`, `git_hygiene`, `code_quality`)
  incluem meta-agentes (`agent-creator`, `kb-architect`), `adversarial-judge` e rules como
  `agente.md` — sempre no filho, mesmo com `--category-preset core_only`. Stacks condicionais
  (LangGraph, RAG, pipeline/dados, …) ficam nas categorias opcionais.
- Com manifest → modo `ATUALIZAÇÃO`: só atualiza arquivos do canônico marcados `customized: false`
  (e só se o conteúdo realmente mudou); tudo com `customized: true` fica intocado, sem pergunta.
- **Stacks no update:** com TTY, o menu de categorias (ADR 021) aparece **igual** ao install novo
  (`SEM_HARNESS` / `ATUALIZAÇÃO`). `--yes` / `--json` sem flags de categoria usam preset `detected`
  (sem menu).
- **Layout legado (ADR 022):** contratos YAML ou guias ainda na raiz (ou em `docs/` sem
  `get-started/`) entram na seção **Migração de layout** do plano. Movimentos seguros rodam antes
  do Install Plan; conflitos pedem decisão. Use `--skip-layout-migrate` para desligar.

## 3. Ver o plano sem escrever nada

```bash
python3 .../install_harness.py ~/meu-projeto --dry-run
```

Mostra o Install Plan completo (o que seria copiado/gerado/pulado/mantido) e sai sem perguntar nem
escrever. Bom para conferir antes de rodar de verdade.

## 4. Quando aparecer um conflito

Um `CONFLICT` significa: o arquivo já existe no destino e **não** está protegido no manifest.
A CLI pergunta, um por vez:

```
CLAUDE.md já existe e não está rastreado no manifest (ou difere do canônico).
[k]eep  [o]verwrite  [d]iff  [m]erge manual (salva canônico como .harness-incoming)
[K]eep all restantes  [O]verwrite all restantes  [q] cancelar >
```

| Opção | O que faz |
|---|---|
| `k` | Mantém o arquivo do destino como está. Ele passa a ser `customized: true` no manifest — não será mais perguntado em atualizações futuras. |
| `o` | Substitui pelo conteúdo do canônico (ou pelo stub gerado, se for `CLAUDE.md`/`AGENTS.md`/`CONTEXT.md`/`HANDOFF.md`/`settings.json`). Fica `customized: false` — passa a receber updates automáticos. |
| `d` | Mostra o diff (unified diff) entre o arquivo atual e o canônico, depois pergunta de novo. |
| `m` | **Nunca mexe no original.** Grava a versão canônica ao lado, em `<arquivo>.harness-incoming`, para você reconciliar manualmente depois. |
| `K` / `O` | Aplica `keep`/`overwrite` a todos os conflitos restantes desta execução, sem perguntar de novo. |
| `q` | Cancela a instalação — nada é escrito. |

Depois de decidir todos os conflitos, a CLI mostra um resumo ("N artefatos serão tocados") e pede
confirmação final antes de aplicar qualquer coisa.

## 5. Rodar sem interação (automação/CI)

```bash
python3 .../install_harness.py ~/meu-projeto --yes
```

`--yes` nunca sobrescreve nada — todo `CONFLICT` vira `keep` automaticamente. Útil para rodar em
pipeline ou script, sabendo que o pior caso é "não instalou algo", nunca "sobrescreveu algo seu".

## 6. Modo `--json` (usado pela skill `/install-harness` dentro do Claude Code)

```bash
# 1. gera o plano em JSON, sem perguntar nada
python3 .../install_harness.py ~/meu-projeto --json > plano.json

# 2. você (ou o Claude) decide os conflitos e grava um JSON {path: resolution}
echo '{"CLAUDE.md": "keep"}' > decisoes.json

# 3. aplica com as decisões já tomadas
python3 .../install_harness.py ~/meu-projeto --json --decisions-file decisoes.json
```

Formato estendido (artefatos + layout):

```json
{
  "artefacts": {"CLAUDE.md": "keep"},
  "layout": {"HARNESS-GUIDE.md": "move_overwrite"}
}
```

Chaves `layout:<origem>` no mapa plano continuam válidas. Layout: `move_overwrite`, `keep_legacy`,
`remove_source`.

`resolution` de artefato aceita `"keep"`, `"overwrite"` ou `"merge"` — mesmo significado da tabela acima.
Esse modo não usa `input()`, então serve tanto para automação quanto para ferramentas (como o
Claude Code) que não têm um TTY interativo real para repassar ao usuário.

## O que a CLI grava no destino

- **`.claude/`** — `agents/`, `skills/`, `kb/`, `rules/`, `commands/` (só os 3 arquivos raiz),
  `design/` e `sdd/` (scaffold de pastas), sempre respeitando a stack detectada para o que é
  condicional.
- **Arquivos gerados** (`CLAUDE.md`, `AGENTS.md`, `CONTEXT.md`, `HANDOFF.md`, `.claude/settings.json`)
  — stubs mínimos, sempre marcados `customized: true` (protegidos desde o início; refine com
  `/grill-me` e `/grill-with-docs` depois).
- **Contratos e guias** — os YAML ficam em `config/contracts/` e os guias de uso
  em `docs/get-started/` (`HARNESS-GUIDE.md`, `COMO-USAR.md`, `DEV-LOOP.md`,
  `GUIA-PASSO-A-PASSO.md`). Os dois diretórios são copiados por inteiro.
  Em **update**, o catálogo `layout_migrations/v1.json` realoca cópias legadas na raiz para esses
  paths (sem apagar conteúdo customizado no manifest). Duplicatas idênticas ao canônico são removidas.
  `.env.example`, `.gitignore`, `.mcp.json` e `requirements.txt` continuam
  na raiz e são copiados como estão. **Exceção:** `README.md`, `install-harness`
  e este `INSTALL-HARNESS-CLI.md` não são propagados.
- **`config/`, `docs/`, `metrics/`** — copiados inteiros, sempre (não são condicionados à stack).
- **`.cursor/`** — espelho estrutural de tudo em `.claude/` (incluindo `sdd/`), com as `rules/*.md`
  convertidas para o formato `.mdc` do Cursor. `settings.json` e `.mcp.json` não são espelhados
  para `.cursor/` (mas `.mcp.json` da raiz é copiado normalmente, como qualquer outro arquivo raiz).
- **`.claude/harness-manifest.json`** — registro de o que foi instalado e se está protegido
  (`customized`). É esse arquivo que faz o próximo `install_harness.py` saber o que pode
  atualizar sozinho e o que nunca deve tocar. Schema completo em
  `.claude/skills/install-harness/references/install-manifest-schema.md`.

## Depois de instalar

1. `/grill-with-docs` — preencher `CONTEXT.md` com a terminologia real do domínio
2. `/grill-me` — refinar `CLAUDE.md` com os invariantes do projeto
3. Revisar os hooks gerados em `.claude/settings.json` (comandos certos para a stack)
4. `/validar` — confirmar que o gate (ruff + mypy + pytest, ou eslint + vitest) está verde

## Referências relacionadas

- `.claude/skills/install-harness/SKILL.md` — fluxo conversacional dentro do Claude Code (usa esta
  mesma CLI em modo `--json`)
- `.claude/skills/install-harness/references/install-manifest-schema.md` — schema do
  `harness-manifest.json`
- `.claude/skills/install-harness/scripts/stack_map.json` — tabela stack → artefatos usada pela CLI

## Identidade e execução isolada da V3

Em projetos novos e existentes, verifique o plano fornecido por `./install-harness DESTINO --dry-run --category-preset detected`. O parâmetro opcional `--factory-setup PASTA` lê factory-policy.json, factory-trust.json e factory-providers.json somente quando faltam no filho. Preserve os cadastros existentes. Nunca inclua credenciais ou chaves privadas.

No destino use `python3 -m config.factory doctor` e, para cadastrar os primeiros atores, `python3 -m config.factory configure`. O guia `docs/harness-v3.md` explica provisionamento de imagens, isolamento, assinatura e migração de intenções anteriores. Informe pendências de configuração e conflitos de versão ao operador.

## Homologação da V3

Consulte `docs/harness-v3-qualification.md`. No destino, rode `python3 -m config.factory doctor` e confira os limites, cadastros e conflitos preservados. O menu 8 testa o isolamento local sem chamar modelos. Use `python3 -m config.factory.qualification gate` para conferir a homologação. Uma instalação concluída não concede acesso a produção. Chamadas externas exigem autorização e teto verificável.
