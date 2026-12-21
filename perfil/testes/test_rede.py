"""Testes da seção 02 (rede neural)."""

import xml.etree.ElementTree as ET

from gerar import rede


def test_gera_svg_valido(perfil):
    raiz = ET.fromstring(rede.gerar(perfil))
    assert raiz.tag.endswith("svg")


def test_nos_vem_do_yaml(perfil):
    svg = rede.gerar(perfil)
    for rotulo in ("Python", "FastAPI", "APIs REST", "contratar()"):
        assert f">{rotulo}</text>" in svg


def test_cada_no_liga_em_todos_da_camada_seguinte(perfil):
    rotulos = rede.camadas(perfil)  # 3, 4, 3, 1 nós
    pos = rede.posicoes(rotulos)
    ligs = rede.ligacoes(pos, [rede.largura_no(r) for r in rotulos])
    assert len(ligs) == 3 * 4 + 4 * 3 + 3 * 1


def test_um_sinal_por_ligacao(perfil):
    svg = rede.gerar(perfil)
    assert svg.count("<animateMotion") == svg.count('<path id="lig-')


def test_camadas_disparam_em_sequencia():
    janelas = [rede.janela_da_camada(c, 4) for c in range(3)]
    for (_, fim), (inicio, _) in zip(janelas, janelas[1:]):
        assert fim < inicio  # uma camada só dispara depois que a anterior terminou


def test_camada_nova_no_yaml_aparece_na_rede(perfil):
    perfil["stack"]["ferramentas"].append("Redis")
    assert ">Redis</text>" in rede.gerar(perfil)
