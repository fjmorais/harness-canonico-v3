"""Lock exclusivo do sistema operacional. Cai quando o processo morre."""

from __future__ import annotations

import fcntl
from pathlib import Path
from types import TracebackType
from typing import TextIO


class LedgerLock:
    """``flock`` em arquivo irmão do ledger. Não cobre o shell."""

    def __init__(self, ledger: Path) -> None:
        self._path = Path(str(ledger) + ".lock")
        self._handle: TextIO | None = None

    def __enter__(self) -> LedgerLock:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        handle = self._path.open("a+")
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        except OSError:
            handle.close()
            raise
        self._handle = handle
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        handle = self._handle
        self._handle = None
        if handle is None:
            return
        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
        handle.close()
