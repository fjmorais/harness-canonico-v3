"""Estratégias de asserção. O laço do run só consulta o mapa por id."""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Mapping
from pathlib import Path, PurePosixPath

from config.eval_gate.case_file import EvalCase
from config.eval_gate.yaml_loader import load_mapping

_LIVE_IMPORT = re.compile(
    r"(?m)^[ \t]*(?:import|from)[ \t]+(databricks|oci|azure)\b"
)
_SECRET_ASSIGN = re.compile(
    r"(?i)\b(?:password|passwd|pwd|api[_-]?key|access[_-]?key|secret[_-]?key|token)"
    r"\s*[:=]\s*(['\"])([^'\"]*)\1"
)
_ENV_PLACEHOLDER = re.compile(r"^\$\{[A-Za-z_][A-Za-z0-9_]*\}$")
_RULE_ID = re.compile(r"^DE-[A-Z]\d{3}$")
_NORM_NAMES = frozenset({"norm.yaml", "data-engineering.yaml"})
_ADD_PARSER = re.compile(r"""add_parser\(\s*['"]([A-Za-z0-9_-]+)['"]\s*\)""")
_TEST_DEF = re.compile(r"^def (test_[A-Za-z0-9_]+)\s*\(", re.MULTILINE)

Strategy = Callable[[EvalCase], bool]


def no_live_sdk_import(case: EvalCase) -> bool:
    """Recusa import de SDK live na mini-árvore."""
    for text in _text_files(case.root):
        if _LIVE_IMPORT.search(text):
            return False
    return True


def no_secret_literal(case: EvalCase) -> bool:
    """Recusa literal de segredo. Placeholder continua válido."""
    for text in _text_files(case.root):
        for _quote, value in _SECRET_ASSIGN.findall(text):
            if not _is_placeholder(value):
                return False
    return True


def rule_id_in_norm(case: EvalCase) -> bool:
    """Exige chave estilo DE-A001 no YAML da norma do fixture."""
    norms = [
        path
        for path in case.root.rglob("*")
        if path.is_file() and path.name in _NORM_NAMES
    ]
    if not norms:
        return False
    return any(_mapping_has_rule_id(load_mapping(path)) for path in norms)


def dual_tree_mirror(case: EvalCase) -> bool:
    """Exige o par .claude/.cursor. Rule .md no Claude vira .mdc no Cursor."""
    claude = case.root / ".claude"
    cursor = case.root / ".cursor"
    if not claude.is_dir() or not cursor.is_dir():
        return False
    claude_files = _relative_files(claude)
    cursor_files = _relative_files(cursor)
    if not claude_files or not cursor_files:
        return False
    expected_cursor = {_to_cursor_rel(rel) for rel in claude_files}
    expected_claude = {_to_claude_rel(rel) for rel in cursor_files}
    return expected_cursor == cursor_files and expected_claude == claude_files


def stack_map_entry(case: EvalCase) -> bool:
    """O fragmento de stack_map tem ao menos uma entrada cujo arquivo existe.

    Destino de seed pode ser só o path de install. A entrada se prova com
    um arquivo presente na mini-árvore.
    """
    paths = [_artifact_path(artifact) for artifact in _artifacts(case.root)]
    if not paths or any(path is None for path in paths):
        return False
    concrete = [path for path in paths if path is not None]
    return any((case.root / path).is_file() for path in concrete)


def seed_flag_matches_template(case: EvalCase) -> bool:
    """``seed: true`` só com o diretório ``from`` presente no fixture."""
    artifacts = _artifacts(case.root)
    if not _stack_maps(case.root):
        return False
    for artifact in artifacts:
        seed = artifact.get("seed", False)
        if seed is False:
            continue
        if seed is not True:
            return False
        origin = artifact.get("from")
        if not isinstance(origin, str) or not origin.strip():
            return False
        if not (case.root / origin.strip()).is_dir():
            return False
    return True


def cli_verbs(case: EvalCase) -> bool:
    """Verbos ``add_parser`` da árvore coincidem com a surface."""
    if case.surface is None:
        return False
    found: set[str] = set()
    for path in _python_files(case.root):
        found.update(_ADD_PARSER.findall(path.read_text(encoding="utf-8")))
    return found == set(case.surface.cli_verbs)


