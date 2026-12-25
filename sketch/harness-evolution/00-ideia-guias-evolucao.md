# Ideia — guias HTML da evolução dos anéis

## Ideia

Publicar, em `sketch/harness-evolution/`, guias de leitura (perfil `leitura-dark-factory`) que
mostram **por que** cada anel estava classificado baixo ou parcial no quadro de evolução e
**por que a classificação era baixa**, **como subiu** (antes/depois + trecho citado) e **no disco**
(paths + código) — para estudo antes de abrir o repositório inteiro.

## Tipo

Documentação / estudo — sketch no canônico, sem produto filho.

## SI Assessment

Nível **a** — só metadados de engenharia; snippets sem PII; ADRs e contratos públicos.

## Escopo

- Loops 1–3, 5–7 (memória, contexto, avaliação, governança, ferramentas, confiabilidade).
- Loop 4 (custo): anel **ausente** na classificação apesar do kernel existir — explicar.
- Orquestração: já forte em setembro — **não** entra nesta série (ver master class cap. 01).

## Fora de escopo

- Implementar Loop 8 (ontologia).
- Ligar policies no Azure DevOps (humano + playbook).
- Copiar HTML para `/install-harness`.

## Fontes

- `sketch/harness-evolution/plan.md`
- `sketch/harness-evolution/INVENTARIO-E-EVOLUCAO-HARNESS.md`
- ADRs e `config/*` citados em cada guia.

## Próximo passo

Abrir os guias em `html/00-indice-evolucao.html` e seguir a ordem dos loops.
