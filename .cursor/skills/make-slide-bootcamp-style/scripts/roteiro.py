"""Parser do roteiro markdown que vira deck ou guia. Saída sempre em pt-BR."""

from __future__ import annotations

import html
import re
import textwrap
from dataclasses import dataclass, field

ACCENTS = frozenset({"purple", "accent", "cyan", "green", "gold", "red", "silver", "orange"})
SLIDE_ACCENTS = ACCENTS - {"orange"}
FORMATS = frozenset({"deck", "guia", "estudo"})
SOURCE_ROLES = frozenset({"estudo", "operacao"})
_SKIP_LANG = frozenset({"comando", "codigo", "lang"})
_ENGLISH = frozenset({
    "the", "and", "with", "this", "that", "from", "your", "you", "for", "not",
    "are", "was", "have", "what", "when", "will", "into", "about", "their", "they",
})
_PORTUGUESE = frozenset({
    "de", "da", "do", "das", "dos", "que", "para", "com", "uma", "um", "não", "nao",
    "você", "voce", "em", "os", "as", "por", "como", "mais", "é", "ao", "se", "ou",
    "no", "na", "nos", "nas", "seu", "sua", "isso", "este", "esta", "antes", "depois",
    "não", "já", "sem", "até", "pelo", "pela",
})
_KEY_LINE = re.compile(r"^([A-Za-z][\w-]*)\s*:\s*(.*)$")
_WORD = re.compile(r"[A-Za-zÀ-ÿ']+")


class RoteiroError(ValueError):
    """Roteiro incompleto, cor inválida ou texto que não está em português."""


def require_accent(value: str) -> str:
    if value not in ACCENTS:
        raise RoteiroError(f"cor inválida '{value}'. Use: {', '.join(sorted(ACCENTS))}")
    return value


def require_slide_accent(value: str) -> str:
    """Acento de slide: vira data-accent, aurora e modificador de classe. Laranja fica só no guia."""
    require_accent(value)
    if value not in SLIDE_ACCENTS:
        raise RoteiroError(f"cor '{value}' serve em componente do guia, não como acento de slide")
    return value


def pipes(raw: str, count: int) -> list[str]:
    parts = [part.strip() for part in raw.split("|")]
    if len(parts) != count:
        raise RoteiroError(f"esperava {count} campos separados por '|' e recebi {len(parts)} em: {raw}")
    return parts


_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def rich(text: str, bold: str = "b") -> str:
    """Escapa HTML e converte **ênfase**, `código` e [texto](url)."""
    pieces: list[str] = []
    cursor = 0
    for match in _LINK.finditer(text):
        pieces.append(_emphasis(html.escape(text[cursor : match.start()], quote=False), bold))
        label = _emphasis(html.escape(match.group(1), quote=False), bold)
        href = html.escape(match.group(2), quote=True)
        pieces.append(f'<a href="{href}">{label}</a>')
        cursor = match.end()
    pieces.append(_emphasis(html.escape(text[cursor:], quote=False), bold))
    return "".join(pieces)


def _emphasis(safe: str, bold: str) -> str:
    safe = re.sub(r"\*\*(.+?)\*\*", rf"<{bold}>\1</{bold}>", safe)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", safe)


def attr(value: str) -> str:
    return html.escape(value, quote=True)


@dataclass
class Block:
    kind: str
    args: str
    fields: dict[str, list[str]] = field(default_factory=dict)

    def one(self, key: str, default: str | None = None) -> str:
        values = self.fields.get(key, [])
        if values:
            return values[0]
        if default is not None:
            return default
        raise RoteiroError(f":::{self.kind} exige '{key}'")

    def many(self, key: str) -> list[str]:
        return list(self.fields.get(key, []))


@dataclass(frozen=True)
class SourceRef:
    """Uma fonte declarada no frontmatter. O domínio fica no projeto, não na skill."""

    id: str
    papel: str
    path: str


