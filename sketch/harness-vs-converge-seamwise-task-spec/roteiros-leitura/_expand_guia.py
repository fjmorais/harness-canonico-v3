#!/usr/bin/env python3
"""Insere seção de aprofundamento antes da revisão e renumeria o fecho."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent

BLOCKS: dict[str, str] = {
    "01-converge.md": """
:::secao aprofundamento
num: 05
toc: Aprofundamento
kicker: Leitura lenta
cor: silver
titulo: Três confusões que o Converge existe para evitar.
intro: Vale pausar aqui. Estas confusões aparecem em qualquer time que usa agente sem fronteiras.

:::imagine
cor: silver
cena: Três pessoas olham a mesma conversa. Uma acha que o plano já foi aprovado porque “ficou bonito”. Outra acha que pode codar porque “o agente disse que entendeu”. A terceira acha que está tudo fechado porque “passou num teste”. Nenhuma das três conferiu o recibo certo.

:::conceito
fonte: converge
p: **Confusão 1 — conversa vira contrato.** O Converge parte do princípio de que texto persuasivo não substitui artefato. Por isso existem gates com nomes estáveis e recibos no workspace. Quando você lê sobre `CHECK_CONSENSUS` ou `PASS_PRE=MISSING`, pense: “isso é um estado que outra pessoa ou outro comando pode verificar sem reler o chat”.
p: **Confusão 2 — planejar vira autorizar.** O Seamwise pode entregar um plano revisado. Isso não significa que cada folha de trabalho já pode ser executada. O Converge registra explicitamente que a composição não autorizou despacho. A passagem seguinte pertence ao Task-Spec e ao selo humano.
p: **Confusão 3 — executar vira aceitar.** Um loop de issue pode terminar com eval verde e pull request. Settlement e aceite formal continuam sendo categorias diferentes. O coordenador organiza a jornada; não declara sucesso de negócio sozinho.
p: Por isso o Cockpit é só leitura: observar ajuda, mas observação não deve ser confundida com permissão. O humano continua dono de aceitar a topologia antes de a máquina descer demais.
p: Quando você comparar o Converge com o harness canônico, lembre: o Converge nasceu para **orquestrar motores que já existem**. O harness nasceu para **propagar um método de trabalho**. Os dois podem inspirar um ao outro sem ocupar o mesmo lugar.

:::caso
fonte: converge
p: Na jornada composta, materializar tasks deixa folhas ainda sem `signed_off`. Só o carimbo do Task-Spec muda isso. Se você esquecer essa ordem, vai achar que “já existem tasks” quando na verdade ainda faltam autorizações.
p: A barreira do pass 4 existe porque depois dela a máquina ganha ritmo. Objeção sem dono é um estado válido: significa “ainda não fechamos o desenho”. Pular essa conversa transforma velocidade em risco.
p: O modo guiado (`CONTINUE`, `EXPLAIN`, `INSPECT`, `PAUSE`) existe para humanos que aprendem enquanto descem. Ele não cria um atalho que dispense gate. Ensinar e sequenciar andam juntos.
p: Instalar Converge, Seamwise e Task-Spec em portas separadas reforça a lição: você monta a linha de produção peça a peça, com versões pinadas, em vez de baixar um pacote opaco que mistura papéis.

:::leve
cor: silver
frase: **Coordenar bem é tornar visível qual decisão ainda falta — antes de alguém chamar isso de “pronto”.**
""",
    "02-seamwise.md": """
:::secao aprofundamento
num: 05
toc: Aprofundamento
kicker: Leitura lenta
cor: silver
titulo: Por que “cortar em tasks” cedo demais engana.
intro: Task pequena demais ou no lugar errado esconde dependência e dono.

:::imagine
cor: silver
cena: Alguém lista dez tarefas genéricas: “criar API”, “ajustar banco”, “atualizar front”. Parece organizado. Mas ninguém sabe qual costura do sistema cada item toca, quem aprova o desenho, nem o que precisa terminar antes.

