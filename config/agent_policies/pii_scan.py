"""Motor do pii-scan: diff preparado, CPF e e-mail mascarados."""

from __future__ import annotations

import argparse
import fnmatch
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from config.agent_policies.profile import load_project_profile

_CPF = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
_EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_CPF_MASK = "***.***.***-**"
_EMAIL_MASK = "***@***"
_UNREADABLE = "o diff não pôde ser lido\n"
_HEADER_PREFIXES = ("diff --git ", "index ", "--- ", "+++ ", "@@", "new file", "deleted file")


@dataclass(frozen=True, slots=True)
class PiiFinding:
    """Achado sem o valor cru."""

    path: str
    kind: str
    masked: str


def scan_repo(repo: Path, allow: tuple[str, ...] = ()) -> tuple[int, str]:
    """Lê ``git diff --cached``. Exit 1 com máscara, 0 se o diff legível está limpo."""
    diff = _read_cached_diff(repo)
    if diff is None:
        return 1, _UNREADABLE
    if not diff.strip():
        return 0, ""
    findings = tuple(_scan_diff(diff, allow))
    if not findings:
        return 0, ""
    lines = [f"{item.path}: {item.kind} {item.masked}" for item in findings]
    return 1, "\n".join(lines) + "\n"


def _read_cached_diff(repo: Path) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "diff", "--cached", "--no-color", "--unified=0"],
            cwd=repo,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout


def _scan_diff(diff: str, allow: tuple[str, ...]) -> list[PiiFinding]:
    current = ""
    seen: set[tuple[str, str]] = set()
    findings: list[PiiFinding] = []
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            current = _path_from_header(line)
            continue
        if _is_header(line) or _path_allowed(current, allow):
            continue
        for kind, masked in _kinds_in(line):
            key = (current or "(diff)", kind)
            if key in seen:
                continue
            seen.add(key)
            findings.append(PiiFinding(path=key[0], kind=kind, masked=masked))
    return findings


def _kinds_in(line: str) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    if _CPF.search(line):
        found.append(("cpf", _CPF_MASK))
    if _EMAIL.search(line):
        found.append(("email", _EMAIL_MASK))
    return found


def _path_from_header(line: str) -> str:
    marker = " b/"
    index = line.rfind(marker)
    if index == -1:
        return ""
    return line[index + len(marker) :].strip()


def _is_header(line: str) -> bool:
    return line.startswith(_HEADER_PREFIXES)


def _path_allowed(path: str, patterns: tuple[str, ...]) -> bool:
    rel = path.replace("\\", "/").lstrip("./")
    for pattern in patterns:
        pat = pattern.replace("\\", "/").lstrip("./")
        if pat and fnmatch.fnmatch(rel, pat):
            return True
    return False


def main(argv: list[str] | None = None) -> int:
    """CLI da skill. Não é git hook."""
    parser = argparse.ArgumentParser(prog="python -m config.agent_policies.pii_scan")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--profile", type=Path, default=None)
    args = parser.parse_args(argv)
    allow = load_project_profile(args.profile).pii_allow
    code, text = scan_repo(args.repo, allow=allow)
    if text:
        sys.stdout.write(text)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
