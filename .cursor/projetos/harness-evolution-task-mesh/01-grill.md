# Requisitos verificáveis da V3

A pessoa que dá a intenção informa o ambiente, o destino, o efeito pretendido, a classificação de dados, o risco e a autonomia. A recomendação de rota precede a confirmação. O fluxo completo é uma quarta opção. Uma escolha mais curta mantém segurança, revisão e evidência.

| Cenário | Resultado esperado |
|---|---|
| Ambiente ausente, desconhecido ou divergente no despacho | Trabalhos não são liberados |
| Escrita ou exclusão produtiva | Travar e encaminhar a uma pessoa fora do executor, sem credenciais produtivas |
| Intenção confirmada | Próxima fase derivada do estado persistido |
| Plano cíclico ou dois escritores concorrentes no mesmo caminho | Recusar e indicar correção |
| Replanejamento | Invalidar autorizações e exigir nova revisão conforme a política |
| Dois executores | Distribuir tarefas independentes e impedir resultado de reserva vencida |
| Falta de evidência, executor tentando se aprovar ou painel incompleto | Manter entrega aberta |
| Reinício do cliente | Recuperar a fase sem repetir o que foi aceito |
| Filho novo, existente e reinstalado | Instalar o protocolo e preservar conteúdo e estado do filho |

A integração inicial com agentes autônomos deve funcionar via JSON local, com teste de ciclo completo. Conectores específicos dependem de acesso às interfaces reais. O agente recebe contrato, devolve evidência e consulta a próxima ação. Nenhum cliente ganha autorização produtiva por executar o protocolo.
