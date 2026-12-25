# Harness Canônico V3

[Guia de uso passo a passo](harness-v3-guia.md) · [Homologação, limites e revisão independente](harness-v3-qualification.md) · [Serviço medidor](harness-v3-medidor.md) · [Fábrica autônoma com o Orca](harness-v3-orca.md) · [Grok Build](harness-v3-grok-build.md) · [Hermes](harness-v3-hermes.md)

Use `/intencao` em Claude Code ou Cursor. Em Codex e GitHub Copilot, peça para seguir o protocolo deste guia. Um executor externo pode usar a mesma CLI Python 3.10+ com JSON. Execute os comandos na raiz do projeto. O coordenador local pode executar uma proposta local ou chamar um cliente em contêiner isolado quando o contrato assinado prevê isso.

## Comece pelo ambiente

Pergunte à pessoa **qual ambiente será afetado e qual é o destino exato**. Confirme se a operação lê, escreve ou exclui. Um projeto local pode apontar para produção. Um identificador de branch ou de executor não comprova o destino.

O responsável cadastra os identificadores em `.harness/factory-policy.json`. O arquivo inicial permite somente `workspace` em `local`. Use um identificador por destino. Divida uma intenção com múltiplos ambientes. Se faltar o cadastro ou se o ambiente divergir, pare. O adaptador precisa conferir o destino efetivo na configuração do sistema de execução antes de reservar a tarefa.

```json
{
  "targets": {"workspace":"local","sandbox":"test","portal":"production"},
  "max_mode":"B",
  "acceptance":"human"
}
```

- Ambientes aceitos são `local`, `development`, `test`, `staging` e `production`. Efeitos são `read`, `write` e `delete`.
- SI classifica os dados. A indica dados abertos ou sintéticos. B cobre metadados internos sem identificação direta. **C indica que pode haver dados pessoais**, como e-mail ou CPF, inclusive dados sensíveis como informação de saúde. D preserva a classificação legada de risco de mutação produtiva. Declare o ambiente separadamente em todos os casos.
- [AVISO_LGPD] Para SI C, registre regras de tratamento de PII no projeto. Use referências opacas. Remova dados pessoais de objetivos, descrições, provas e logs antes da coleta. A CLI não anonimiza dados nem fornece criptografia de armazenamento.
- Em produção, qualquer escrita ou exclusão termina em `human_production_handoff`. Não há comando local que libere essa operação. A pessoa responsável precisa autorizar a operação específica no sistema externo. Uma autorização da iniciativa, uma revisão ou um aceite não substituem essa autorização. Não disponibilize credenciais de escrita produtiva ao executor.

## Escolha uma rota e a autonomia

Use `scope` para declarar o alcance da demanda. A CLI recomenda uma rota considerando também o risco declarado (`low`, `medium` ou `high`). Apresente o resultado e peça que a pessoa confirme sua escolha no terminal.

| Escopo | Rota inicial | Artefatos antes do plano |
|---|---|---|
| small | vibe, Vibe Coding | Nenhum adicional |
| task | dev, Dev Loop | brief |
| project | sdd, SDD | requirements, design |
| cross | mesh, fluxo completo | requirements, design, review |

Use os fluxos existentes para elaborar os artefatos. Todas as rotas preservam o contrato de tarefa, a política de destino e o aceite. Os passos tradicionais de SDD, validação e entrega continuam aplicáveis. O coordenador acompanha as referências aos arquivos. A avaliação de conteúdo cabe ao responsável pela revisão.

| Autonomia | Decisões |
|---|---|
| A, assistida | Confirmação humana das fases, plano, tarefas, reservas e aceite |
| B, supervisionada | Pessoa aprova o plano e cada tarefa. A fila libera trabalho dentro do contrato |
| C, autônoma | Após a confirmação da intenção, a política libera o plano validado e as tarefas |
| D, adaptativa | Risco baixo usa C, médio usa B, alto usa A |

