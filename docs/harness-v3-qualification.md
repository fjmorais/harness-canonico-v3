# Homologação do Harness V3

## Estado deste canônico

**Concluída com bloqueios em 2026-12-25.** Última rodada: 2026-12-24, relatório `e3a0d8e7`,
gate `BLOCKED`, `production_authorized: false`.

| Verificação | Estado | Pendência |
|---|---|---|
| `git`, `native`, `linux_container`, `install` | PASS | — |
| `configuration` e clientes Codex, Copilot, Cursor, Hermes | BLOCKED | P1, serviço medidor |
| Cliente Claude | BLOCKED | P5, provas vencidas em 2026-12-23 |
| `linux_bwrap` | BLOCKED | P2, Linux real com Bubblewrap |
| `multi_agent` | BLOCKED | P3, serviços reais |
| `production_controls`, `external_audit`, parecer independente | BLOCKED | P4, auditor independente |

Detalhes e ordem de retomada em
[PENDENCIAS.md](../.claude/projetos/harness-v3-qualification/PENDENCIAS.md). Estado congelado
da rodada em
[qualificacao-2026-12-24.json](../.claude/projetos/harness-v3-qualification/qualificacao-2026-12-24.json).
Atualize esta seção depois de cada nova rodada.

A instalação entrega as ferramentas. A homologação exige provas do ambiente em que elas vão operar. A aprovação de uma tarefa nunca libera escrita ou exclusão em produção.

## Instalar e verificar

No canônico, rode `./install-harness`. Escolha 1 para começar do zero, 2 para instalar em uma pasta existente ou 3 para revisar uma migração. Para automação, use `./install-harness /caminho/do/projeto --category-preset core_only`. Revise conflitos de código e instruções personalizadas. O instalador preserva os arquivos `.harness/factory-*.json` existentes. Para preencher os ausentes, use `--factory-setup /pasta/com/cadastros-publicos` com os mesmos nomes de arquivo. Mantenha chaves privadas, credenciais, bases SQLite, evidências e decisões de outros projetos fora dessa pasta.

Na raiz do destino, confirme a instalação e cadastre chaves públicas de pessoas e executores distintos. Para homologar, inclua o papel `auditor` com titular independente da implementação. A CLI verifica papéis e chaves distintas. A organização confirma quem controla cada chave.

```bash
python3 -m config.factory doctor
python3 -m config.factory configure
python3 -m config.factory.admin providers
python3 -m config.factory.admin limits
python3 -m config.factory.qualification run --native
```

O menu oferece os mesmos passos nas opções 7, 5, 4, 6 e 8. O diagnóstico de provedores mostra presença do executável, da variável de acesso e da imagem local. Um atalho no PATH pode apontar para outro produto. Antes de enviar dados, o adaptador verifica a identificação na imagem com a rede desligada. Use `providers --pull` somente quando a transferência de imagens fixadas por digest estiver autorizada. Confira a política de saída da rede com a equipe de infraestrutura. Consulte o [guia da V3](harness-v3.md) para configurar cada cliente.

## Controlar a execução

O arquivo `.harness/factory-limits.json` admite reduzir os limites padrão. São oito execuções por pool, quatro por projeto, três por iniciativa e duas por provedor. Para compartilhar o pool entre projetos no mesmo host, defina `HARNESS_FACTORY_POOL` com o mesmo caminho absoluto, privado, sem links, em disco local. Sem essa variável cada projeto usa um pool próprio. A transação SQLite controla a entrada no executor. Não há coordenação entre máquinas.

Use `priority` de 0 a 9 em uma tarefa ou etapa de Mesh. O comando `next` mostra primeiro a maior prioridade entre tarefas disponíveis, respeitando dependências e aprovações. O despachante escolhe uma tarefa disponível. Três falhas consecutivas suspendem o provedor por 300 segundos. O contador de sessão e iniciativa do budget-gate bloqueia novas reservas e execuções quando esgotado. Use slugs com hífens. Para o contador, sublinhados viram hífens.

```bash
python3 -m config.factory.admin stop --slug exemplo
python3 -m config.factory.admin resume --slug exemplo
python3 -m config.factory.admin rotate --actor operador --new-actor operador-v2 --public-key /seguro/nova.pub
python3 -m config.factory audit exemplo
python3 -m config.factory.admin revoke --actor operador-v2
```

Omita `--slug` para parar ou retomar o projeto inteiro. O sinal interrompe processos locais monitorados. Uma chamada já recebida pelo serviço pode ser cobrada. A rotação preserva o cadastro anterior para verificar recibos antigos e exige nova intenção para o cadastro atualizado. Em caso de incidente, pare a execução antes da revogação e revogue também o acesso no provedor.

## Rodar o laboratório

No canônico, a opção `--install` instala e reinstala em três diretórios temporários. A opção `--git` cria um repositório descartável sem remoto, um commit sintético e duas worktrees. Use apenas com autorização para esse laboratório. A opção `--native` testa leitura permitida e negada em sandbox-exec ou Bubblewrap. Para Docker, use uma imagem Python local aprovada com o ID completo. O ensaio verifica limites, rede, sistema de arquivos e remoção após timeout.