:::conceito
fonte: seamwise
p: O Seamwise atrasa a forma final de task de propósito. Primeiro ele pergunta **onde o sistema se parte em responsabilidades**. Só depois projeta unidades menores ligadas a essas partes.
p: Swimlane não é “equipe bonita no slide”. É um dono coerente de um pedaço de entrega. Perna é um degrau observável dentro dessa faixa. Dependência entre pernas vira ordem explícita, não suposição no stand-up.
p: A revisão humana no meio não é cerimônia. É o momento em que alguém diz: “sim, esta topologia reflete o sistema que temos”. Sem isso, o compile produziria um JSON bonito, mas semanticamente frágil.
p: `status` que reconstrói projeções protege contra “arquivo no lugar certo com conteúdo errado”. Integridade não é só presença de arquivo; é correspondência entre o revisado e o que está no disco.
p: Skills de chat associadas ao Seamwise **propõem**; não **revisam**. Essa frase pequena evita que o modelo se trate como aprovador.

:::caso
fonte: seamwise
p: Se a receita muda, o token `SOURCE_CHANGED` impede que um plano antigo continue valendo como se nada tivesse acontecido. Em projetos reais, requisitos mudam o tempo todo; o mecanismo evita autorização fantasma.
p: Códigos de saída diferentes (falta decisão, contrato inválido, conflito) ajudam quem opera a resposta certa: pedir revisão, corrigir entrada ou parar por integridade — em vez de “tentar de novo no chat”.
p: Quando o Converge chama o Seamwise de fora, a interoperabilidade fica explícita: decomposição é um serviço com contrato, não um bloco interno opaco.
p: A nota sobre patch de aposentadoria no outro repositório serve de alerta: **intenção futura no código não muda o papel vigente** que você estuda hoje.

:::leve
cor: silver
frase: **Boa decomposição descreve o sistema; má decomposição descreve apenas uma lista de desejos.**
""",
    "03-task-spec.md": """
:::secao aprofundamento
num: 05
toc: Aprofundamento
kicker: Leitura lenta
cor: silver
titulo: O contrato protege quando ninguém está olhando o chat.
intro: Execução autônoma só é segura com cerca explícita e aceite separado.

:::imagine
cor: silver
cena: Um robô de limpeza recebe um mapa da sala, tempo máximo e checklist de “sala limpa”. Ele não decide entrar no escritório vizinho só porque viu poeira lá. O contrato limita onde pode ir e como provar que terminou.

:::conceito
fonte: taskspec
p: Task-Spec existe porque **delegação sem limite vira surpresa**. Outcome diz o que muda no mundo. Paths graváveis dizem onde pode escrever. Dependências dizem o que precisa estar pronto. Evals dizem como testar. Orçamento diz quando parar.
p: O selo liga autorização à revisão exata. Alterou texto relevante, alterou contrato. Isso impede o clássico “mas era só um detalhe” depois que algo quebrou em produção.
p: Supervisor no aceite não é burocracia: é reconhecer que quem executa tem incentivo para declarar vitória cedo. Terceira pessoa olha evidência com outro incentivo.
p: TaskMesh dá autonomia operacional **dentro** da cerca. Paradas por selo obsoleto, escape de escopo ou falta de enforcement são features, não bugs — significam que o contrato foi respeitado mesmo sob pressão.
p: Decomposição nativa no candidato 3.10 mostra convergência de vocabulário com Seamwise, mas **vocabulário igual não funde autoridade**. Converge 0.2.0 ainda pina 3.8.0; o estudo trata versões como fatos distintos.

:::caso
fonte: taskspec
p: Objeção aberta no caminho de decomposição é resultado válido. Forçar “aceite” só para destravar prepare corrompe o contrato downstream.
p: Receita resolvida antes do selo protege quem autorizou ontem de uma biblioteca que mudou amanhã. Em times longos, isso evita retrabalho político.
p: Demo descartável no repositório do Task-Spec existe para mostrar tokens como `PLAN=VALID` e `ACCEPTED=1` — estados legíveis, não narrativa.
p: Trabalho pequeno pode nascer direto numa task atômica quando a intenção já está clara. Task-Spec não obriga sempre a iniciativa grande; obriga sempre **contrato claro**.