O teto `max_mode` do projeto limita a escolha efetiva. SI C/D, exclusão ou produção elevam o risco para alto. A modalidade de aceite pode ser `human`, `supervisor` ou `panel`. Em A ou em produção, o aceite é humano. Em risco alto, uma configuração de supervisor passa a exigir painel. O executor não aceita a própria tarefa.

## Instalação e atualização

Execute a partir da raiz do canônico. Use Bash, Python 3.11+ e OpenSSH com suporte a assinaturas destacadas. A mesma sequência serve para um destino vazio ou existente.

```bash
./install-harness "/caminho/do/projeto" --category-preset detected --dry-run
./install-harness "/caminho/do/projeto"
cd "/caminho/do/projeto"
python3 -m config.factory doctor
python3 -m config.factory configure
```

O diagnóstico retorna 1 enquanto houver pendências. O cadastro inicial lê arquivos públicos Ed25519 com extensão .pub e exige confirmação. Faça essa etapa em ambiente administrado e proteja os arquivos de configuração contra alteração pelos executores. Guarde as chaves privadas fora do projeto, no domínio de cada responsável. Não compartilhe chaves entre papéis.

Para provisionamento repetível, use `./install-harness DESTINO --factory-setup DIRETORIO`. A pasta pode conter `factory-policy.json`, `factory-trust.json` e `factory-providers.json`. Somente os arquivos ausentes no filho são inicializados. A instalação básica traz os dois últimos vazios. O instalador não instala Docker, clientes, imagens ou credenciais.

Em atualizações da V2, revise os conflitos de `config/`, `docs/`, `AGENTS.md` e instruções do Copilot. A opção `--yes` preserva conflitos. Se um núcleo anterior estiver personalizado, revise os arquivos divergentes em conjunto. Preserve os registros originais. Iniciativas anteriores ao protocolo assinado devem iniciar outra intenção para o trabalho restante. Não reutilize autorizações antigas. Consulte `history` para recuperar os eventos antigos.

## Papéis e confiança

Exemplo de estrutura de `.harness/factory-trust.json`. Substitua cada marcador pela chave pública correspondente, sem comentário. O cadastro guiado faz essa transformação.

```json
{
  "owner":{"role":"human","key":"ssh-ed25519 CHAVE_PUBLICA_1"},
  "designer":{"role":"planner","key":"ssh-ed25519 CHAVE_PUBLICA_2"},
  "writer":{"role":"worker","key":"ssh-ed25519 CHAVE_PUBLICA_3"},
  "reviewer":{"role":"human","key":"ssh-ed25519 CHAVE_PUBLICA_4"}
}
```

O protocolo autentica a posse da chave cadastrada. A equipe administra a associação entre uma chave e uma pessoa ou serviço. Em ambiente compartilhado, mantenha o coordenador, SQLite e os cadastros em uma conta separada, com controle de acesso externo. Uma pessoa com controle do host consegue substituir o software, os registros ou a raiz de confiança. Use o mesmo caminho absoluto do projeto para assinar e aplicar a decisão.

| Operação | Quem assina |
|---|---|
| propose, next, inspect, history, audit, compile | Consultas locais e proposta sem autoridade de execução |
| confirm, approve, authorize, replan e handoff | human |
| record | planner ou human no modo A |
| plan | planner |
| claim | worker e, no modo A, uma segunda assinatura human |
| execute, submit e release | worker da reserva |
| accept e reject | human, supervisor ou os três membros do painel conforme a decisão |

O papel human confirma a iniciativa. Na modalidade C, a política permite a execução do plano assinado por planner. Em B, o humano assina o plano e cada tarefa. A aprovação final é separada. O painel usa três chaves de papéis distintos, `quality`, `architecture` e `security`. Cada decisão é uma transição. Refaça o desafio após qualquer mudança de estado.

## Exemplo supervisionado de ponta a ponta

No filho de teste, execute a proposta e consulte a rota sugerida.