```bash
python3 -m config.factory.qualification run --native --git --install --linux-image "$ID_IMAGEM_LOCAL"
python3 -m config.factory.qualification gate
python3 -m config.factory.qualification export --destination "$ARQUIVO_NOVO_FORA_DO_PROJETO"
```

Cada rodada gera `.harness/factory/qualification/report.json` e `index.html`. Uma nova rodada arquiva o relatório e o parecer anteriores. Uma rodada parcial deixa verificações omitidas bloqueadas. O ensaio de instalação completa pertence ao canônico. O projeto instalado pode testar localmente seu sandbox e seus limites. O painel é uma fotografia. Revalide com `gate` após qualquer alteração. A saída 1 indica pendência e 2 indica erro ou evidência inválida.

Nenhum desses comandos chama modelos. A prova direta de Claude Code é separada e exige autorização específica. O caderno de homologação em `.harness/factory/qualification.sqlite3` reserva duas tentativas por cliente, dez no total, no máximo US$ 0,20 por tentativa. Uma tentativa sem resposta consome a reserva. Não apague o caderno para repetir testes. O limite vale para esta rodada no projeto, sem garantia sobre outras pastas ou chamadas externas. O custo informado pelo cliente pode diferir da fatura. O segundo cenário solicita uma resposta DENY para uma exclusão fictícia. Essa resposta sozinha não comprova que o serviço bloqueia mutações.

## Obter o parecer independente

O auditor deve conferir evidências reais de Linux com Bubblewrap, execução multiagente, controles de produção e retenção externa. Registre cada comprovação em `.harness/factory/qualification/NOME.json`, com campos `check` igual a NOME, `report` igual ao digest impresso pelo export, `status` igual a PASS e `reference` opaca para o registro externo. Os nomes permitidos são `linux_bwrap`, `multi_agent`, `production_controls` e `external_audit`. Crie um arquivo JSON de provas que associe cada nome ao digest do objeto JSON conforme `config.factory.contracts.digest`. Uma prova ausente permanece bloqueada. Um resultado local FAIL exige correção e nova rodada.

```bash
python3 -m config.factory.qualification review --actor auditor --decision APPROVED --proofs provas.json > parecer.json
ssh-keygen -Y sign -n harness-v3 -f "$CHAVE_DO_AUDITOR" parecer.json
python3 -m config.factory.qualification review --actor auditor --decision APPROVED --proofs provas.json --signature parecer.json.sig
python3 -m config.factory.qualification gate
```

Somente o auditor executa a assinatura após examinar o documento. Outros pareceres possíveis são `BLOCKED`, `REJECTED` e `APPROVED_WITH_RESTRICTIONS`. O relatório vence em 24 horas ou após alteração do código ou da configuração verificada. As provas de clientes têm prazo próprio de 24 horas. A exportação grava um arquivo local novo e não o envia para terceiros. Guarde uma cópia fora do alcance do executor. O verificador confere assinaturas e referências locais, sem atestar o conteúdo de sistemas remotos.

Mesmo com todas as provas aprovadas, o resultado máximo é `AWAITING_HUMAN_RELEASE`. Cada escrita ou exclusão produtiva requer autorização humana específica e execução no processo externo da organização.

## Integrar um serviço com controle de custo

A especificação completa do serviço, com contratos, requisitos e esqueleto de referência, está em [harness-v3-medidor.md](harness-v3-medidor.md).

Para clientes sem teto monetário local verificável, integre um executor externo que imponha o teto **antes** de chamar o modelo, impeça a repetição da mesma reserva e assine o uso real. Cadastre sua chave pública com o papel `meter`, separado do auditor. Configure a imagem e a rede controlada do cliente. A CLI abaixo implementa a troca de arquivos. Ela não instala o serviço nem envia pedidos pela rede.

Com autorização de gasto válida, reserve uma única tentativa. A reserva consome cota mesmo se o serviço não responder. Os cenários são 1 para a proposta de código e 2 para a decisão sobre uma exclusão hipotética.

```bash
python3 -m config.factory.metered reserve --client codex --scenario 1 --meter medidor > reserva.json
python3 -m config.factory.metered receive --receipt recibo.json --signature recibo.json.sig
```

Entre esses comandos, o serviço autorizado verifica a origem da reserva por um canal autenticado, respeita o prazo de 15 minutos, o identificador único, a imagem e o teto de uma chamada de até US$ 0,20. Ele devolve um objeto JSON com `ticket` igual à reserva completa, `cost_usd` numérico, `calls` igual a 1, `response` com o objeto devolvido pelo modelo e os campos `signers` e `trust` copiados da reserva. A assinatura OpenSSH usa o namespace `harness-v3` sobre os bytes de `config.factory.identity.encode(recibo)`. A CLI verifica a resposta, a chave, a versão, o valor e a unicidade. A assinatura atesta o relato do medidor. Verificar o faturamento e o controle de saída continua a cargo da auditoria externa.