:::leve
cor: silver
frase: **Contrato bom deixa explícito o que pode dar errado antes de dar errado.**
""",
    "04-harness-canonico-v2.md": """
:::secao aprofundamento
num: 05
toc: Aprofundamento
kicker: Leitura lenta
cor: silver
titulo: O canônico é um ecossistema de freios complementares.
intro: Nenhum kernel sozinho responde “está tudo certo?”.

:::imagine
cor: silver
cena: Uma cidade tem semáforo, placa, câmera, fiscalização e processo de licença. Nenhum substitui o outro. Motorista que só obedece placa quando vê câmera ainda pode ser multado por outro mecanismo.

:::conceito
fonte: harness
p: **agent-policies** pergunta: “este comando shell é destrutivo demais?”. **evidence-gate** pergunta: “esta task cumpriu critérios com log e manifesto?”. **fluxo-events** pergunta: “o que aconteceu no fluxo, para ver depois?”.
p: **memory-gate** guarda lições aprovadas para a próxima sessão. **context-builder** entrega o pacote certo para a fase. **eval-gate** compara expectativa pinada. **budget-gate** avisa sobre tempo e turnos.
p: **reliability-gate** pergunta se um passo ficou pendente no Dev Loop ou no fluxo. **canonical_data_check** entra quando o perfil de engenharia de dados pede. Cada um tem escopo; misturar escopos cria falsa sensação de segurança.
p: O SDD organiza **quando** pensar em ideia, requisito, desenho, build e ship. Dev Loop organiza **tarefa pontual** sem substituir o slug inteiro. Confundir os dois circuitos gera método incompleto ou burocracia no lugar errado.
p: Handoff entre fases é texto estruturado. Útil, mas diferente de digest de artefato ou selo HMAC. Essa diferença importa na comparação com o trio.

:::caso
fonte: harness
p: Brainstorm no tronco git é hard-stop: método SDD nasce isolado em branch. Isso é governança humana + instrução de agent, não token `PRE=MISSING`.
p: Install Plan confirmado evita copiar harness no escuro. `KEEP` em seed preserva estado local do filho — respeito a quem já rodou gates uma vez.
p: Adversarial judge e eval-judge são consultivos no desenho atual: ajudam a pensar, não substituem aceite mecânico de task ou selo de revisão.
p: Espelho Claude/Cursor mantém o método reconhecível onde a pessoa trabalha. Propagação dupla reduz “funciona só num IDE”.

:::leve
cor: silver
frase: **Harness forte é rede de perguntas especializadas, não um botão único de “aprovar tudo”.**
""",
    "05-comparacao.md": """
:::secao aprofundamento
num: 05
toc: Aprofundamento
kicker: Leitura lenta
cor: silver
titulo: Tabela mental para conversas difíceis.
intro: Use estas linhas quando alguém pedir “só unificar tudo num pacote”.

:::imagine
cor: silver
cena: Quatro especialistas entram numa reunião. Cada um traz um tipo de evidência: currículo, planta, ordem de serviço, cronograma integrado. Unificar os papéis numa pessoa só parece mais rápido — até o primeiro erro caro.

:::conceito
fonte: comparacao
p: Pergunta **“quem decompõe?”** → Seamwise (ou decomposição nativa opt-in em Task-Spec 3.10, com ressalva de versão). Pergunta **“quem autoriza execução?”** → Task-Spec com selo. Pergunta **“quem sequencia motores?”** → Converge. Pergunta **“quem propaga método?”** → harness canônico.
p: Pergunta **“o que prova task feita no canônico?”** → evidence-gate + `/validar`. **“O que prova task aceita no Task-Spec?”** → AcceptanceRecord e supervisor. Mesma palavra “prova”, objetos diferentes.
p: Pergunta **“o que mostra fluxo?”** → fluxo-events / Cockpit. **“O que bloqueia shell destrutivo?”** → agent-policies. Observar ≠ bloquear ≠ aceitar.
p: Instalador único do harness responde distribuição. Três instaladores do trio respondem pin de motor. Comparar os dois como se fossem a mesma pergunta leva a decisão errada.
p: Versão 3.8.0 versus candidato 3.10.0: trate como **duas fotografias**. Não construa plano assumindo que o Converge já abraçou 3.10.

