"""Sinais locais são controles de consistência. Não descobrem credenciais ou endpoints."""

from __future__ import annotations

import os
import re

from .contracts import require

ALIASES = {
    "prod": "production",
    "prd": "production",
    "production": "production",
    "homolog": "staging",
    "hml": "staging",
    "staging": "staging",
    "qa": "test",
    "test": "test",
    "dev": "development",
    "development": "development",
    "local": "local",
}


def detect(intent: dict, *, dispatch: bool = False) -> dict:
    expected = intent["environment"]
    target = intent["target"]
    signals = {}
    for key in ("HARNESS_RUNTIME_ENVIRONMENT", "APP_ENV", "DEPLOYMENT_ENV"):
        if key in os.environ:
            observed = ALIASES.get(os.environ[key].strip().lower())
            require(observed == expected, f"{key} ausente do catálogo ou divergente")
            signals[key] = observed
    if "HARNESS_RUNTIME_TARGET" in os.environ:
        require(
            os.environ["HARNESS_RUNTIME_TARGET"] == target, "destino real divergente"
        )
    if re.search(r"(^|[-_])(prod|prd|production)([-_]|$)", target):
        require(expected == "production", "indicador produtivo no destino")
    if dispatch:
        if expected != "local" or target != "workspace":
            require(
                "HARNESS_RUNTIME_ENVIRONMENT" in signals
                and os.environ.get("HARNESS_RUNTIME_TARGET") == target,
                "o executor deve informar ambiente e destino observados",
            )
        require(
            expected != "production" or intent["effect"] == "read",
            "mutação em produção bloqueada",
        )
    return signals
