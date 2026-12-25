"""Bloqueio de CPF e e-mail antes de gravar a lição. Não prova ausência total."""

from __future__ import annotations

import re

_CPF = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
_EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def find_personal_data(*texts: str) -> str:
    """Devolve o tipo encontrado, sem o valor. Vazio se nada casar."""
    blob = "\n".join(texts)
    if _CPF.search(blob):
        return "cpf"
    if _EMAIL.search(blob):
        return "email"
    return ""
