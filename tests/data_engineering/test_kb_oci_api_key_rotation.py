"""Tasks 155–158 — KB oci-vault: rotação de API key com múltiplos usuários de SO.

Seam: os markdowns do KB e da skill (o que o agente lê). Cobre espelho
`.claude/` ↔ `.cursor/`, referências nos índices, guardrail de SI (nenhuma
credencial real), marcadores de fonte e âncoras de conteúdo da lição central.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
RUNTIMES = (".claude", ".cursor")

CONCEPT = "concepts/api-key-signing.md"
ROTATION = "patterns/api-key-rotation-multi-os-user.md"
TROUBLESHOOTING = "patterns/auth-troubleshooting.md"
NEW_FILES = (CONCEPT, ROTATION, TROUBLESHOOTING)

# Arquivos fora de kb/oci-vault editados no slug (relativos ao runtime).
EDITED_OUTSIDE_KB = (
    "kb/_index.yaml",
    "skills/cloud-secrets/SKILL.md",
    "kb/airflow/quick-reference.md",
)
# Arquivos do slug varridos pelo guardrail de SI (relativos ao runtime).
SI_SCAN = (
    *(f"kb/oci-vault/{rel}" for rel in NEW_FILES),
    "kb/oci-vault/index.md",
    "kb/oci-vault/quick-reference.md",
    "kb/oci-vault/concepts/auth-dual.md",
    *EDITED_OUTSIDE_KB,
)

# OCID com sufixo real (placeholder permitido: `ocid1.<tipo>.oc1..<PLACEHOLDER>`).
_REAL_OCID = re.compile(r"ocid1\.[a-z0-9]+\.oc1\.[a-z0-9-]*\.[a-z0-9]{8,}")
# Fingerprint em hex real (placeholder permitido: `xx:xx:...`).
_REAL_FINGERPRINT = re.compile(r"(?i)\b(?:[0-9a-f]{2}:){15}[0-9a-f]{2}\b")
_PEM_BLOCK = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
# Fatiamento do valor lido (ex.: `v[:12]`) — o smoke não pode imprimir trecho do secret.
_SECRET_SLICE = re.compile(r"\w\[\s*:\s*\d+\s*\]")

_FONTE_DOC = "> Fonte: documentação OCI"
_FONTE_PROD = "> Fonte: observado em produção (2026-11-03)"


def _read(runtime: str, rel: str) -> str:
    path = REPO_ROOT / runtime / rel
    assert path.is_file(), path
    return path.read_text(encoding="utf-8")


def _kb(rel: str, runtime: str = ".claude") -> str:
    return _read(runtime, f"kb/oci-vault/{rel}")


def _frontmatter_description(text: str) -> str:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, "frontmatter ausente"
    front = match.group(1)
    start = front.index("description:")
    tail = front[start:]
    end = re.search(r"\n[a-z_-]+:", tail[len("description:") :])
    return tail if end is None else tail[: len("description:") + end.start()]


# --- Task 155 (esqueleto; 156–158 só acrescentam arquivos) ---------------------


@pytest.mark.parametrize("rel", NEW_FILES)
def test_arquivos_novos_espelhados(rel: str) -> None:
    assert _kb(rel, ".claude") == _kb(rel, ".cursor")


@pytest.mark.parametrize("rel", NEW_FILES)
@pytest.mark.parametrize("runtime", RUNTIMES)
def test_indices_referenciam_arquivos_novos(rel: str, runtime: str) -> None:
    assert rel in _kb("index.md", runtime)
    assert rel in _kb("quick-reference.md", runtime)
    index_yaml = _read(runtime, "kb/_index.yaml")
    oci_block = index_yaml[index_yaml.index("\n  oci-vault:") :]
    oci_block = oci_block[: oci_block.index("\n\n")]
    assert rel in oci_block
    assert "rotação de API key" in oci_block


@pytest.mark.parametrize("rel", SI_SCAN)
@pytest.mark.parametrize("runtime", RUNTIMES)
def test_guardrail_si_sem_credencial_real(rel: str, runtime: str) -> None:
    text = _read(runtime, rel)
    assert _REAL_OCID.search(text) is None, f"OCID real em {runtime}/{rel}"
    assert _REAL_FINGERPRINT.search(text) is None, (
        f"fingerprint real em {runtime}/{rel}"
    )
    assert _PEM_BLOCK.search(text) is None, f"bloco PEM em {runtime}/{rel}"


@pytest.mark.parametrize("rel", NEW_FILES)
def test_marcadores_de_fonte(rel: str) -> None:
    lines = [
        ln.strip() for ln in _kb(rel).splitlines() if ln.strip().startswith("> Fonte:")
    ]
    assert lines, f"{rel} sem marcador de fonte"
    for line in lines:
        assert line.startswith((_FONTE_DOC, _FONTE_PROD)), line


def test_concept_distingue_auth_de_conteudo() -> None:
    text = _kb(CONCEPT)
    for anchor in (
        "~/.oci/config",
        "$HOME/.oci",
        "fingerprint",
        "key_file",
        "OCID",
        "PEM",
    ):
        assert anchor in text, anchor
    assert "config do projeto" in text
    assert "trio" in text.lower()


# --- Task 156 -----------------------------------------------------------------


def test_rotacao_licao_central_no_topo() -> None:
    text = _kb(ROTATION)
    assert "## Checklist" in text
    topo = text[: text.index("## Checklist")]
    for anchor in ("airflow", "hadoop", "cada usuário de SO", "fingerprint", "config"):
        assert anchor in topo, anchor


def test_rotacao_smoke_sem_profile_e_sem_vazar() -> None:
    text = _kb(ROTATION)
    assert "--noprofile --norc" in text
    assert ".venv/bin/python" in text
    assert "len(" in text
    assert _SECRET_SLICE.search(text) is None


def test_rotacao_sem_restart_default() -> None:
    text = _kb(ROTATION)
    assert "não reiniciar" in text.lower()
    assert "systemd" in text
    assert "OCI_CONFIG_FILE" in text


def test_rotacao_sem_downtime() -> None:
    text = _kb(ROTATION)
    lower = text.lower()
    assert "sem downtime" in lower
    assert "key antiga" in lower and "ativa" in lower


# Revisão humana (2026-11-04): ancorar nos comandos, não em "700"/"600" soltos no texto.
_DIR_700 = re.compile(
    r"install -d -m 700 -o <os_user> -g <os_user> /home/<os_user>/\.oci\b"
)
_CHMOD_600 = re.compile(
    r"chmod 600 /home/<os_user>/\.oci/config /home/<os_user>/\.oci/<key>\.pem"
)
_CHOWN = re.compile(r"chown -R <os_user>:<os_user> /home/<os_user>/\.oci\b")


def test_rotacao_permissoes_por_usuario() -> None:
    text = _kb(ROTATION)
    checklist = text[text.index("## Checklist") : text.index("## Teste rápido")]
    assert _DIR_700.search(checklist), "diretório .oci em 700 por usuário de SO"
    assert _CHMOD_600.search(checklist), "config e PEM em 600 por usuário de SO"
    assert _CHOWN.search(checklist), "dono = o próprio usuário de SO"


# --- Task 157 -----------------------------------------------------------------


def test_troubleshooting_cobre_sintomas() -> None:
    text = _kb(TROUBLESHOOTING)
    for anchor in (
        "401",
        "NotAuthenticated",
        "403",
        "InvalidKeyFilePath",
        "read secret-bundles",
    ):
        assert anchor in text, anchor
    assert "manual ok, dag falha" in text.lower()


def test_troubleshooting_dois_anti_patterns() -> None:
    text = _kb(TROUBLESHOOTING)
    assert text.count("### Anti-pattern") >= 2
    lower = text.lower()
    assert "só um usuário de so" in lower
    assert "sem editar" in lower


# --- Task 158 -----------------------------------------------------------------


@pytest.mark.parametrize("runtime", RUNTIMES)
def test_skill_cloud_secrets_gatilhos(runtime: str) -> None:
    description = _frontmatter_description(
        _read(runtime, "skills/cloud-secrets/SKILL.md")
    )
    for anchor in ("401", "rotação", "InvalidKeyFilePath", "get_secret_bundle"):
        assert anchor in description, anchor


@pytest.mark.parametrize("runtime", RUNTIMES)
def test_airflow_cross_link(runtime: str) -> None:
    text = _read(runtime, "kb/airflow/quick-reference.md")
    assert "oci-vault/patterns/auth-troubleshooting.md" in text


@pytest.mark.parametrize("runtime", RUNTIMES)
def test_auth_dual_ponteiro(runtime: str) -> None:
    text = _kb("concepts/auth-dual.md", runtime)
    for name in (
        "api-key-signing.md",
        "api-key-rotation-multi-os-user.md",
        "auth-troubleshooting.md",
    ):
        assert name in text, name


@pytest.mark.parametrize("rel", EDITED_OUTSIDE_KB)
def test_arquivos_editados_espelhados(rel: str) -> None:
    assert _read(".claude", rel) == _read(".cursor", rel)