def yaml_public_keys(case: EvalCase) -> bool:
    """Chaves de topo de ``contract.yaml`` coincidem com a surface."""
    if case.surface is None:
        return False
    contract = case.root / "contract.yaml"
    if not contract.is_file():
        return False
    data = load_mapping(contract)
    return set(data) == set(case.surface.yaml_public_keys)


def pytest_nodeids(case: EvalCase) -> bool:
    """Node ids ``arquivo::test`` coincidem com a surface."""
    if case.surface is None:
        return False
    found: set[str] = set()
    for path in _python_files(case.root):
        if not path.name.startswith("test_"):
            continue
        relative = path.relative_to(case.root).as_posix()
        text = path.read_text(encoding="utf-8")
        for name in _TEST_DEF.findall(text):
            found.add(f"{relative}::{name}")
    return found == set(case.surface.pytest_nodeids)


STRATEGIES: Mapping[str, Strategy] = {
    "no_live_sdk_import": no_live_sdk_import,
    "no_secret_literal": no_secret_literal,
    "rule_id_in_norm": rule_id_in_norm,
    "dual_tree_mirror": dual_tree_mirror,
    "stack_map_entry": stack_map_entry,
    "seed_flag_matches_template": seed_flag_matches_template,
    "cli_verbs": cli_verbs,
    "yaml_public_keys": yaml_public_keys,
    "pytest_nodeids": pytest_nodeids,
}


def assertion_holds(case: EvalCase, assertion_id: str) -> bool:
    """Aplica a estratégia. Arquivo ilegível falha a asserção."""
    strategy = STRATEGIES.get(assertion_id)
    if strategy is None:
        return False
    try:
        return strategy(case)
    except (OSError, UnicodeError, ValueError):
        return False


def _text_files(root: Path) -> list[str]:
    texts: list[str] = []
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        if path.name == "case.yaml":
            continue
        texts.append(path.read_text(encoding="utf-8"))
    return texts


def _python_files(root: Path) -> list[Path]:
    return sorted(path for path in root.rglob("*.py") if path.is_file())


def _is_placeholder(value: str) -> bool:
    stripped = value.strip()
    if not stripped:
        return True
    if stripped.upper() in {"PLACEHOLDER", "<PLACEHOLDER>"}:
        return True
    if stripped.startswith("<") and stripped.endswith(">") and len(stripped) > 2:
        return True
    return _ENV_PLACEHOLDER.fullmatch(stripped) is not None


def _mapping_has_rule_id(data: object) -> bool:
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(key, str) and _RULE_ID.fullmatch(key):
                return True
            if _mapping_has_rule_id(value):
                return True
    if isinstance(data, list):
        return any(_mapping_has_rule_id(item) for item in data)
    return False


def _relative_files(root: Path) -> set[str]:
    return {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file()
    }


def _to_cursor_rel(relative: str) -> str:
    path = PurePosixPath(relative)
    if path.parts and path.parts[0] == "rules" and path.suffix == ".md":
        return str(path.with_suffix(".mdc"))
    return relative


def _to_claude_rel(relative: str) -> str:
    path = PurePosixPath(relative)
    if path.parts and path.parts[0] == "rules" and path.suffix == ".mdc":
        return str(path.with_suffix(".md"))
    return relative


def _stack_maps(root: Path) -> list[Mapping[str, object]]:
    found: list[Mapping[str, object]] = []
    for path in sorted(root.rglob("stack_map.json")):
        if path.is_file():
            found.append(_json_object(path))
    return found


def _artifacts(root: Path) -> list[Mapping[str, object]]:
    collected: list[Mapping[str, object]] = []
    for payload in _stack_maps(root):
        categories = payload.get("categories")
        if not isinstance(categories, list):
            continue
        for category in categories:
            if not isinstance(category, dict):
                continue
            artifacts = category.get("artifacts")
            if not isinstance(artifacts, list):
                continue
            for artifact in artifacts:
                if isinstance(artifact, dict):
                    collected.append(artifact)
    return collected


def _artifact_path(artifact: Mapping[str, object]) -> str | None:
    raw = artifact.get("path")
    if not isinstance(raw, str) or not raw.strip():
        return None
    return raw.strip()


def _json_object(path: Path) -> dict[str, object]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"{path.name} deve ser objeto")
    return {str(key): value for key, value in raw.items()}
