# ADR 010 — Governance reforçada (severidade pr)

- **Status:** Aceita
- **Data:** 2026-10-12
- **Decisores:** mantenedores do Agent Harness Canônico
- **Contexto:** ship `governance-reforcada` (PRD `02-prd.md`, harness `03-harness.md`)

## Contexto

Os freios do canônico são locais. O matcher só tinha `deny` e `ask`. Não havia
regra para Airflow de produção, escrita no Unity Catalog nem push direto no
tronco. A §1.3 já dizia que isso não é branch protection.

## Decisão

1. O kernel `agent-policies` ganha a severidade `pr`. Precedência: `deny`,
   depois `pr`, depois `ask`, depois `allow`.
2. `pr` bloqueia na sessão, com mensagem de pull request, e ignora
   `HARNESS_ALLOW_DESTRUCTIVE`. O `deny` antigo conserva o bypass auditado.
3. Famílias `airflow` e `databricks-uc` entram no núcleo e só disparam com a
   marca do perfil. Sem marca, o comando passa.
4. A skill `pii-scan` olha o diff preparado para commit. Não é git hook.
5. O playbook em `docs/governance-playbook.md` ensina o humano a ligar três
   policies no Azure DevOps e no GitHub. O agente não chama API de portal.
6. A §1.3 nomeia freio local, playbook e remote aplicado. Remote aplicado só
   depois de confirmação humana. Este ADR não afirma que o remote deste
   repositório está protegido.

### WON'T deste loop

- Tag `prod-*`
- API de portal
- Pipeline obrigatório e code owners
- Gitleaks, telefone, nome, endereço e IP no scan
- Agent “policy officer”
- Fundir evidência, fluxo e entregas num arquivo só

## Consequências

- Quem remove o hook ou usa `--no-verify` ainda contorna o freio local.
- `git push origin HEAD`, sem a palavra `main` ou `master`, não casa o padrão.
  A policy do portal é o que segura esse caso.

## Impacto em SI/LGPD

O canônico deste loop permanece SI nível a. A skill mascara CPF e e-mail e
não grava o valor cru. Não há `[AVISO_LGPD]` nem `rules/pii.md` por causa
deste SDD.
