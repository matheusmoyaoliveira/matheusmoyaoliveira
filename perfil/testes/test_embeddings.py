"""Testes da seção 03 (busca por similaridade)."""

import math
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from gerar import embeddings

README = Path(__file__).resolve().parents[2] / "README.md"


def test_gera_svg_valido(perfil):
    raiz = ET.fromstring(embeddings.gerar(perfil))
    assert raiz.tag.endswith("svg")


def test_palavras_ignora_acento_maiuscula_plural_e_palavras_vazias():
    assert embeddings.palavras("Visão com APIs") == embeddings.palavras("visao API")


def test_similaridade_de_textos_iguais_e_1():
    assert embeddings.similaridade({"python", "api"}, {"python", "api"}) == pytest.approx(1.0)


def test_similaridade_sem_nada_em_comum_e_0():
    assert embeddings.similaridade({"python"}, {"java"}) == 0
    assert embeddings.similaridade(set(), {"java"}) == 0


def test_similaridade_conta_feita_a_mao():
    # 1 palavra em comum, 2 palavras de cada lado: 1 / raiz(2 x 2) = 0,5
    assert embeddings.similaridade({"python", "api"}, {"python", "sql"}) == pytest.approx(0.5)


def test_resultados_do_mais_parecido_para_o_menos(perfil):
    notas = [nota for _, nota in embeddings.buscar(perfil)]
    assert notas == sorted(notas, reverse=True)
    assert all(0 < nota < 1 for nota in notas)


def test_nota_maior_fica_mais_perto_do_centro():
    perto = math.dist(embeddings.CENTRO, embeddings.posicao("java", 0.9))
    longe = math.dist(embeddings.CENTRO, embeddings.posicao("java", 0.1))
    assert perto < longe


def test_semente_fixa_gera_sempre_o_mesmo_desenho(perfil):
    assert embeddings.gerar(perfil) == embeddings.gerar(perfil)


def test_readme_tem_o_link_de_cada_projeto(perfil):
    readme = README.read_text(encoding="utf-8")
    for projeto in perfil["projetos"]:
        assert projeto["url"] in readme
