# Padrão Icatu — Novo Process Template e Delivery Cycle Time

> Fonte: apresentação interna "Definições — Delivery Cycle Time" (Icatu Seguros).
> Uso interno. Este padrão **prevalece** sobre a orientação genérica do Microsoft Learn ao
> cadastrar, classificar ou mover work items nos boards da Icatu.
>
> Legenda: **[PDF]** = afirmado na apresentação. **[ADO]** = comportamento do Azure DevOps que
> sustenta o padrão; valide no process/projeto antes de automatizar. **[Uso]** = convenção
> observada nos boards da organização, fora da apresentação.

---

## 1. Discovery vs. Delivery [PDF]

| Fase | Objetivo | Estrutura |
|---|---|---|
| **Discovery** | Escolher onde investir a capacidade do time, mitigando riscos de valor, negócio, experiência e desenvolvimento. Ação conjunta de Produto, Design e Engenharia. | Outcome → Opportunity → Solution → Experiment |
| **Delivery** | Construir as soluções escolhidas no Discovery e colocá-las em Produção o mais rápido possível. | Backlog → Ready → **In Progress** → Done |

Atividades típicas dentro de **In Progress**: construção da infraestrutura, codificação, code
review, homologação e pentest. O intervalo In Progress é o **Delivery Cycle Time**.

Consequência prática: item que ainda está em Discovery (hipótese, experimento, levantamento sem
solução escolhida) **não** entra no Backlog de Delivery.

---

## 2. Etapas do board padrão [PDF]

| Etapa | Critério para o item estar aqui | Categoria de estado [ADO] |
|---|---|---|
| **Backlog** | Validado em Discovery e direcionado para Delivery. | Proposed |
| **Ready** | Devidamente estruturado; o time pode iniciar a construção. | Proposed |
| **In Progress** | Em construção: infra, codificação, validação, pentest etc. | **In Progress** |
| **Done** | Entregue **em produção**. | Completed |

Regras:

1. **Cycle Time** = tempo do work item na categoria de estado **In Progress**, em **dias
   corridos** (não dias úteis). [PDF]
2. O time **pode quebrar In Progress em várias colunas** no board (ex.: Infra, Dev, Code Review,
   Homologação, Pentest), desde que todas fiquem mapeadas para estados da categoria In Progress.
   [PDF] Coluna de espera dentro da construção (ex.: "Aguardando outro time") também conta no
   Cycle Time. [ADO]
3. **Done significa produção.** Item pronto em DSV/HML continua em In Progress. [PDF]
4. Ready não conta Cycle Time: estruturar o item antes de puxar não penaliza o indicador. [PDF]

### Mapeamento coluna → estado [ADO]

- Cada coluna do board é mapeada para um estado **por tipo de work item**
  (Board settings → Columns). Ao criar coluna nova dentro da construção, mapeie para um estado
  cuja categoria seja In Progress; nunca para um estado Proposed ou Completed.
- Estado novo é criado no process herdado (Organization settings → Process → tipo → States),
  escolhendo a categoria. Mudar categoria de estado altera o Cycle Time histórico: decida com o
  dono do processo.
- O widget **Cycle Time** e o Analytics calculam o tempo entre a primeira entrada na categoria
  In Progress e a entrada em Completed.

---

## 3. Tipos de work item [PDF]

| Grupo | Classe | Tipo | Use quando |
|---|---|---|---|
| **Planned Work** | Value | **Story** | Entrega de valor de negócio. |
| | Housekeeping | **Defect** | Correção em funcionalidade existente. |
| | Housekeeping | **Tech** | Dívida ou evolução técnica. |
| **Unplanned Work** | Toil | **Support** | Demanda de suporte a usuários. |
| | Toil | **Data Query** | Consulta de dados em produção. |
| | Incident Response | **Data Fix** | Correção de dados em produção. |
| | Incident Response | **Incident** | Tratamento de indisponibilidade. |

### Árvore de decisão para classificar

1. Está fora do ar ou degradado agora? → **Incident**.
2. O dado em produção está errado e precisa ser corrigido? → **Data Fix**.
3. Alguém pediu um levantamento ou consulta de dados de produção? → **Data Query**.
4. Um usuário pediu ajuda, acesso ou esclarecimento? → **Support**.
5. Uma funcionalidade existente não se comporta como deveria? → **Defect**.
6. É dívida técnica, upgrade, refactor, automação ou infra sem valor de negócio direto? → **Tech**.
7. Entrega valor de negócio perceptível? → **Story**.

