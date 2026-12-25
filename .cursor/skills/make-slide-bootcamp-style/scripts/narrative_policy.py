"""Contrato narrativo dos três formatos. Falha o build; não julga se a analogia ensina."""

from __future__ import annotations

import re

from roteiro import Block, Roteiro, RoteiroError, SourceRef

_PROFILES = frozenset({"leitura-dark-factory", "estudo-dark-factory", "deck-dark-factory"})
_SECRET = re.compile(r"(?<![A-Za-z])(?:sk-[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{8}|ghp_[A-Za-z0-9]{10,})")
_TICK = re.compile(r"^\d+$")


class NarrativePolicy:
    """Aplica o perfil declarado no frontmatter. Sem perfil, o roteiro antigo continua válido."""

    def check(self, roteiro: Roteiro) -> None:
        self._secrets(roteiro)
        profile = roteiro.meta.get("perfil", "").strip()
        if not profile:
            return
        if profile not in _PROFILES:
            known = ", ".join(sorted(_PROFILES))
            raise RoteiroError(f"perfil '{profile}' desconhecido. Use: {known}")
        expected = {
            "leitura-dark-factory": "guia",
            "estudo-dark-factory": "estudo",
            "deck-dark-factory": "deck",
        }[profile]
        if roteiro.formato != expected:
            raise RoteiroError(f"perfil {profile} exige formato {expected}")
        if not roteiro.sources:
            raise RoteiroError("o perfil narrativo exige ao menos uma linha 'fonte:' no frontmatter")
        if profile == "leitura-dark-factory":
            self._guide(roteiro)
        elif profile == "estudo-dark-factory":
            self._study(roteiro)
        else:
            self._deck(roteiro)

    def _guide(self, roteiro: Roteiro) -> None:
        for section_id, blocks in _sections(roteiro, "secao"):
            rhythm = next((block.one("ritmo", "estrito") for block in blocks if block.kind == "secao"), "estrito")
            if rhythm == "fecho":
                self._closing(section_id, blocks)
                continue
            if rhythm != "estrito":
                raise RoteiroError(f"seção {section_id}: ritmo '{rhythm}' inválido. Use estrito ou fecho")
            self._strict_guide(section_id, blocks, roteiro)

    def _strict_guide(self, section_id: str, blocks: list[Block], roteiro: Roteiro) -> None:
        kinds = [block.kind for block in blocks if block.kind not in {"secao", "rodape"}]
        required = ("imagine", "conceito", "caso", "leve")
        missing = [kind for kind in required if kind not in kinds]
        if missing:
            raise RoteiroError(f"seção {section_id} sem {', '.join(missing)}. O ritmo é Imagine, Conceito, Caso, Leve daqui")
        positions = [kinds.index(kind) for kind in required]
        if positions != sorted(positions):
            raise RoteiroError(f"seção {section_id} fora de ordem. Exija imagine, depois conceito, depois caso, e leve por último")
        if kinds[-1] != "leve":
            raise RoteiroError(f"seção {section_id}: o último bloco precisa ser :::leve")
        for block in blocks:
            if block.kind in {"conceito", "caso"}:
                self._cited(roteiro, block, {"estudo"})
    def _closing(self, section_id: str, blocks: list[Block]) -> None:
        if not any(block.kind == "checagem" for block in blocks):
            raise RoteiroError(f"seção {section_id} com ritmo fecho precisa de :::checagem")

    def _study(self, roteiro: Roteiro) -> None:
        for section_id, blocks in _sections(roteiro, "estudo", "faixa"):
            opener = blocks[0].kind
            if opener == "estudo" and any(block.kind == "beat" for block in blocks):
                raise RoteiroError(f"faixa {section_id}: conceito não leva :::beat. O comando mora na faixa de implementação")
            if opener == "estudo" and not any(block.kind == "conceito" for block in blocks):
                raise RoteiroError(f"faixa {section_id}: :::estudo exige :::conceito com fonte")
            for block in blocks:
                if block.kind == "conceito":
                    self._cited(roteiro, block, {"estudo"})
                if block.kind == "beat":
                    self._beat(roteiro, section_id, block)

    def _beat(self, roteiro: Roteiro, section_id: str, block: Block) -> None:
        number = block.args.strip()
        if not re.fullmatch(r"\d{2}", number):
            raise RoteiroError(f"faixa {section_id}: :::beat exige dois dígitos, como :::beat 01")
        for key in ("titulo", "porque", "comando", "prova", "se_falhar"):
            if not block.one(key, "").strip():
                raise RoteiroError(f"beat {number} sem '{key}'")
        self._cited(roteiro, block, {"operacao"})
        writes = block.one("escreve", "nao")
        if writes not in {"nao", "sim", "so-leitura"}:
            raise RoteiroError(f"beat {number}: escreve deve ser nao, sim ou so-leitura")
        if writes == "sim" and "não" not in block.one("se_falhar").lower() and "nao" not in block.one("se_falhar").lower():
            raise RoteiroError(f"beat {number}: se escreve é sim, se_falhar diz o que não editar")

    def _deck(self, roteiro: Roteiro) -> None:
        mode = "assistir"
        ticks: list[int] = []
        acts = [block for block in roteiro.blocks if block.kind == "ato"]
        if not 3 <= len(acts) <= 6:
            raise RoteiroError("deck com perfil narrativo precisa de 3 a 6 atos")
        for block in roteiro.blocks:
            if block.kind == "ato":
                mode = block.one("modo", "assistir")
                if mode not in {"assistir", "executar", "fechar"}:
                    raise RoteiroError(f"modo '{mode}' inválido. Use assistir, executar ou fechar")
                ticks = []
                continue
            if block.kind == "relogio":
                if mode != "assistir":
                    raise RoteiroError(":::relogio só existe dentro de um ato com modo assistir")
                self._cited(roteiro, block, {"estudo", "operacao"})
                tick = block.one("tick")
                if not _TICK.fullmatch(tick):
                    raise RoteiroError(":::relogio tick precisa ser um inteiro")
                ticks.append(int(tick))
                if ticks != list(range(ticks[0], ticks[0] + len(ticks))):
                    raise RoteiroError("os ticks de um ato precisam ser consecutivos, sem buraco")
            if block.kind == "executar" and mode != "executar":
                raise RoteiroError(":::executar só existe dentro de um ato com modo executar")
            if block.kind == "executar":
                self._cited(roteiro, block, {"operacao"})

    def _cited(self, roteiro: Roteiro, block: Block, roles: set[str]) -> None:
        source = roteiro.source(block.one("fonte"))
        if source.papel not in roles:
            expected = " ou ".join(sorted(roles))
            raise RoteiroError(
                f":::{block.kind} cita '{source.id}', de papel {source.papel}. Esse bloco aceita: {expected}"
            )

    def _secrets(self, roteiro: Roteiro) -> None:
        chunks = list(roteiro.meta.values())
        chunks.extend(source.path for source in roteiro.sources)
        for block in roteiro.blocks:
            chunks.extend(block.fields.get("comando", []))
            chunks.extend(block.fields.get("codigo", []))
        if _SECRET.search("\n".join(chunks)):
            raise RoteiroError("o roteiro parece conter uma chave. Use <CHAVE> e tire o segredo da fonte")


def _sections(roteiro: Roteiro, *openers: str) -> list[tuple[str, list[Block]]]:
    sections: list[tuple[str, list[Block]]] = []
    current: list[Block] = []
    current_id = ""
    for block in roteiro.blocks:
        if block.kind in openers:
            if current:
                sections.append((current_id, current))
            current_id = block.args.split()[0] if block.args else block.kind
            current = [block]
            continue
        if current:
            current.append(block)
    if current:
        sections.append((current_id, current))
    if not sections:
        raise RoteiroError(f"nenhuma seção ::: {' ou '.join(openers)}")
    return sections


def source_by_id(roteiro: Roteiro, source_id: str) -> SourceRef:
    return roteiro.source(source_id)
