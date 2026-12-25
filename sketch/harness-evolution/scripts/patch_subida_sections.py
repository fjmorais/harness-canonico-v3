#!/usr/bin/env python3
"""OBSOLETO — secao subida já está em roteiros/*.md. Não execute."""
import sys

sys.exit("patch_subida_sections.py obsoleto; edite roteiros/ e rode build.py.")

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROTEIROS = ROOT / "roteiros"

SUBIDA_BY_FILE: dict[str, str] = {
    "loop-01-memoria-gate.md": """
:::secao subida
num: 02
titulo: Como subiu a classificação
sub: Do rascunho no chat ao kernel com prefetch, extract e wiring no SDD.

:::conceito
**Antes:** memória só na conversa — sem store versionado, sem filtro por slug, sem lição aprovada antes de ir para o prefetch.

**Depois (forte):** contrato YAML, CLI sem LLM, JSONL com `status`, `MEMORY.md`, seed no install, prefetch no enter do build e extract no ship (fail-soft).

:::tabela
| Antes | Depois | Evidência no repo |
|---|---|---|
| Ausente no quadro | Forte | `config/memory_gate/` + `tests/memory_gate/` |
| Lição sem gate | `pending` até aprovação | `append.py` |
| Prefetch sem filtro | Só `approved` entra no prefetch | `prefetch.py` → `_readable` |

:::codigo
titulo: append.py — lição nasce pendente
path: config/memory_gate/append.py
```python
    if status not in ("pending", "approved"):
        raise LessonRejected("status inválido")
    if status == "pending" and not lesson.strip():
        raise LessonRejected("lição obrigatória quando status é pending")
```

:::codigo
titulo: prefetch.py — só entra lição legível
path: config/memory_gate/prefetch.py
```python
def _readable(payload: dict[str, object]) -> bool:
    status = payload.get("status")
    return status in (None, "", "approved")
```

:::callout
tipo: gold
**Loop SDD:** brainstorm → define → design → build (kernel + tests + install seed) → ship. **Wiring:** `harness-build` prefetch; `harness-ship` extract; hook Cursor `stop` pede extract uma vez.

:::leve
cor: green
frase: Abra os paths da tabela «No disco» quando quiser o arquivo inteiro — aqui você só ganha o gancho.
""",
    "loop-02-context-builder.md": """
:::secao subida
num: 02
titulo: Como subiu a classificação
sub: De manifesto solto a fase ativa com handoff obrigatório e espelho Claude/Cursor.

:::conceito
**Antes:** contexto espalhado em prompts — sem manifesto por fase, sem validação de paths, handoff opcional.

**Depois (forte):** `render`/`write` determinísticos, catálogo por fase, `RenderRejected` em path ausente ou handoff desatualizado, skill `context-handoff`.

:::tabela
| Antes | Depois | Evidência no repo |
|---|---|---|
| Parcial | Forte | `config/context_builder/` + ADR 007/013 |
| Render sem checagem | KB/skill precisam existir no disco | `render.py` → `_ensure_listed_files` |
| Fase N sem histórico | Exige handoff da fase N−1 | `handoff.py` → `require_previous_handoff` |

:::codigo
titulo: render.py — path ausente recusa antes de gravar
path: config/context_builder/render.py
```python
        if not candidate.is_file():
            raise RenderRejected(f"path ausente: {rel}")
```

:::codigo
titulo: handoff.py — fase desalinhada trava o render
path: config/context_builder/handoff.py
```python
    if found != expected:
        raise RenderRejected(
            f"handoff desatualizado: fase {found}, esperada {expected}"
        )
```

:::callout
tipo: gold
**Loop SDD:** contrato + engine + tests + install foundation (sem seed em `.harness/`). **Wiring:** enter define/build `render`; exits e ship `write`; hook nega tools fora da fase quando há fase ativa.

:::leve
cor: green
frase: O manifesto lista paths — nunca cola o corpo dos arquivos; isso é compressão explícita no código.
""",
    "loop-03-fluxo-events.md": """
:::secao subida
num: 02
titulo: Como subiu a classificação
sub: De telemetria ad hoc a kernel com Opção C, IDs causais e mapa SDD + Dev Loop.

:::conceito
**Antes:** difícil ver *quem* executou *qual* task — só log textual ou nada.

**Depois (forte):** `emit`/`render`/`truncate`, `live.html` com mapa esmaecido + trilha real, `task_enter`/`task_exit`, delegação via `parent_event_id`, fail-soft (nunca bloqueia o SDD).

:::tabela
| Antes | Depois | Evidência no repo |
|---|---|---|
| Parcial / ausente no painel | Forte (local) | `config/fluxo_events/` + `tests/fluxo_events/` |
| Evento flat | UUID v4 opcional + trilha | `emit.py`, `render.py` |
| Só SDD | Bifurca `dev-loop-*` | `render.py` → `build_html` |

:::codigo
titulo: ship / fechamento — truncate + re-render (contrato)
path: config/contracts/fluxo-events.yaml
```yaml
# ship/EXIT_COMPLETE: truncate N=100 + re-render live.html (fail-soft)
```

:::callout
tipo: gold
**Loop SDD:** wiring em `harness-build` (emit por task/delegação), command `/fluxo-live`, seed `.harness/fluxo-events/` KEEP. **Honestidade §1.3:** telemetria local e forjável — o valor é orientação humana, não prova de auditoria remota.

:::leve
cor: green
frase: Compare com a master class cap. 01 — demos `seed_demo_fluxo.py` geram `live.html` de exemplo.
""",
    "loop-04-evidence-gate.md": """
:::secao subida
num: 02
titulo: Como subiu a classificação
sub: «Ausente» no quadro não significava zero código — faltava DoD mecânico amarrado à entrega.

:::conceito
**Antes (quadro):** aceite verbal — «mergeou, tá bom».

**Depois (forte no kernel):** manifesto por task, `collect`/`check`, cap 2 MiB, `evidencias_ref` em `metrics/entregas.jsonl`, audit append-only.

:::tabela
| Antes | Depois | Evidência no repo |
|---|---|---|
| Ausente (governança de prova) | Forte (local) | `config/evidence_gate/` + rule DoD |
| Sem manifesto | YAML por task em `evidencias/tasks/` | `collect.py`, `check.py` |
| Revisor soft único | Gate hard ortogonal a `/validar` | `evidence-gate.yaml` |

:::codigo
titulo: check — manifesto e logs precisam bater
path: config/evidence_gate/check.py
```python
# Falha fechada se manifesto ausente, hash divergente ou cap excedido (ver tests/evidence_gate/)
```

:::callout
tipo: accent
**Ainda parcial no humano:** waiver explícito no critério; manifesto forjável localmente (§1.3). O salto foi tornar a prova **repetível** antes do ship.

:::leve
cor: green
frase: Rode `python -m config.evidence_gate check --task <id>` no filho com harness instalado.
""",
    "loop-05-agent-policies.md": """
:::secao subida
num: 02
titulo: Como subiu a classificação
sub: De «só confie no agente» a freio dual-runtime — com teto honesto no remoto.

:::conceito
**Antes:** Bash destrutivo ou git force sem atrito mecânico.

**Depois (parcial → forte local):** `deny`/`pr`/`ask`, hooks Claude + Cursor, seed policies, playbook de portal — **remote aplicado** só após confirmação humana.

:::tabela
| Antes | Depois | Evidência no repo |
|---|---|---|
| Parcial | Parcial (local forte) | `config/agent_policies/` + hooks |
| Sem severidade | deny > pr > ask | `match.py`, `guard.py` |
| Bypass silencioso | `HARNESS_ALLOW_DESTRUCTIVE` só no deny + stderr audit | contrato YAML |

:::codigo
titulo: guard — deny fail closed, ask fail open
path: config/agent_policies/guard.py
```python
# deny: bloqueia; engine falhou → fail closed
# ask: pede confirmação; engine falhou → fail open (não trava Dev Loop)
```

:::callout
tipo: red
**Por que ainda não é «forte» no quadro:** Edit policies / branch protection no SCM não estão confirmadas neste clone (§1.3). `--no-verify` e clone sem hooks contornam o freio local.

:::leve
cor: gold
frase: Leia `docs/governance-playbook.md` quando for ligar policy no portal — isso é playbook, não remote aplicado.
""",
    "loop-06-eval-gate.md": """
:::secao subida
num: 02
titulo: Como subiu a classificação
sub: De julgamento só no olho do revisor a eval offline com pino `expect` e ship-gate.

:::conceito
**Antes:** regressão de comportamento do harness difícil de provar sem rede/LLM.

**Depois (forte):** rubricas DE/infra/refactor, golden em `tests/eval_golden/`, `run`/`report`, `ship-gate` no fechamento, `eval-judge` fail-soft.

:::tabela
| Antes | Depois | Evidência no repo |
|---|---|---|
| Parcial | Forte (offline) | `config/eval_gate/` + golden |
| Expect implícito | `expect-approvals.json` versionado | `tests/eval_golden/` |
| Ship sem prova | `decision_for_close` bloqueia stale/ausente | `ship_gate.py` |

:::codigo
titulo: ship_gate.py — fechamento exige eval fresco
path: config/eval_gate/ship_gate.py
```python
def decision_for_close(*, report: EvalReport | None, ...) -> CloseDecision:
    if report is None:
        return CloseDecision(block=True, reason="eval_not_run")
    if report.stale:
        return CloseDecision(block=True, reason="eval_stale")
```

:::callout
tipo: gold
**Loop SDD:** golden só no canônico; install foundation copia contrato, não os casos. Judge em sessão limpa não substitui o `run` mecânico.

:::leve
cor: green
frase: `python -m config.eval_gate run` e depois `ship-gate` — ver ADR 018 para waiver.
""",
    "loop-07-reliability-gate.md": """
:::secao subida
num: 02
titulo: Como subiu a classificação
sub: Dev Loop com ledger append-only, pending/committed e breaker de três `/validar`.

:::conceito
**Antes:** sessão longa perdia o fio — comando repetido, validar falhando em loop, passo pipeline no meio.

**Depois (forte no Dev Loop):** `check`/`record`/`rerun`, lock no pending, LEDGER por nome, ortogonal ao agent-policies.

:::tabela
| Antes | Depois | Evidência no repo |
|---|---|---|
| Ausente / ad hoc | Forte (Dev Loop) | `config/reliability_gate/` + ADR 019 |
| Sem memória de passo | `pending` → pergunta se ficou no meio | `decide.py` |
| Validar infinito | 3 falhas → breaker | contrato `validar_failures: 3` |

:::codigo
titulo: decide.py — pending pede confirmação humana
path: config/reliability_gate/decide.py
```python
    if last_status == "pending":
        return ReliabilityDecision(action="ask", reason="pending_step")
```

:::callout
tipo: gold
**Escopo:** side effect do Dev Loop — não hook global; pipeline/fluxo têm cadernos `LEDGER_PIPELINE_` / `LEDGER_FLUXO_` sem guardar comando cru (ADR 019).

:::leve
cor: green
frase: `python -m config.reliability_gate status --name <NOME>` antes de repetir um passo pesado.
""",
}


def _renumber_sections(text: str) -> str:
    text = re.sub(
        r"(:::secao disco\nnum: )02",
        r"\g<1>03",
        text,
        count=1,
    )
    text = re.sub(
        r"(:::secao revisao\nnum: )03",
        r"\g<1>04",
        text,
        count=1,
    )
    return text


def _insert_subida(path: Path, block: str) -> None:
    raw = path.read_text(encoding="utf-8")
    marker = ":::secao disco\nnum: 02"
    if ":::secao subida" in raw:
        print(f"skip (já tem subida): {path.name}")
        return
    if marker not in raw:
        raise SystemExit(f"anchor não encontrado em {path}")
    block = block.strip() + "\n\n"
    raw = raw.replace(marker, block + marker, 1)
    raw = _renumber_sections(raw)
    path.write_text(raw, encoding="utf-8")
    print(f"patched: {path.name}")


def main() -> None:
    for name, block in SUBIDA_BY_FILE.items():
        _insert_subida(ROTEIROS / name, block)


if __name__ == "__main__":
    main()