```bash
python3 -m config.factory propose exemplo '{"goal":"Documentar um comando","environment":"local","target":"workspace","effect":"write","si":"A","risk":"low","scope":"small","autonomy":"B"}'
python3 -m config.factory next exemplo
```

Para cada operação assinada, gere o desafio, leia o documento, peça a assinatura ao titular da chave indicada e reapresente o mesmo pedido com a assinatura. Exemplo para a escolha de rota:

```bash
python3 -m config.factory confirm exemplo '{"actor":"owner","route":"vibe"}' --challenge > decisao.json
cat decisao.json
# Apenas o titular, em seu ambiente de assinatura, após revisar o conteúdo.
ssh-keygen -Y sign -f "$HOME/.ssh/harness-owner" -n harness-v3 decisao.json
python3 -m config.factory confirm exemplo '{"actor":"owner","route":"vibe"}' --signature decisao.json.sig
```

Use um arquivo novo para cada decisão. Proteja esses arquivos e não os versione. Para o modo A informe `--cosigner owner` nos dois pedidos de reserva e passe duas vezes `--signature`, na ordem indicada em `signers`. Em qualquer modalidade o cliente pode enviar o JSON por stdin com `-` ou por arquivo com `@pedido.json`. A resposta de `--challenge` é o documento a assinar byte a byte, inclusive a quebra final. Um desafio não avança a fase.

Para Mesh, antes do plano registre `requirements`, `design` e `review` com `record`, usando arquivos de conteúdo diferente. Exemplo de pedido com ator informado por `--actor designer`:

```json
{"stage":"requirements","path":"requirements.md"}
```

Exemplo de contrato para `plano.json`:

```json
{"tasks":[{"id":"guia","seam":"docs","lane":"writers","leg":"Criar exemplo verificável","paths":["guia.md"],"needs":[],"criterion":"conteudo","attempts":2,"runtime":{"provider":"local","inputs":[],"workspace":"snapshot","check":["/usr/bin/grep","-q","Exemplo","guia.md"]}}]}
```

A operação `compile` aceita uma receita `{"seams":[{"id":"docs","lane":"writers","legs":[...]}]}`. Cada leg contém os campos da tarefa exceto seam e lane. Ela devolve o plano, as ondas de execução independente e o resumo da receita. Revise o resultado antes de enviar o campo `plan` para a operação `plan`.

Aplique a sequência de desafio e assinatura acima a cada linha abaixo. Use o resumo real do plano no lugar de DIGEST, o identificador da reserva no lugar de TOKEN e um horário Unix recente no lugar de TEMPO. O horário é um número inteiro. Guarde o mesmo valor para os dois pedidos da reserva, dentro de 120 segundos.

| Ação e opções | Corpo JSON ou arquivo |
|---|---|
| plan exemplo --actor designer | `@plano.json` |
| approve exemplo | `{"actor":"owner","digest":"DIGEST"}` |
| authorize exemplo | `{"actor":"owner","task":"guia","digest":"DIGEST"}` |
| claim exemplo | `{"actor":"writer","task":"guia","target":"workspace","environment":"local","effect":"write","issued_at":TEMPO}` |
| execute exemplo | `{"actor":"writer","task":"guia","token":"TOKEN","proposal":{"files":{"guia.md":"Exemplo de uso"}}}` |
| submit exemplo | `{"actor":"writer","task":"guia","token":"TOKEN"}` |
| accept exemplo | `{"actor":"reviewer","role":"human","task":"guia","evidence":"HASH"}` |

Antes do aceite, examine a proposta em `.harness/factory/results/TOKEN/proposal.json` e o log da prova em `.harness/evidence-gate/logs/TOKEN/`. Obtenha HASH em `state.jobs.guia.evidence` com `inspect`. Use `reject` para devolver a tarefa. O aceite não copia arquivos para a árvore principal nem publica a alteração. O responsável pela integração aplica a proposta revisada pelo processo de mudança do projeto.

