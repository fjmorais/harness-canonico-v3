# Fronteiras de execução

A referência operacional é [docs/harness-v3.md](../../../docs/harness-v3.md). A implementação é nativa em config/factory. A decisão humana inicial define ambiente, efeito e autonomia. Uma reserva de execução com prazo identifica uma tentativa. O executor pode entregar uma proposta isolada, sem escrever o resultado na árvore original.

## Plano e autoridade

O planejador assina as tarefas, os testes e os vínculos de entrada. Uma alteração de estado torna desafios anteriores obsoletos. No modo B a liberação exige aprovação humana do plano e de cada tarefa. O papel worker não pode assinar aceite. O painel exige três identidades separadas. Para envio de SI C ou D por uma rede externa, a decisão exige coassinatura humana. Para mutação produtiva, handoff registra o encaminhamento externo sem liberar credenciais ou despacho.

## Controles que dependem do operador

A equipe protege o cadastro público e o diretório de estado. A assinatura comprova posse de chave. A correspondência entre chave e pessoa depende do cadastro. Os sinais de ambiente precisam vir do executor e da configuração real do destino. O operador mantém a política de saída de rede fora do processo. A validação local não comprova permissões do ambiente remoto.

## Cenários de qualificação

| Área | Prova e limite |
|---|---|
| 164 | macOS com sandbox-exec real. Leitura interna autorizada e leitura de arquivo vizinho recusada. A prova local do manifesto cobre também a recusa de entradas de credenciais. A opção Git e o backend Linux não foram executados. |
| 165–167 | Ed25519 com chaves efêmeras, coassinatura, troca de ator, assinatura antiga, alteração de recibo e auditoria. |
| 168–169 | Divergência de ambiente, quatro autonomias, produção simulada, decisão humana assinada sem despacho. |
| 170–171 | Concorrência, dependências, vencimento, aceite individual e painel. |
| 172–173 | Adaptadores Claude Code, Cursor, Codex, Copilot e Hermes. Testes com transporte simulado. Nenhum pedido a modelos externos. A ajuda do cursor-agent do host se apresentou como Grok Build. |
| 174–176 | Launcher Bash, instalação limpa, migração de manifesto V2, preservação de estado e contrato assinado no filho. Prova ponta a ponta local com reserva, execução isolada, submissão, aceite e auditoria de oito recibos. |
