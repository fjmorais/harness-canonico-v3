# Como aproximar o canônico do trio

Recomendação de desenho. Nada aqui foi implementado neste turno. Nenhum código de produto dos três repositórios entra no canônico.

## Um instalador só, ou peças separadas?

**Um instalador só para propagar. Peças separadas para decidir.**

O canônico já tem a porta única certa: `/install-harness`. O humano vê o Install Plan, confirma, e o motor copia foundation mais as categorias que a stack (ou `--force-category`) pediu. Seed de estado fica `KEEP` no reinstall. Isso responde à pergunta operacional "como o filho recebe o método" melhor do que três cópias manuais.

O Converge já respondeu a outra pergunta, e a resposta dele é o oposto de um binário único. O `install.sh` projeta onze skills e não instala implementação de Task-Spec nem de Seamwise. A ordem de install no README é três portas: Task-Spec pinado, Seamwise pinado, Converge. Em runtime, `CVG_TASKSPEC_BIN` e `CVG_SEAMWISE_BIN` apontam para binários de fora. O compose recusa um Seamwise que anuncie `materializes_tasks` ou `dispatch_authority`. O recibo de composição grava `dispatch_authorized: false`. Só `taskspec gate --stamp` vira o selo.

Juntar Converge + Seamwise + Task-Spec num único instalador que também embute os três motores repetiria o desenho que o Seamwise 0.2.0 removeu (Task Pack dentro do compilador) e que o Converge 0.2.0 se recusa a restaurar. Capacidade duplicada eles toleram. Autoridade duplicada, não.

Desenho sugerido, se um dia o canônico ganhar essa característica:

1. `/install-harness` continua a única porta humana. Uma categoria nova, opt-in, projetaria skills de roteamento e o contrato do coordenador. Não venderia o código do Seamwise nem o do Task-Spec.
2. Os motores, se forem usados, permanecem instalados e versionados fora, chamados por binário público, com pin explícito. O pin do Converge lido aqui é Task-Spec 3.8.0. O clone ao lado é candidato 3.10.0. Um coordenador tem de declarar qual pin aceita, como o compose já faz ao exigir 3.8.x.
3. O filho pode instalar só o método canônico, sem a categoria do trio. Projeto que não desce até task selada não carrega mesh.

Inferência, marcada como tal: "um instalador" é a resposta certa para distribuição do harness. É a resposta errada para colapsar as três autoridades.

## Como garantir a ordem se o canônico for adaptado

Hoje a ordem do SDD é forte na prosa dos agents e forte num ponto mecânico estreito.

O ponto mecânico: `python -m config.context_builder render --phase N` chama `require_previous_handoff`. Fase 0 livre. Fase N>0 exige `HANDOFF.md` com `Fase:` igual a N−1. A ADR 016 diz que pular da fase 0 para a fase 2 sai 1. Com a fase ativa gravada, o hook nega tool fora da lista. Sem fase ativa, o hook permite.

Isso não equivale a `cvg next pre`. O handoff é texto com seções. Não é digest do artefato da fase. Quem não roda `render` não arma o hook. `fluxo-events` não bloqueia. O evidence-gate prova a task do build, não a sequência brainstorm → define → design. O `adversarial-judge` não é barreira: o invariante do eval-gate diz que o veredito não impede merge.

Para a ordem ficar com a característica do trio, o canônico precisaria de um condutor no mesmo estilo dos dois que já existem lá fora.

**Do Converge, a porta.** Um comando único, derivado do que está no disco do slug, imprime o próximo passo e um token (`NEXT` / `PRE=OK|MISSING`). Antes de um agent da fase N rodar de verdade, `pre N` sai 1 se a evidência da fase anterior não está no chão. A barreira humana fica no meio: nada de build (fase 3) enquanto o aceite do desenho não tiver dono, no papel do pass 4. Lane ou atalho não dispensa esse token. O README do Converge separa as duas coisas de propósito: evidência presente não é veredito; o `next` sequencia e o gate decide.

**Do Seamwise, a escada e o digest.** Estado num snapshot só (`stage_state`). A próxima ação é uma função pura desse snapshot. Compile (ou o equivalente: gerar tasks executáveis) recusa seguir sem recibo de revisão do digest atual. Receita alterada não reescreve plano já aceito em silêncio. Status reconstrói e falha se o artefato foi mexido.

**Do Task-Spec, o selo separado da materialização.** Gerar a task deixa `signed_off` falso. Validar estrutura não sela. Só um stamp explícito autoriza execução. Aceite é outro humano (supervisor), depois da evidência. Narrativa do executor não fecha a task.

O que já dá para reusar sem inventar kernel paralelo:

