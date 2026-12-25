"""Renderização do guia — rótulos Por dentro / Na planta."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from render_guia import GuiaRenderer  # noqa: E402
from roteiro import Block  # noqa: E402


def test_labeled_prefix_only_on_first_paragraph() -> None:
    renderer = GuiaRenderer()
    block = Block(
        "conceito",
        "",
        {"p": ["Primeira frase.", "Segunda frase sem rótulo."]},
    )
    html_out = renderer._conceito(block)
    assert html_out.count("<strong>Por dentro.</strong>") == 1
    assert "Segunda frase sem rótulo." in html_out
    assert html_out.index("Primeira frase.") < html_out.index("Segunda frase")
