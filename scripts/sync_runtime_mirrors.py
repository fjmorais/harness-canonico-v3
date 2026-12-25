#!/usr/bin/env python3
"""Espelha skills de `.cursor/skills` para `.claude/skills`.

A origem é a projeção canônica. O espelho só recebe arquivos dessa projeção.
Arquivos exclusivos do destino permanecem. A segunda execução, sem mudança
na origem, não regrava bytes.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

_IGNORED_DIR_NAMES = frozenset(
    {
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
    }
)
_EXIT_OK = 0
_EXIT_DIVERGENT = 1
_EXIT_REFUSED = 2


class MirrorRefused(Exception):
    """Caminho recusado. A sincronização não escreve."""


@dataclass(frozen=True)
class ProjectedFile:
    source: Path
    relative: Path


@dataclass(frozen=True)
class MirrorPlan:
    skill_name: str
    files: tuple[ProjectedFile, ...]


def _resolved(path: Path) -> Path:
    return path.resolve()


def _inside(path: Path, root: Path) -> bool:
    return _resolved(path).is_relative_to(_resolved(root))


class ProjectionFilter:
    """Decide o que fica de fora da projeção canônica, em qualquer profundidade."""

    def rejects(self, relative: Path) -> bool:
        return any(
            part in _IGNORED_DIR_NAMES or part.endswith(".pyc") for part in relative.parts
        )


class SkillDiscovery:
    """Lista diretórios de skill em ordem estável."""

    def __init__(self, path_filter: ProjectionFilter) -> None:
        self._path_filter = path_filter

    def list_skills(self, source_root: Path) -> tuple[Path, ...]:
        if not source_root.is_dir():
            raise MirrorRefused("origem de skills inexistente")
        skills: list[Path] = []
        for entry in sorted(source_root.iterdir(), key=lambda path: path.name):
            if self._path_filter.rejects(Path(entry.name)) or not entry.is_dir():
                continue
            if entry.is_symlink() and not _inside(entry, source_root):
                raise MirrorRefused(f"symlink escapa da árvore da skill: {entry.name}")
            skills.append(entry)
        return tuple(skills)


class SkillProjection:
    """Arquivos canônicos de uma skill, sem seguir symlink que saia da árvore."""

    def __init__(self, path_filter: ProjectionFilter) -> None:
        self._path_filter = path_filter

    def files(self, skill_dir: Path) -> tuple[ProjectedFile, ...]:
        skill_root = _resolved(skill_dir)
        found: list[ProjectedFile] = []
        self._walk(skill_dir, skill_dir, skill_root, found, set())
        found.sort(key=lambda item: item.relative.as_posix())
        return tuple(found)

    def _walk(
        self,
        current: Path,
        skill_dir: Path,
        skill_root: Path,
        found: list[ProjectedFile],
        visited: set[Path],
    ) -> None:
        resolved = _resolved(current)
        if not resolved.is_relative_to(skill_root):
            raise MirrorRefused(f"symlink escapa da árvore da skill: {current.name}")
        if resolved in visited:
            return
        visited.add(resolved)
        for entry in sorted(current.iterdir(), key=lambda path: path.name):
            relative = entry.relative_to(skill_dir)
            if self._path_filter.rejects(relative):
                continue
            if entry.is_symlink() and not _inside(entry, skill_root):
                raise MirrorRefused(
                    f"symlink escapa da árvore da skill: {relative.as_posix()}"
                )
            if entry.is_dir():
                self._walk(entry, skill_dir, skill_root, found, visited)
                continue
            if entry.is_file():
                found.append(ProjectedFile(source=entry, relative=relative))


class PathGuard:
    """Recusa origem e destino indistinguíveis, ou destino fora do repositório."""

    def refuse_roots(self, source: Path, dest: Path, repo: Path) -> None:
        source_resolved = _resolved(source)
        dest_resolved = _resolved(dest)
        repo_resolved = _resolved(repo)
        if source_resolved == dest_resolved:
            raise MirrorRefused("origem e destino resolvem para o mesmo caminho")
        if not dest_resolved.is_relative_to(repo_resolved):
            raise MirrorRefused("destino fora do repositório")
        if not source_resolved.is_relative_to(repo_resolved):
            raise MirrorRefused("origem fora do repositório")


class MirrorCopier:
    """Cria ou atualiza a projeção. Não apaga arquivo exclusivo do destino."""

    def apply(self, plans: tuple[MirrorPlan, ...], dest_root: Path) -> None:
        dest_root.mkdir(parents=True, exist_ok=True)
        for plan in plans:
            for item in plan.files:
                self._copy(item, dest_root / plan.skill_name / item.relative, dest_root)

    def _copy(self, item: ProjectedFile, dest_file: Path, dest_root: Path) -> None:
        if not _inside(dest_file, dest_root):
            raise MirrorRefused("destino fora do repositório")
        if dest_file.is_symlink():
            raise MirrorRefused("destino da projeção é um symlink")
        if dest_file.exists() and not dest_file.is_file():
            raise MirrorRefused("destino da projeção não é arquivo")
        data = item.source.read_bytes()
        if dest_file.is_file() and dest_file.read_bytes() == data:
            return
        dest_file.parent.mkdir(parents=True, exist_ok=True)
        dest_file.write_bytes(data)


class MirrorComparator:
    """Compara a projeção canônica com o destino, sem escrever."""

    def diff(self, plans: tuple[MirrorPlan, ...], dest_root: Path) -> tuple[str, ...]:
        found: list[str] = []
        for plan in plans:
            for item in plan.files:
                dest_file = dest_root / plan.skill_name / item.relative
                label = f"{plan.skill_name}/{item.relative.as_posix()}"
                if dest_file.is_symlink() or not dest_file.is_file():
                    found.append(f"ausente: {label}")
                    continue
                if dest_file.read_bytes() != item.source.read_bytes():
                    found.append(f"diverge: {label}")
        return tuple(found)


class RuntimeMirrorService:
    """Orquestra descoberta, guarda, cópia e comparação."""

    def __init__(
        self,
        discovery: SkillDiscovery,
        projection: SkillProjection,
        copier: MirrorCopier,
        comparator: MirrorComparator,
        guard: PathGuard,
    ) -> None:
        self._discovery = discovery
        self._projection = projection
        self._copier = copier
        self._comparator = comparator
        self._guard = guard

    def plan(self, source: Path) -> tuple[MirrorPlan, ...]:
        return tuple(
            MirrorPlan(skill.name, self._projection.files(skill))
            for skill in self._discovery.list_skills(source)
        )

    def sync(self, source: Path, dest: Path, repo: Path) -> None:
        self._guard.refuse_roots(source, dest, repo)
        self._copier.apply(self.plan(source), dest)

    def divergences(self, source: Path, dest: Path, repo: Path) -> tuple[str, ...]:
        self._guard.refuse_roots(source, dest, repo)
        return self._comparator.diff(self.plan(source), dest)


def build_service() -> RuntimeMirrorService:
    path_filter = ProjectionFilter()
    return RuntimeMirrorService(
        discovery=SkillDiscovery(path_filter),
        projection=SkillProjection(path_filter),
        copier=MirrorCopier(),
        comparator=MirrorComparator(),
        guard=PathGuard(),
    )


def default_repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Espelha .cursor/skills em .claude/skills sem apagar o destino.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="não escreve; sai 1 se a projeção canônica faltar ou divergir",
    )
    parser.add_argument("--repo", type=Path, help="raiz do repositório")
    parser.add_argument("--source", type=Path, help="origem das skills")
    parser.add_argument("--dest", type=Path, help="espelho das skills")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(list(argv) if argv is not None else None)
    repo = args.repo if args.repo is not None else default_repo_root()
    source = args.source if args.source is not None else repo / ".cursor" / "skills"
    dest = args.dest if args.dest is not None else repo / ".claude" / "skills"
    service = build_service()
    try:
        if args.check:
            found = service.divergences(source, dest, repo)
        else:
            service.sync(source, dest, repo)
            found = ()
    except MirrorRefused as exc:
        print(str(exc), file=sys.stderr)
        return _EXIT_REFUSED
    if args.check:
        if found:
            for line in found:
                print(line, file=sys.stderr)
            return _EXIT_DIVERGENT
        print("projeção canônica idêntica")
        return _EXIT_OK
    print("espelho de skills atualizado")
    return _EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
