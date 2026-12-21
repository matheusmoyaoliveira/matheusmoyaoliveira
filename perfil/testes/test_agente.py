"""Testes da seção 01 (agente)."""

import xml.etree.ElementTree as ET

from gerar import agente


def test_gera_svg_valido(perfil):
    raiz = ET.fromstring(agente.gerar(perfil))
    assert raiz.tag.endswith("svg")


def test_usa_a_stack_do_yaml(perfil):
    svg = agente.gerar(perfil)
    assert "✓ stack: Python, Java, SQL" in svg


def test_lista_os_repos_do_yaml(perfil):
    svg = agente.gerar(perfil)
    for projeto in perfil["projetos"]:
        assert projeto["apelido"] in svg


def test_selo_conta_as_ferramentas_de_verdade(perfil):
    passos = agente.roteiro(perfil)
    assert agente.contar_ferramentas(passos) == 3
    assert "agente · 3 ferramentas usadas" in agente.gerar(perfil)


def test_status_indisponivel_quando_yaml_diz_false(perfil):
    perfil["pessoa"]["disponivel"] = False
    assert "● indisponível" in agente.gerar(perfil)
