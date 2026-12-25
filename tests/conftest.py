"""A mini-árvore golden não entra no pytest.

O ``run`` do eval-gate é quem executa ``tests/eval_golden``. Sem este
ignore, arquivos ``test_*.py`` do caso de refactor colidem na coleta.
"""

from __future__ import annotations

from pathlib import Path

import pytest


def pytest_ignore_collect(collection_path: Path, config: pytest.Config) -> bool:
    """Ignora a suíte congelada. Os testes do kernel ficam em ``tests/eval_gate``."""
    del config
    return "eval_golden" in collection_path.parts
