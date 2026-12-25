"""Matcher determinístico: comando shell → deny | pr | ask | allow."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from config.agent_policies.contract import (
    AgentPoliciesContract,
    PolicyFamily,
    PolicyPattern,
)
from config.agent_policies.profile import ProjectProfile, default_profile

Action = Literal["deny", "pr", "ask", "allow"]
_PRECEDENCE: tuple[str, ...] = ("deny", "pr", "ask")


@dataclass(frozen=True, slots=True)
class PolicyDecision:
    """Decisão auditável do matcher compartilhado."""

    action: Action
    family_id: str | None
    pattern_id: str | None
    message: str
    severity: str | None = None


def match_command(
    command: str,
    contract: AgentPoliciesContract,
    *,
    extra_family_ids: frozenset[str] | None = None,
    profile: ProjectProfile | None = None,
) -> PolicyDecision:
    """Avalia ``command`` contra famílias ativas.

    Precedência: deny, depois pr, depois ask, senão allow.
    Fora do catálogo → allow.
    """
    families = contract.active_families(extra_family_ids)
    active_profile = profile if profile is not None else default_profile()
    for severity in _PRECEDENCE:
        hit = _first_match(
            command, families, severity=severity, profile=active_profile
        )
        if hit is None:
            continue
        family, pattern = hit
        return PolicyDecision(
            action=_action_for(severity),
            family_id=family.id,
            pattern_id=pattern.id,
            message=f"[{family.id}/{pattern.id}] {pattern.message}",
            severity=severity,
        )
    return PolicyDecision(
        action="allow",
        family_id=None,
        pattern_id=None,
        message="allow",
        severity=None,
    )


_ACTION_BY_SEVERITY: dict[str, Action] = {
    "deny": "deny",
    "pr": "pr",
    "ask": "ask",
}


def _action_for(severity: str) -> Action:
    try:
        return _ACTION_BY_SEVERITY[severity]
    except KeyError as exc:
        raise ValueError(f"severidade desconhecida: {severity}") from exc


def _first_match(
    command: str,
    families: tuple[PolicyFamily, ...],
    *,
    severity: str,
    profile: ProjectProfile,
) -> tuple[PolicyFamily, PolicyPattern] | None:
    for family in families:
        for pattern in family.patterns:
            if pattern.severity != severity:
                continue
            if _pattern_matches(command, pattern, profile):
                return family, pattern
    return None


def _pattern_matches(
    command: str,
    pattern: PolicyPattern,
    profile: ProjectProfile,
) -> bool:
    if pattern.match.search(command) is None:
        return False
    if pattern.prod_gate == "none":
        return True
    has_marker = _has_prod_marker(command, profile.prod_markers)
    has_catalog = _has_catalog_suffix(command, profile.catalog_suffix)
    if pattern.prod_gate == "airflow":
        return has_marker
    if pattern.prod_gate == "catalog":
        return has_catalog
    if pattern.prod_gate == "either":
        return has_marker or has_catalog
    return False


def _has_prod_marker(command: str, markers: tuple[str, ...]) -> bool:
    return any(marker and marker in command for marker in markers)


_CATALOG_REF = re.compile(r"\b([A-Za-z_][\w]*)(?:\.[\w]+)+")


def _has_catalog_suffix(command: str, suffix: str) -> bool:
    if not suffix:
        return False
    return any(match.group(1).endswith(suffix) for match in _CATALOG_REF.finditer(command))
