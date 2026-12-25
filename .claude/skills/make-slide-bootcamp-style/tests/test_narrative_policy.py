"""Contrato mecânico dos três perfis. A rubrica semântica fica fora daqui."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from narrative_policy import NarrativePolicy  # noqa: E402
from roteiro import RoteiroError, parse_roteiro  # noqa: E402

PROFILES = ROOT / "profiles"


def _guide(body: str, *, profile: str = "leitura-dark-factory") -> str:
    return f"""---
formato: guia
titulo: Leitura de exemplo
descricao: Roteiro sintético para o contrato narrativo do guia.
dia: Dia 0
papel: Leitor
idioma: pt-BR
perfil: {profile}
fonte: aula | estudo | caderno de aula
fonte: planta | estudo | caso de laboratório
---
:::hero
tag: Exemplo
eyebrow: Guia
titulo: Antes de agir,
destaque: entenda a prova.
lede: Um roteiro curto para o contrato.
citacao: Verde pelo motivo certo.
glosa: A frase que amarra o exemplo.
papel: Leitor
lentes: Quem decide e quem executa
limite: Só o conceito.
{body}
"""


def _section(extra: str = "", rhythm: str = "") -> str:
    rhythm_line = f"ritmo: {rhythm}\n" if rhythm else ""
    return f"""
:::secao historia
num: 01
toc: História
kicker: A cena
cor: gold
titulo: A prova mora fora da conversa.
intro: O exemplo separa analogia, conceito e caso.
{rhythm_line}{extra}
"""


def test_guia_estrito_aceita_o_ritmo() -> None:
    text = _guide(
        _section(
            """
:::imagine
cor: gold
cena: Um fiscal confere o recibo, não a memória de quem fechou o caixa.

:::conceito
fonte: aula
p: Correto é o que um juiz externo consegue recusar.

:::caso
fonte: planta
p: No laboratório, o recibo fica em disco e o chat não substitui o arquivo.

:::leve
cor: gold
frase: Sem arquivo, o trabalho não terminou.
"""
        )
    )
    NarrativePolicy().check(parse_roteiro(text))


def test_guia_estrito_recusa_secao_incompleta() -> None:
    text = _guide(_section(":::leve\ncor: gold\nfrase: Faltou o miolo.\n"))
    with pytest.raises(RoteiroError, match="Imagine, Conceito, Caso"):
        NarrativePolicy().check(parse_roteiro(text))


def test_guia_estrito_recusa_ordem_invertida() -> None:
    text = _guide(
        _section(
            """
:::caso
fonte: planta
p: O caso veio antes do conceito.

:::imagine
cor: gold
cena: A cena chegou tarde.

:::conceito
fonte: aula
p: O conceito explica o caso.

:::leve
cor: gold
frase: A ordem também é contrato.
"""
        )
    )
    with pytest.raises(RoteiroError, match="fora de ordem"):
        NarrativePolicy().check(parse_roteiro(text))


def test_fecho_exige_checagem() -> None:
    text = _guide(_section(":::leve\ncor: green\nfrase: Só uma frase.\n", rhythm="fecho"))
    with pytest.raises(RoteiroError, match="checagem"):
        NarrativePolicy().check(parse_roteiro(text))


def test_fonte_de_papel_errado_falha() -> None:
    text = _guide(
        _section(
            """
:::imagine
cor: gold
cena: A analogia fica no cotidiano.

:::conceito
fonte: planta
p: Este conceito citou a fonte errada de propósito.

:::caso
fonte: planta
p: O caso está na planta.

:::leve
cor: gold
frase: O papel da fonte importa.
"""
        )
    ).replace("fonte: planta | estudo | caso de laboratório", "fonte: planta | operacao | caso de laboratório")
    with pytest.raises(RoteiroError, match="papel"):
        NarrativePolicy().check(parse_roteiro(text))


def test_estudo_separa_conceito_e_beat() -> None:
    text = """---
formato: estudo
titulo: Estudo de exemplo
descricao: Roteiro sintético de conceito e implementação.
dia: Dia 0
papel: Prática
idioma: pt-BR
perfil: estudo-dark-factory
fonte: aula | estudo | caderno
fonte: bancada | operacao | roteiro de bancada
---
:::hero
tag: Exemplo
eyebrow: Estudo
titulo: Primeiro entenda,
destaque: depois rode.
lede: Conceito numa faixa, comando na outra.
citacao: O comando não explica o conceito.
glosa: Separe as faixas.
papel: Prática
lentes: Leitura e bancada
limite: Um beat.

