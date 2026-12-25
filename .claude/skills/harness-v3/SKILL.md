---
name: harness-v3
description: Recebe uma intenção e recomenda Vibe Coding, Dev Loop, SDD ou Mesh. Use para iniciar, despachar ou retomar tarefas da fábrica V3 com autonomia e aceite controlados.
---

Leia `docs/harness-v3.md`. Para instalação, validação, conformidade e o passo a passo por modo de autonomia, use `docs/harness-v3-guia.md`. Para fábrica com agentes em worktrees no Orca, use `docs/harness-v3-orca.md`. Com Grok Build ou Hermes, use `docs/harness-v3-grok-build.md` ou `docs/harness-v3-hermes.md`. Nos três, o agente chama a V3 por `scripts/v3-agente`, que só assina com a chave do próprio ator. Pergunte primeiro pelo ambiente real e o identificador do destino, efeito, SI, escopo, risco e autonomia. Use identificadores opacos. Execute `python3 -m config.factory propose SLUG @intencao.json` e apresente a recomendação. Peça que a pessoa confirme a rota no terminal. Não simule uma decisão humana.

Consulte `python3 -m config.factory next SLUG` após cada passo. Em Mesh, descreva fronteiras, responsáveis, entregas, dependências e arquivos antes de propor o plano. Registre requisitos, desenho e revisão em arquivos distintos. Reserve somente tarefas disponíveis. Siga os gates de qualidade e evidência do projeto. O executor não aceita a própria entrega. Pare se faltar confirmação ou controle de escopo. Mutações em produção seguem somente para decisão e execução humanas externas.

Execute `python3 -m config.factory doctor` antes de iniciar. Se faltarem chaves públicas, oriente o responsável a executar `configure`. Nunca solicite uma chave privada. Para uma ação protegida, gere `--challenge` e solicite a assinatura do titular. Toda decisão é vinculada à versão do estado. Um desafio vencido exige nova revisão. Nunca simule uma assinatura humana.

Na rota Mesh use `compile` para verificar a receita antes de propor o plano. Para execução isolada exija `runtime` e as entradas exatas. Respeite o sinal de ambiente observado e o prazo da reserva. Use `execute`, `submit` e `audit` conforme o guia. Não copie automaticamente uma proposta para os arquivos do projeto. Em produção apenas encaminhe a decisão assinada ao responsável externo.

## Homologação da V3

Consulte `docs/harness-v3-qualification.md`. No destino, rode `python3 -m config.factory doctor` e confira os limites, cadastros e conflitos preservados. O menu 8 testa o isolamento local sem chamar modelos. Use `python3 -m config.factory.qualification gate` para conferir a homologação. Uma instalação concluída não concede acesso a produção. Chamadas externas exigem autorização e teto verificável.