- Estender o critério de `require_previous_handoff` para exigir artefatos nomeados da fase anterior (não só a linha `Fase:`), no mesmo CLI `context_builder`. Assim a escada mora num lugar que o canônico já chama no enter da fase.
- Manter o evidence-gate como o "aceite da task" do build, análogo ao que o Task-Spec chama de acceptance record, sem fazê-lo virar o condutor das fases 0–2.
- Manter agent-policies como freio de shell. Ele não deve aprender a sequência do método; o Converge também não mistura cerca de path com a autoridade do selo.
- Tratar fluxo-events como o Cockpit: observação. Não promover `live.html` a gate.

O que faltaria, e hoje não está no código lido:

- token de máquina `PRE=MISSING` consultado pelo agent antes de editar a fase;
- barreira com objeção e dono, fail-closed, entre design e build;
- pin de motores externos e recusa se o motor reivindicar autoridade que não é dele;
- selo da task distinto do manifesto de evidência. O manifesto prova que um comando rodou. O selo prova que um humano autorizou aquela revisão. São provas diferentes.

Enquanto isso não existir, a garantia real é: o humano invoca o agent certo, o agent obedece o hard-stop escrito nele, e o `render` recusa handoff da fase errada. Isso é ordem parcial. O trio, nos pontos lidos, é ordem em que o comando seguinte sai 1.

## O que copiar como característica

- Tabela de autoridade com uma dona por decisão, publicada, e teste que impede o pacote de embarcar o motor alheio (o Converge faz isso no npm e no compose).
- Skills como índice para o chat. A CLI como árbitro. Onze skills no Converge não substituem `cvg next`.
- Workspace com artefato por etapa (`cvg/docs`, `cvg/swimlanes`, `cvg/tasks`), descoberta previsível, path explícito vence.
- Revisão humana nomeada (`--reviewer` e `--reason`) antes de projetar trabalho executável.
- Executor sem autoaceite. Observador sem escrita.
- Pin de versão dos vizinhos, escrito no README e checado na composição.

## O que não colapsar num único binário

- Decomposição, selo e coordenação. O candidato 3.10 do Task-Spec já tem `decompose` com o vocabulário do Seamwise. O patch `tools/seamwise-retirement.patch` está não aplicado e diz para esperar a qualificação. Copiar essa fusão para o canônico agora criaria duas autoridades de topologia sem o corte que os autores ainda não deram.
- Install do método e install dos motores. `stack_map.json` propaga framework. Não é lugar de vendor de `taskspec` ou `seamwise`.
- Evidence-gate, eval-gate e HMAC. Um `expect` de eval offline não é selo de revisão. Um log de pytest não é `signed_off`.
- Dev Loop e descida SDD. O canônico já os separa. O `task-loop` do Converge é o análogo do loop de uma issue, não do ship do método.

## Riscos de misturar os três papéis

- **Autoridade dupla.** Se o mesmo comando decompõe e sela, o recibo de plano passa a parecer autorização. Os dois READMEs (Converge e Seamwise) tratam isso como o erro a evitar.
- **Versão torta.** Coordenar o clone 3.10 com um Converge que pina 3.8.0 faz o "mesmo" Task-Spec significar duas coisas. Qualquer adaptação tem de fixar um pin e recusar o outro.
- **Gate que o agent pode contornar.** Hard-stop só no markdown do agent falha quando outro agent, ou o humano, edita o arquivo da fase seguinte. O `pre` do Converge existe justamente para o runner autônomo chamar uma porta burra antes de começar.
- **Telemetria confundida com prova.** Emitir `agent_enter` não mostra que a fase anterior fechou. O cheatsheet de fluxo-events e o de evidence-gate já dizem que são ortogonais.
- **SI herdada sem pergunta.** Este sketch não fecha o assessment. Aproximar o canônico de um fluxo que grava identidade de reviewer (`--reviewer`) pode passar a ser dado pessoal. Isso só se decide depois da letra do humano.

## Passos seguintes sugeridos

1. O humano responde SI (a–d) e tipo (a–e). Sem isso o brainstorm não grava `00-ideia.md`.
2. Decidir se o alvo é só este estudo ou um SDD depois, em branch `feat/...`, com grill. A hipótese "outro / evolução do framework" continua hipótese.
3. Se houver SDD, escrever a tabela de autoridade no PRD antes de qualquer kernel: quem decompõe, quem sela, quem sequencia, quem aceita. Uma linha por decisão.
4. Prototipar o condutor como CLI de leitura do slug (token `PRE`), reusando `context_builder`, com teste que pular fase sai 1. Sem importar Seamwise ou Task-Spec.
5. Só então discutir categoria opt-in no `stack_map`. A categoria projeta skill e contrato. Não projeta os motores.
6. Deixar o patch de aposentadoria do Seamwise e o pin 3.8 versus 3.10 como decisão dos repositórios de origem. O canônico não resolve essa fusão por eles.