```bash
python3 -m config.factory inspect exemplo
python3 -m config.factory audit exemplo
python3 -m config.factory next exemplo
```

## Isolamento e execução concorrente

Cada tarefa pronta pode ser reservada por um executor independente. A transação SQLite impede duas reservas simultâneas da mesma tarefa. Se outro executor avançar entre o desafio e a assinatura, atualize o estado e assine um novo desafio. Uma reserva dura 15 minutos. O erro de execução consome a tentativa. Use `release` com o mesmo formato de `submit` ou aguarde o vencimento. `parked` exige intervenção após esgotar as tentativas. `replan` requer revisão humana e preserva entregas já submetidas exigindo nova iniciativa para o trabalho restante.

Uma tarefa com runtime materializa somente os arquivos de entrada autorizados e as saídas declaradas em uma área temporária. O modo `snapshot` funciona sem Git. O modo `git` cria uma worktree temporária sem checkout, com HEAD destacado, e requer um repositório Git com commit. Os testes leem a área isolada sem rede por meio de sandbox-exec no macOS ou Bubblewrap no Linux. O teste usa argumentos literais e um dos executáveis permitidos em `config/factory/isolation.py`. Se faltar o isolamento, a prova falha. Tarefas sem runtime aceitam apenas evidência externa pelo evidence-gate e não acionam o executor.

## Provedores

Cadastre somente imagens administradas e já disponíveis no Docker local. Em `.harness/factory-providers.json`, cada entrada tem os campos `image` e `network`. A referência da imagem deve terminar em `@sha256:` seguido de 64 dígitos hexadecimais. A rede `none` impede acesso externo. Para modelos remotos, exija uma rede `harness-v3-egress` configurada pela equipe de infraestrutura para permitir exclusivamente os endpoints necessários. O nome da rede sozinho não impõe essa política.

| provider | Executável na imagem | Variável do serviço no executor |
|---|---|---|
| claude | claude | ANTHROPIC_API_KEY |
| cursor | cursor-agent | CURSOR_API_KEY |
| codex | codex | OPENAI_API_KEY |
| copilot | copilot | COPILOT_GITHUB_TOKEN |
| hermes | hermes | OPENROUTER_API_KEY |

Use `proposal: null` em execute para esses provedores. Para SI C ou D com rede externa, a operação execute exige também coassinatura humana. Revise os arquivos e o destino antes de assinar. O executor recusa nomes comuns de arquivos de credenciais e marcas de chave privada. Esse filtro é parcial. O adaptador confere a identificação via ajuda do cliente, usa um contêiner sem mounts do host e entrega somente a descrição da leg, os caminhos de saída e as entradas declaradas. O cliente deve devolver um objeto JSON com `files`. O executor rejeita conteúdo fora desse contrato. Restrinja as credenciais ao serviço do modelo e use entradas sanitizadas. As variáveis de ambiente do contêiner podem ser vistas pelo administrador Docker. O guia não garante que uma versão específica de cada cliente esteja autenticada ou compatível com a imagem do projeto.

## Destinos e produção

Antes de reservar, o executor informa os sinais observados por `HARNESS_RUNTIME_ENVIRONMENT` e `HARNESS_RUNTIME_TARGET`. Ambos são obrigatórios fora de workspace local. APP_ENV e DEPLOYMENT_ENV, quando presentes, também devem ser consistentes. O cadastro e esses sinais ajudam a detectar divergências. Eles não autenticam um recurso remoto.

Para mutação produtiva, o único avanço após as aprovações é `handoff`, assinado por human com `{"actor":"owner","digest":"DIGEST","operation":"write","resource":"alvo-1","ticket":"chg-1"}`. Ele registra a decisão e mantém `dispatch_authorized=false`. O executor bloqueia conexão produtiva e exclusões. A autorização e a execução da mudança no destino ficam sob os controles humanos externos. Nunca conceda ao agente credenciais de escrita produtiva.