Na dúvida entre planejado e não planejado: se entrou **sem estar no planejamento** do time,
é Unplanned. Não reclassifique toil como Story para "inflar" valor entregue.

### Hierarquia [Uso]

- Os boards da organização usam **Opportunity → Epic → User Story → Task**, **sem Feature**.
  A Opportunity do board corresponde à Opportunity do Discovery.
- "Story" do padrão corresponde ao tipo **User Story** do process. Task é filha da story e não é
  um tipo da taxonomia acima: não meça Cycle Time de entrega por Task.
- Trabalho Unplanned (Support, Data Query, Data Fix, Incident) **não** entra sob o épico de um
  projeto, para não contar toil no progresso da entrega.

---

## 4. Checklists

### Cadastrar um work item

- [ ] Tipo escolhido pela árvore de decisão da seção 3.
- [ ] Só entra no Backlog se já passou pelo Discovery (solução escolhida).
- [ ] Pai correto (Epic/Opportunity para Planned; fora do épico do projeto para Unplanned).
- [ ] Título diz o resultado esperado; descrição sem PII, sem segredo, sem connection string.

### Mover para Ready

- [ ] Critérios de aceite testáveis escritos.
- [ ] Dependências de outros times identificadas (tag ou link).
- [ ] O time consegue começar sem nova rodada de Discovery.

### Mover para In Progress

- [ ] Alguém está construindo **agora** (o relógio do Cycle Time começa aqui).
- [ ] Não empurrar para In Progress só para "reservar" o item.

### Mover para Done

- [ ] Está **em produção**. Pronto em DSV/HML ainda é In Progress.

### Configurar o board de um time

- [ ] Colunas Backlog, Ready, In Progress (quebrada ou não), Done.
- [ ] Todas as colunas da construção mapeadas para estados da categoria In Progress, em todos
  os tipos exibidos no board.
- [ ] Widget Cycle Time no dashboard do time, filtrado pelos tipos Planned e Unplanned
  separadamente.

---

## 5. Medir o Cycle Time [ADO]

### Widget

Dashboard → Add widget → **Cycle Time**. Configure o backlog/tipos e o período. Compare
Planned e Unplanned em widgets separados.

### Analytics (OData) — esqueleto

```text
https://analytics.dev.azure.com/{organization}/{project}/_odata/v4.0-preview/WorkItems?
  $filter=WorkItemType in ('User Story','Defect','Tech')
          and StateCategory eq 'Completed'
          and CompletedDate ge 2026-01-01T00:00:00Z
  &$select=WorkItemId,WorkItemType,Title,InProgressDate,CompletedDate,CycleTimeDays
```

- `{organization}` e `{project}` são placeholders. Autentique com a sessão do navegador ou
  token em variável de ambiente; **nunca** grave token no repositório.
- Os nomes dos tipos (`Defect`, `Tech`…) dependem do process herdado: confira em
  Organization settings → Process antes de rodar.

### WIQL — itens em construção agora

```sql
SELECT [System.Id], [System.WorkItemType], [System.Title], [System.BoardColumn]
FROM WorkItems
WHERE [System.TeamProject] = @project
  AND [System.State] IN ('In Progress')
ORDER BY [System.ChangedDate] DESC
```

Ajuste a lista de estados para **todos** os estados da categoria In Progress do seu process.

---

## 6. Antipadrões

| Antipadrão | Efeito | Correção |
|---|---|---|
| Item vai para Done quando termina em DSV | Cycle Time artificialmente baixo | Done só em produção |
| Coluna "Homologação" mapeada para estado Completed | Homologação fora do Cycle Time | Mapear para estado In Progress |
| Toil cadastrado como Story | Valor entregue inflado, toil invisível | Support / Data Query |
| Item puxado para In Progress e parado | Cycle Time alto sem trabalho real | Voltar para Ready ou marcar bloqueio |
| Experimento de Discovery no Backlog | Mistura Discovery com Delivery | Manter no Discovery até escolher a solução |
| Criar Feature | Fora da hierarquia da organização | Opportunity → Epic → User Story → Task |
