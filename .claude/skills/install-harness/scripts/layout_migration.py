"""Migração declarativa de paths legados do install-harness (layout v1)."""

from __future__ import annotations

import filecmp
import json
import shutil
from pathlib import Path
from typing import Any

CATALOG_REL = Path(__file__).resolve().parent / "layout_migrations" / "v1.json"

LAYOUT_DECISION_PREFIX = "layout:"

MigrationPlan = list[dict[str, Any]]


def load_catalog(catalog_path: Path | None = None) -> dict:
    path = catalog_path or CATALOG_REL
    data = json.loads(path.read_text(encoding="utf-8"))
    if "migrations" not in data:
        raise ValueError(f"catálogo inválido: {path}")
    return data


def _manifest_customized(manifest: dict | None, rel: str) -> bool:
    if not manifest:
        return False
    entry = (manifest.get("artefacts") or {}).get(rel)
    return bool(entry and entry.get("customized"))


def _canonical_path(canonical: Path, to_rel: str) -> Path:
    return canonical / to_rel


def _same_file(a: Path, b: Path) -> bool:
    if not a.is_file() or not b.is_file():
        return False
    return filecmp.cmp(a, b, shallow=False)


def plan_migrations(
    target: Path,
    canonical: Path,
    manifest: dict | None,
    *,
    mode: str,
    catalog: dict | None = None,
) -> MigrationPlan:
    """Planeja movimentos legado → layout atual. Só em brownfield (SEM_HARNESS | ATUALIZACAO)."""
    if mode not in ("SEM_HARNESS", "ATUALIZACAO"):
        return []

    cat = catalog or load_catalog()
    plan: MigrationPlan = []

    for entry in cat["migrations"]:
        from_rel = entry["from"]
        to_rel = entry["to"]
        if from_rel == to_rel:
            continue

        from_p = target / from_rel
        to_p = target / to_rel
        if not from_p.is_file():
            continue

        note = ""
        if _manifest_customized(manifest, from_rel) or _manifest_customized(manifest, to_rel):
            plan.append(
                {
                    "from": from_rel,
                    "to": to_rel,
                    "action": "KEEP",
                    "note": "manifest: customized=true",
                }
            )
            continue

        canon_p = _canonical_path(canonical, to_rel)
        canon_exists = canon_p.is_file()

        if not to_p.exists():
            plan.append({"from": from_rel, "to": to_rel, "action": "MOVE", "note": "destino ausente"})
            continue

        if canon_exists and _same_file(to_p, canon_p) and _same_file(from_p, canon_p):
            plan.append(
                {
                    "from": from_rel,
                    "to": to_rel,
                    "action": "REMOVE_DUP",
                    "note": "origem duplicata do canônico",
                }
            )
            continue

        if _same_file(from_p, to_p):
            plan.append(
                {
                    "from": from_rel,
                    "to": to_rel,
                    "action": "REMOVE_DUP",
                    "note": "origem idêntica ao destino",
                }
            )
            continue

        if canon_exists and _same_file(to_p, canon_p) and not _same_file(from_p, canon_p):
            plan.append(
                {
                    "from": from_rel,
                    "to": to_rel,
                    "action": "CONFLICT",
                    "note": "destino canônico; origem difere",
                }
            )
            continue

        if canon_exists and _same_file(from_p, canon_p) and not _same_file(to_p, canon_p):
            plan.append(
                {
                    "from": from_rel,
                    "to": to_rel,
                    "action": "CONFLICT",
                    "note": "origem canônica; destino customizado",
                }
            )
            continue

        plan.append(
            {
                "from": from_rel,
                "to": to_rel,
                "action": "CONFLICT",
                "note": "origem e destino diferem do canônico",
            }
        )

    return plan


def migration_actionable(item: dict) -> bool:
    return item["action"] in ("MOVE", "REMOVE_DUP", "CONFLICT")


