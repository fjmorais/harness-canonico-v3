# Desenho implementado na cópia de desenvolvimento

Destino humano declarado como produção. Escopo da entrega restrito ao código local e a testes temporários. Nenhuma permissão de alteração do ambiente produtivo.

## Componentes

- `config/factory/contracts.py` valida o cadastro, calcula a recomendação e compila o plano. Cada fronteira tem um responsável. O grafo ordena escritores de um mesmo arquivo.
- `config/factory/engine.py` deriva a próxima ação dos artefatos e das decisões. No modo B, a revisão do plano e a liberação de cada tarefa são atos separados. Mudanças no plano invalidam a liberação.
- `config/factory/store.py` serializa mudanças em SQLite e confere a versão do estado depois do diálogo humano. Uma reserva dura 15 minutos. A prova do evidence-gate usa o identificador da tentativa. A revisão exige identidade declarada diferente do executor.
- `python3 -m config.factory` expõe o protocolo por JSON. O cliente deve conferir o destino efetivo, isolar o trabalho e aplicar as permissões fora do coordenador.
- `/install-harness` distribui política, instruções, skill, CLI e guia. O estado pertence ao filho.

## Limites de confiança

O cadastro é informação administrada pelo projeto. O processo local não autentica pessoas, inspeciona infraestrutura remota, inicia bots nem cria isolamento de sistema operacional. A proteção de produção impede a reserva de contratos declarados de escrita e exclusão na fila. É necessário restringir credenciais e os demais canais no destino. Não houve qualificação em clientes reais ou em produção.