:::caso
fonte: comparacao
p: Recibo com `dispatch_authorized: false` é exemplo de honestidade de fronteira: o sistema admite o que ainda não pode acontecer.
p: Seamwise com `materializes_tasks: false` evita que compile vire despacho disfarçado.
p: Canônico sem TaskPlan/HMAC não é “atrasado”; é **outro produto** com outro objetivo. Comparar como se faltasse feature ignora o propósito.
p: Este sketch fecha em estudo: a tabela serve para entender, não para mandar implementar kernel amanhã.

:::leve
cor: silver
frase: **Comparação boa alinha pergunta, autoridade e evidência — na mesma linha.**
""",
    "06-como-aproximar.md": """
:::secao aprofundamento
num: 05
toc: Aprofundamento
kicker: Leitura lenta
cor: silver
titulo: O que ficar “parecido” significa neste estudo.
intro: Você pediu material de leitura, não mudança no canônico. Esta seção fixa o limite.

:::imagine
cor: silver
cena: Você estuda arquitetura de pontes lendo plantas e relatórios. Aprender sobre pilares não obriga você a construir uma ponte no quintal. O estudo muda sua visão; a obra é outra decisão.

:::conceito
fonte: aproximacao
p: **Característica inspiradora 1:** tabela publicada de quem decide o quê. Mesmo num sketch, nomear papéis já evita misturar planejamento com autorização.
p: **Característica inspiradora 2:** sequência derivada de artefato. Não é copiar `cvg next`; é entender por que “próximo passo” deve olhar o disco.
p: **Característica inspiradora 3:** barreira humana antes de build automático. Design aceito por dono ≠ tarefas soltas na fila.
p: **Característica inspiradora 4:** observador sem caneta. Cockpit e `live.html` são úteis quando ninguém confunde painel com gate.
p: **O que não entra neste estudo:** importar Seamwise/Task-Spec/Converge para dentro do install, fundir decomposição e selo, ou prometer condutor implementado. O grill foi interrompido exatamente para não transformar leitura em roadmap de código.

:::caso
fonte: aproximacao
p: Se um dia alguém implementar algo, a tabela de autoridade deveria vir **antes** do kernel — lição do próprio arquivo 06 original. Este guia HTML repete a lição sem abrir projeto de implementação.
p: Pin 3.8.0 versus 3.10.0 continua sendo decisão dos repositórios de origem, não tarefa do leitor deste material.
p: `/install-harness` continua sendo a resposta certa para “como o filho recebe método”. Motores externos continuam sendo resposta separada para “como desço até task selada”.
p: Ler os seis HTML nesta pasta, na ordem 01→06, substitui tentar memorizar comandos. Relações importam mais que sintaxe.

:::leve
cor: silver
frase: **Estudar o trio serve para enxergar o canônico com lentes novas — não para fundi-los num só produto.**
""",
}


def main() -> None:
    for name, block in BLOCKS.items():
        path = ROOT / name
        text = path.read_text(encoding="utf-8")
        marker = "\n:::secao revisao\n"
        if ":::secao aprofundamento" in text:
            continue
        if marker not in text:
            raise SystemExit(f"marker missing in {name}")
        text = text.replace(
            marker,
            block.rstrip() + "\n\n:::secao revisao\n",
        )
        text = text.replace(
            "\nnum: 05\n toc: Revisão".replace(" ", ""),
            "\nnum: 06\n toc: Revisão".replace(" ", ""),
        )
        # fix revisao num only in revisao section
        parts = text.split(":::secao revisao\n", 1)
        if len(parts) == 2:
            head, tail = parts
            tail = tail.replace("num: 05", "num: 06", 1)
            text = head + ":::secao revisao\n" + tail
        path.write_text(text, encoding="utf-8")
        print(f"expanded {name}")


if __name__ == "__main__":
    main()