def print_layout_plan_human(plan: MigrationPlan) -> None:
    if not plan:
        return
    print("## Migração de layout (paths legados)")
    buckets = {
        "MOVE": "MOVER para layout atual",
        "REMOVE_DUP": "REMOVER duplicata na origem",
        "CONFLICT": "CONFLITO de layout — decidir",
        "KEEP": "NÃO TOCAR (customizado no manifest)",
    }
    for action, label in buckets.items():
        items = [i for i in plan if i["action"] == action]
        if not items:
            continue
        print(f"### {label}")
        for i in items:
            note = f" ← {i['note']}" if i.get("note") else ""
            print(f"- {i['from']} → {i['to']}{note}")
    print()


def resolve_layout_interactive(plan: MigrationPlan) -> None:
    for item in plan:
        if item["action"] != "CONFLICT":
            continue
        while True:
            print(
                f"\nLayout: {item['from']} → {item['to']} ({item.get('note', '')}). "
                "Destino já existe com conteúdo diferente."
            )
            choice = input(
                "[m]over origem (sobrescreve destino)  [k]eep origem na raiz  "
                "[r]emover só origem (destino vence)  [q] cancelar > "
            ).strip().lower()
            if choice == "m":
                item["resolution"] = "move_overwrite"
                break
            if choice == "k":
                item["resolution"] = "keep_legacy"
                break
            if choice == "r":
                item["resolution"] = "remove_source"
                break
            if choice == "q":
                raise SystemExit("Cancelado pelo usuário.")


def resolve_layout_from_decisions(plan: MigrationPlan, layout_decisions: dict[str, str]) -> None:
    for item in plan:
        if item["action"] != "CONFLICT":
            continue
        key = item["from"]
        resolution = layout_decisions.get(key)
        allowed = ("move_overwrite", "keep_legacy", "remove_source")
        if resolution not in allowed:
            raise ValueError(
                f"decisão de layout ausente/inválida para {key!r} -> {resolution!r} "
                f"(esperado: {allowed})"
            )
        item["resolution"] = resolution


def apply_layout_defaults_yes(plan: MigrationPlan) -> None:
    for item in plan:
        if item["action"] == "CONFLICT":
            item["resolution"] = "keep_legacy"


def parse_decisions_file(raw: dict) -> tuple[dict[str, str], dict[str, str]]:
    """Suporta JSON legado {path: keep} e formato {artefacts, layout}."""
    if "artefacts" in raw or "layout" in raw:
        artefacts = {str(k): str(v) for k, v in (raw.get("artefacts") or {}).items()}
        layout = {str(k): str(v) for k, v in (raw.get("layout") or {}).items()}
        return artefacts, layout

    artefacts: dict[str, str] = {}
    layout: dict[str, str] = {}
    for key, value in raw.items():
        skey = str(key)
        sval = str(value)
        if skey.startswith(LAYOUT_DECISION_PREFIX):
            layout[skey[len(LAYOUT_DECISION_PREFIX) :]] = sval
        else:
            artefacts[skey] = sval
    return artefacts, layout


def apply_layout_plan(plan: MigrationPlan, target: Path) -> dict[str, int]:
    counts = {"layout_moved": 0, "layout_removed_dup": 0, "layout_kept": 0}
    for item in plan:
        action = item["action"]
        resolution = item.get("resolution")

        if action == "KEEP" or resolution == "keep_legacy":
            counts["layout_kept"] += 1
            continue

        if action in ("MOVE", "REMOVE_DUP") and resolution is None:
            resolution = "move" if action == "MOVE" else "remove_source"

        if action == "CONFLICT" and resolution == "keep_legacy":
            counts["layout_kept"] += 1
            continue

        from_p = target / item["from"]
        to_p = target / item["to"]
        if not from_p.is_file():
            continue

        if action == "REMOVE_DUP" or resolution == "remove_source":
            from_p.unlink()
            counts["layout_removed_dup"] += 1
            continue

        if action == "MOVE" or resolution in ("move", "move_overwrite"):
            to_p.parent.mkdir(parents=True, exist_ok=True)
            if to_p.exists() and resolution == "move_overwrite":
                to_p.unlink()
            if to_p.exists():
                from_p.unlink()
                counts["layout_removed_dup"] += 1
            else:
                shutil.move(str(from_p), str(to_p))
                counts["layout_moved"] += 1
            continue

    return counts


def layout_catalog_version(catalog: dict | None = None) -> int:
    cat = catalog or load_catalog()
    return int(cat.get("version", 1))
