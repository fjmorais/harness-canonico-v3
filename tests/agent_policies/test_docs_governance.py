"""Task 139 — playbook, três estados da §1.3 e ADR 010."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def test_playbook_two_portals_three_policies() -> None:
    text = (REPO / "docs" / "governance-playbook.md").read_text(encoding="utf-8")
    lowered = text.lower()
    assert "azure devops" in lowered
    assert "github" in lowered
    assert "main" in lowered
    assert "master" in lowered
    assert "pull request" in lowered
    assert "revisor" in lowered
    assert "autor" in lowered
    assert "prod-*" in text
    assert "api" in lowered
    assert "az repos policy" not in lowered
    assert "api.github.com" not in lowered


def _flat(text: str) -> str:
    return " ".join(text.lower().split())


def test_seguranca_three_states_without_remote_claim() -> None:
    md = (REPO / ".claude" / "rules" / "seguranca.md").read_text(encoding="utf-8")
    mdc = (REPO / ".cursor" / "rules" / "seguranca.mdc").read_text(encoding="utf-8")
    for text in (md, mdc):
        lowered = _flat(text)
        assert "freio local" in lowered
        assert "playbook" in lowered
        assert "remote aplicado" in lowered
        assert "não afirma que o remote deste repositório está protegido" in lowered


def test_guide_and_cheatsheet_three_states() -> None:
    guide = (REPO / "docs" / "guia" / "06-seguranca.html").read_text(encoding="utf-8")
    sheet = (REPO / "docs" / "agent-policies-cheatsheet.md").read_text(encoding="utf-8")
    for text in (guide, sheet):
        lowered = _flat(text)
        assert "freio local" in lowered
        assert "playbook" in lowered
        assert "remote aplicado" in lowered
        assert "não afirma que o remote deste repositório está protegido" in lowered


def test_adr_010_indexed_with_wonts() -> None:
    adr = (REPO / "docs" / "adr" / "010-governance-reforcada.md").read_text(encoding="utf-8")
    index = (REPO / "docs" / "adr" / "README.md").read_text(encoding="utf-8")
    assert "010" in index
    assert "010-governance-reforcada.md" in index
    lowered = adr.lower()
    assert "won't" in lowered or "wont" in lowered
    assert "prod-*" in adr
    assert "policy officer" in lowered
    assert "api de portal" in lowered
