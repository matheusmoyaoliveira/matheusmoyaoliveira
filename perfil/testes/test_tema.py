"""Testes do tema.py.

Cada teste é uma pergunta com resposta certa: "se eu chamar a função assim,
ela devolve isto?". Rode na raiz do repositório:
    .venv\\Scripts\\python -m pytest -v
"""

import xml.etree.ElementTree as ET

import pytest

from gerar.tema import (
    CORES,
    aparecer,
    digitar,
    duracao_digitacao,
    janela_terminal,
    largura_texto,
)


# ------------------------------------------- exercício 1: largura_texto ---
def test_largura_tem_um_caractere_de_margem():
    # 3 letras + 1 de margem = 4 caracteres de 0,55 x 18 = 9,9px
    assert largura_texto("abc", 18) == pytest.approx(39.6)


def test_largura_cresce_com_a_fonte():
    assert largura_texto("abc", 36) == pytest.approx(79.2)


# --------------------------------------- exercício 2: duracao_digitacao ---
def test_duracao_22_caracteres_a_22_por_segundo_leva_1s():
    assert duracao_digitacao("a" * 22, 22) == pytest.approx(1.0)


def test_duracao_mais_rapida_leva_menos_tempo():
    assert duracao_digitacao("a" * 22, 44) == pytest.approx(0.5)


# ------------------------------------------------- exercício 3: digitar ---
def test_digitar_devolve_svg_e_fim():
    svg, fim = digitar("abc", x=40, y=80, inicio=1.0, id_linha="l1", velocidade=3)
    assert isinstance(svg, str)
    assert fim == pytest.approx(2.0)  # começou em 1.0 e levou 3 ÷ 3 = 1s


def test_digitar_usa_os_tempos_formatados():
    svg, _ = digitar("abc", x=40, y=80, inicio=1.0, id_linha="l1", velocidade=3)
    assert 'begin="1.00s"' in svg
    assert 'dur="1.00s"' in svg


def test_digitar_usa_a_largura_calculada():
    svg, _ = digitar("abc", x=40, y=80, inicio=0, id_linha="l1", tamanho=18)
    assert 'values="0;39.60"' in svg


def test_digitar_liga_o_texto_ao_seu_clip():
    svg, _ = digitar("abc", x=40, y=80, inicio=0, id_linha="l1")
    assert 'id="clip-l1"' in svg
    assert 'clip-path="url(#clip-l1)"' in svg


def test_digitar_escapa_caracteres_especiais():
    svg, _ = digitar("a < b & c", x=40, y=80, inicio=0, id_linha="l1")
    assert "a &lt; b &amp; c" in svg


def test_linhas_encadeadas_nao_se_sobrepoem():
    _, fim1 = digitar("primeira", x=40, y=80, inicio=0.2, id_linha="l1")
    svg2, fim2 = digitar("segunda", x=40, y=120, inicio=fim1, id_linha="l2")
    assert f'begin="{fim1:.2f}s"' in svg2
    assert fim2 > fim1


# ------------------------------------------------ peças prontas (minhas) ---
def test_aparecer_comeca_invisivel_e_anima_opacidade():
    svg = aparecer("<circle r='5'/>", inicio=2.5)
    assert svg.startswith('<g opacity="0">')
    assert 'attributeName="opacity"' in svg
    assert 'begin="2.50s"' in svg


def test_janela_terminal_e_um_svg_valido_com_viewbox():
    svg = janela_terminal(800, 300, "matheus-agent · terminal", "")
    raiz = ET.fromstring(svg)  # quebra aqui se o XML estiver malformado
    assert raiz.get("viewBox") == "0 0 800 300"
    assert "matheus-agent · terminal" in svg


def test_janela_terminal_tem_as_tres_bolinhas():
    svg = janela_terminal(800, 300, "t", "")
    for cor in ("vermelho", "amarelo", "verde"):
        assert CORES[cor] in svg
