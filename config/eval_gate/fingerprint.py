"""Hashes do código, do contrato e da suíte. Sem rede."""

from __future__ import annotations

import hashlib
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Fingerprint:
    """Três hashes. O ship compara com o que o ``run`` gravou."""

    commit: str
    contract: str
    suite: str

    def as_dict(self) -> dict[str, str]:
        """Campos estáveis para o last-run e para o waiver."""
        return {
            "commit": self.commit,
            "contract": self.contract,
            "suite": self.suite,
        }


def compute_fingerprint(root: Path, contract: Path, golden: Path) -> Fingerprint:
    """Amarra o resultado ao workspace, ao YAML e à árvore da suíte."""
    return Fingerprint(
        commit=workspace_stamp(root),
        contract=_file_hash(contract),
        suite=tree_hash(golden),
    )


def matches(recorded: object, current: Fingerprint) -> bool:
    """O last-run só é fresco quando os três hashes coincidem."""
    if not isinstance(recorded, dict):
        return False
    current_fields = current.as_dict()
    for key, value in current_fields.items():
        stored = recorded.get(key)
        if not isinstance(stored, str) or not stored or stored != value:
            return False
    return True


def workspace_stamp(root: Path) -> str:
    """Hash do HEAD mais o status. Não devolve o texto do status."""
    head = _git_text(root, ["rev-parse", "HEAD"]).strip() or "sem-commit"
    dirty = _git_text(root, ["status", "--porcelain", "-uall"])
    return _digest(f"{head}\n{dirty}".encode())


def changed_paths(root: Path) -> tuple[str, ...]:
    """Paths locais alterados. Lista vazia se o git não responder."""
    chunks = (
        _git_text(root, ["diff", "--name-only", "HEAD"]),
        _git_text(root, ["diff", "--name-only", "--cached"]),
        _git_text(root, ["ls-files", "--others", "--exclude-standard"]),
    )
    seen: list[str] = []
    for chunk in chunks:
        for line in chunk.splitlines():
            path = line.strip().replace("\\", "/")
            if path and path not in seen:
                seen.append(path)
    return tuple(seen)


def tree_hash(root: Path) -> str:
    """Hash estável dos arquivos da suíte. Diretório ausente tem hash vazio."""
    if not root.exists():
        return _digest(b"")
    rows: list[bytes] = []
    files = [path for path in root.rglob("*") if path.is_file()]
    for path in sorted(files, key=lambda item: item.as_posix()):
        relative = path.relative_to(root).as_posix().encode()
        rows.append(relative + b"\0" + path.read_bytes() + b"\0")
    return _digest(b"".join(rows))


def _file_hash(path: Path) -> str:
    if not path.is_file():
        return _digest(b"")
    return _digest(path.read_bytes())


def _digest(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _git_text(root: Path, args: list[str]) -> str:
    try:
        completed = subprocess.run(
            ["git", *args],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    if completed.returncode != 0:
        return ""
    return completed.stdout