@dataclass
class Roteiro:
    meta: dict[str, str]
    blocks: list[Block]
    sources: list[SourceRef] = field(default_factory=list)

    @property
    def formato(self) -> str:
        return self.meta["formato"]

    def source(self, source_id: str) -> SourceRef:
        found = next((item for item in self.sources if item.id == source_id), None)
        if found is None:
            known = ", ".join(item.id for item in self.sources) or "nenhuma"
            raise RoteiroError(f"fonte '{source_id}' não está no frontmatter. Declaradas: {known}")
        return found

    def page_title(self) -> str:
        if self.formato in {"guia", "estudo"}:
            prefix = "Guia de Leitura" if self.formato == "guia" else "Conceitos e implementação"
            dia = self.meta.get("dia", "").strip()
            papel = self.meta.get("papel", self.meta["titulo"]).strip()
            pieces = [piece for piece in (prefix, dia, papel) if piece]
            return " · ".join(pieces)
        return self.meta["titulo"]

    def assert_portuguese(self) -> None:
        idioma = self.meta.get("idioma", "pt-BR")
        if idioma != "pt-BR":
            raise RoteiroError(f"idioma '{idioma}' recusado: a skill gera somente pt-BR")
        sample = _visible_text(self)
        words = [word.lower() for word in _WORD.findall(sample)]
        english = sum(word in _ENGLISH for word in words)
        portuguese = sum(word in _PORTUGUESE for word in words)
        if english >= 6 and english > portuguese:
            raise RoteiroError(
                "o roteiro parece estar em inglês. Reescreva títulos, tags e corpo em português; "
                "termos do domínio (MATCHED, eval, Capture) podem ficar no original"
            )


def parse_roteiro(text: str) -> Roteiro:
    meta, sources, body = _frontmatter(text.lstrip("\ufeff"))
    missing = [key for key in ("formato", "titulo", "descricao") if not meta.get(key)]
    if missing:
        raise RoteiroError(f"frontmatter sem: {', '.join(missing)}")
    if meta["formato"] not in FORMATS:
        raise RoteiroError("formato deve ser deck, guia ou estudo")
    roteiro = Roteiro(meta=meta, blocks=_blocks(body), sources=sources)
    roteiro.assert_portuguese()
    return roteiro


def _frontmatter(text: str) -> tuple[dict[str, str], list[SourceRef], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise RoteiroError("o roteiro precisa abrir com frontmatter ---")
    try:
        end = next(index for index, line in enumerate(lines[1:], start=1) if line.strip() == "---")
    except StopIteration as exc:
        raise RoteiroError("frontmatter sem o --- de fechamento") from exc
    meta: dict[str, str] = {}
    sources: list[SourceRef] = []
    for line in lines[1:end]:
        if not line.strip():
            continue
        key, separator, value = line.partition(":")
        if not separator:
            raise RoteiroError(f"frontmatter inválido: {line}")
        if key.strip() == "fonte":
            sources.append(_source(_unquote(value.strip())))
            continue
        meta[key.strip()] = _unquote(value.strip())
    return meta, sources, "\n".join(lines[end + 1 :])


def _source(raw: str) -> SourceRef:
    parts = [part.strip() for part in raw.split("|")]
    if len(parts) != 3 or not all(parts):
        raise RoteiroError("fonte do frontmatter exige 'id | estudo|operacao | caminho'")
    source_id, papel, path = parts
    if papel not in SOURCE_ROLES:
        raise RoteiroError(f"papel de fonte '{papel}' inválido. Use estudo ou operacao")
    if any(char.isspace() for char in source_id):
        raise RoteiroError(f"id de fonte não pode ter espaço: {source_id}")
    return SourceRef(source_id, papel, path)


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _blocks(body: str) -> list[Block]:
    blocks: list[Block] = []
    current: Block | None = None
    literal_key: str | None = None
    literal_lines: list[str] = []

    def close_literal() -> None:
        nonlocal literal_key, literal_lines
        if current is not None and literal_key is not None:
            folded = textwrap.dedent("\n".join(literal_lines)).strip("\n")
            current.fields.setdefault(literal_key, []).append(folded)
        literal_key = None
        literal_lines = []

    def close_block() -> None:
        close_literal()
        if current is not None:
            blocks.append(current)

    for line in body.splitlines():
        ends_literal = line.startswith(":::") or _KEY_LINE.match(line) is not None
        if literal_key is not None and not ends_literal:
            literal_lines.append(line)
            continue
        if literal_key is not None:
            close_literal()
        if line.startswith(":::"):
            close_block()
            header = line[3:].strip()
            kind, _, args = header.partition(" ")
            current = Block(kind.strip(), args.strip())
            continue
        if current is None or not line.strip():
            continue
        matched = _KEY_LINE.match(line)
        if matched is None:
            raise RoteiroError(f"linha fora de uma chave: {line}")
        key, value = matched.group(1), matched.group(2).strip()
        if value == "|":
            literal_key = key
            literal_lines = []
        else:
            current.fields.setdefault(key, []).append(value)
    close_block()
    return blocks


def _visible_text(roteiro: Roteiro) -> str:
    chunks = [value for key, value in roteiro.meta.items() if key not in {"idioma", "formato"}]
    for block in roteiro.blocks:
        for key, values in block.fields.items():
            if key not in _SKIP_LANG:
                chunks.extend(values)
        chunks.append(block.args)
    text = "\n".join(chunks)
    return re.sub(r"`[^`]*`", " ", text)