:::estudo ideia
num: 01
toc: Ideia
kicker: Conceito
cor: purple
titulo: O juiz não é quem escreve.
intro: A faixa de conceito não carrega comando.

:::conceito
fonte: aula
p: Um eval é um comando que pode falhar.

:::faixa bancada
num: 02
toc: Bancada
kicker: Implementação
cor: green
titulo: Rode e guarde o recibo.
intro: O beat cita a fonte de operação.

:::beat 01
titulo: Conferir o recibo
selo: leitura
fonte: bancada
porque: Sem o arquivo, a frase do chat não prova nada.
comando: |
  echo recibo
prova: A saída contém a palavra recibo.
se_falhar: Pare e leia a mensagem. Não edite o contrato.
escreve: nao
"""
    NarrativePolicy().check(parse_roteiro(text))


def test_beat_dentro_de_conceito_falha() -> None:
    text = """---
formato: estudo
titulo: Estudo de exemplo
descricao: Beat no lugar errado.
idioma: pt-BR
perfil: estudo-dark-factory
fonte: aula | estudo | caderno
fonte: bancada | operacao | bancada
---
:::hero
tag: Exemplo
eyebrow: Estudo
titulo: Faixa,
destaque: única.
lede: Este exemplo deve falhar.
citacao: Conceito sem comando.
glosa: Falha esperada.
papel: Prática
lentes: Uma
limite: Nenhum.

:::estudo ideia
num: 01
toc: Ideia
kicker: Conceito
titulo: Conceito puro.
intro: Não há comando aqui.

:::conceito
fonte: aula
p: Explicação sem bancada.

:::beat 01
titulo: Comando indevido
fonte: bancada
porque: Não deveria estar aqui.
comando: echo oi
prova: Sai oi.
se_falhar: Pare.
escreve: nao
"""
    with pytest.raises(RoteiroError, match="não leva"):
        NarrativePolicy().check(parse_roteiro(text))


def test_deck_relogio_fora_de_assistir_falha() -> None:
    text = """---
formato: deck
titulo: Deck de exemplo
descricao: Três atos sintéticos para o relógio.
idioma: pt-BR
perfil: deck-dark-factory
fonte: aula | estudo | roteiro da aula
fonte: bancada | operacao | passos da bancada
---
:::ato ABERTURA purple Abertura
modo: assistir

:::titulo
tag: Exemplo
titulo: Uma tese
destaque: por vez.
lede: O deck de exemplo cabe em três atos.

:::ato CHAO gold Chão
modo: executar

:::relogio
fonte: aula
tick: 1
tese: Este relógio está no modo errado.
comando: echo agora
observavel: A pessoa vê a frase na tela.

:::ato FECHO green Fecho
modo: fechar

:::fecho
tag: Fim
titulo: Uma ideia
destaque: ficou.
corpo: O exemplo fecha o ato.
passos: ver → *provar*
"""
    with pytest.raises(RoteiroError, match="modo assistir"):
        NarrativePolicy().check(parse_roteiro(text))


def test_chave_no_comando_falha() -> None:
    text = _guide(
        _section(
            """
:::imagine
cor: gold
cena: A cena não tem segredo.

:::conceito
fonte: aula
p: O conceito também não.

:::codigo
codigo: |
  export TOKEN=sk-abcdefghijklmnopqrstuvwxyz

:::caso
fonte: planta
p: O caso aponta o laboratório.

:::leve
cor: gold
frase: Segredo não entra no roteiro.
"""
        )
    )
    with pytest.raises(RoteiroError, match="chave"):
        NarrativePolicy().check(parse_roteiro(text))


def test_perfis_yaml_batem_com_a_politica() -> None:
    from narrative_policy import _PROFILES

    found = set()
    for path in PROFILES.glob("*.yaml"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("id:"):
                found.add(line.split(":", 1)[1].strip())
    assert found == set(_PROFILES)


def test_exemplos_da_skill_nao_citam_o_dominio_do_projeto() -> None:
    banned = ("northwind", "north wind")
    for path in (ROOT / "examples").glob("*.md"):
        lowered = path.read_text(encoding="utf-8").lower()
        for word in banned:
            assert word not in lowered, path.name
