"""Seleção de categorias do stack_map — política enabled_categories."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

Preset = str  # detected | all | core_only | custom


def category_tier(category: dict) -> str:
    """core = sempre no plano; optional = entra só se selecionada."""
    ui = category.get("ui")
    if isinstance(ui, dict):
        tier = ui.get("tier")
        if tier in ("core", "optional"):
            return str(tier)
    if category["name"] == "pipeline_dados":
        return "optional"
    if category["condition"]["type"] == "always":
        return "core"
    return "optional"


def category_detected(category: dict, signals: dict, *, condition_matches: Callable[..., bool]) -> bool:
    return condition_matches(category["condition"], signals)


def build_category_catalog(
    stack_map: dict,
    signals: dict,
    *,
    condition_matches: Callable[..., bool],
) -> list[dict]:
    rows: list[dict] = []
    for category in stack_map["categories"]:
        name = category["name"]
        tier = category_tier(category)
        detected = category_detected(category, signals, condition_matches=condition_matches)
        rows.append(
            {
                "name": name,
                "label": category.get("label", name),
                "tier": tier,
                "detected": detected,
                "artifact_count": len(category.get("artifacts", [])),
            }
        )
    return rows


@dataclass(frozen=True, slots=True)
class CategorySelection:
    preset: Preset
    enabled: frozenset[str]
    catalog: tuple[dict, ...]

    def to_json(self) -> dict:
        selected = set(self.enabled)
        return {
            "preset": self.preset,
            "enabled": sorted(self.enabled),
            "category_catalog": [
                {
                    **row,
                    "selected": row["name"] in selected,
                }
                for row in self.catalog
            ],
        }


def _all_names(stack_map: dict) -> frozenset[str]:
    return frozenset(c["name"] for c in stack_map["categories"])


def _core_names(stack_map: dict) -> frozenset[str]:
    return frozenset(c["name"] for c in stack_map["categories"] if category_tier(c) == "core")


def _optional_names(stack_map: dict) -> frozenset[str]:
    return frozenset(c["name"] for c in stack_map["categories"] if category_tier(c) == "optional")


def preset_enabled(
    preset: Preset,
    stack_map: dict,
    signals: dict,
    *,
    condition_matches: Callable[..., bool],
) -> frozenset[str]:
    core = _core_names(stack_map)
    optional = _optional_names(stack_map)
    if preset == "core_only":
        return core
    if preset == "all":
        return core | optional
    # detected (default)
    enabled = set(core)
    for category in stack_map["categories"]:
        if category["name"] not in optional:
            continue
        if category_detected(category, signals, condition_matches=condition_matches):
            enabled.add(category["name"])
    return frozenset(enabled)


def resolve_enabled_categories(
    stack_map: dict,
    signals: dict,
    *,
    condition_matches: Callable[..., bool],
    preset: Preset = "detected",
    include: frozenset[str] = frozenset(),
    exclude: frozenset[str] = frozenset(),
    whitelist: frozenset[str] | None = None,
    force_all: bool = False,
    force_categories: frozenset[str] = frozenset(),
) -> frozenset[str]:
    """Uma política para menu, flags legadas e --categories."""
    names = _all_names(stack_map)
    if force_all:
        enabled = set(_all_names(stack_map))
    elif whitelist is not None:
        unknown = whitelist - names
        if unknown:
            raise ValueError(f"categorias desconhecidas: {', '.join(sorted(unknown))}")
        enabled = set(_core_names(stack_map)) | set(whitelist & _optional_names(stack_map))
    else:
        enabled = set(preset_enabled(preset, stack_map, signals, condition_matches=condition_matches))

    enabled |= set(force_categories)
    enabled |= set(include)
    enabled -= set(exclude)
    # Núcleo não pode ser excluído.
    enabled |= set(_core_names(stack_map))
    return frozenset(enabled & names)


def resolve_category_selection(
    stack_map: dict,
    signals: dict,
    *,
    condition_matches: Callable[..., bool],
    preset: Preset = "detected",
    include: frozenset[str] = frozenset(),
    exclude: frozenset[str] = frozenset(),
    whitelist: frozenset[str] | None = None,
    force_all: bool = False,
    force_categories: frozenset[str] = frozenset(),
) -> CategorySelection:
    catalog = tuple(
        build_category_catalog(stack_map, signals, condition_matches=condition_matches)
    )
    enabled = resolve_enabled_categories(
        stack_map,
        signals,
        condition_matches=condition_matches,
        preset=preset,
        include=include,
        exclude=exclude,
        whitelist=whitelist,
        force_all=force_all,
        force_categories=force_categories,
    )
    return CategorySelection(preset=preset, enabled=enabled, catalog=catalog)


def _parse_yn(raw: str, default: bool) -> bool:
    text = raw.strip().lower()
    if not text:
        return default
    if text in ("s", "sim", "y", "yes", "1"):
        return True
    if text in ("n", "nao", "não", "no", "0"):
        return False
    return default


def interactive_category_selection(
    stack_map: dict,
    signals: dict,
    *,
    condition_matches: Callable[..., bool],
    input_fn: Callable[[str], str] = input,
) -> CategorySelection:
    catalog = build_category_catalog(stack_map, signals, condition_matches=condition_matches)
    print("\n## Stacks disponíveis\n")
    for row in catalog:
        if row["tier"] == "core":
            mark = "núcleo"
        elif row["detected"]:
            mark = "detectada"
        else:
            mark = "não detectada"
        print(f"  - {row['label']} ({row['name']}) — {mark}")

    print(
        "\nComo instalar as stacks opcionais?\n"
        "  [Enter] Padrão — núcleo + detectadas (recomendado)\n"
        "  1       Todas as stacks\n"
        "  2       Só núcleo (sem pacotes opcionais)\n"
        "  3       Personalizado — escolher uma a uma\n"
    )
    choice = input_fn("Escolha [Enter/1/2/3]: ").strip()

    if choice == "1":
        preset: Preset = "all"
        return resolve_category_selection(
            stack_map, signals, condition_matches=condition_matches, preset=preset
        )
    if choice == "2":
        return resolve_category_selection(
            stack_map, signals, condition_matches=condition_matches, preset="core_only"
        )
    if choice != "3":
        return resolve_category_selection(
            stack_map, signals, condition_matches=condition_matches, preset="detected"
        )

    detected_default = preset_enabled(
        "detected", stack_map, signals, condition_matches=condition_matches
    )
    picked: set[str] = set(_core_names(stack_map))
    optionals = [row for row in catalog if row["tier"] == "optional"]
    print("\nMarque s/n para cada stack opcional (Enter = default):\n")
    for row in optionals:
        default_on = row["name"] in detected_default
        hint = "s" if default_on else "n"
        ans = input_fn(f"  {row['label']} [{hint}]? ").strip()
        if _parse_yn(ans, default_on):
            picked.add(row["name"])
    enabled = frozenset(picked)
    return CategorySelection(preset="custom", enabled=enabled, catalog=tuple(catalog))
