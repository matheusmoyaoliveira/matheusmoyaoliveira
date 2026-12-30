"""Testes da seção 04 (pipeline CI/CD)."""

import re
import xml.etree.ElementTree as ET

from gerar import pipeline
from gerar.tema import duracao_digitacao


def test_gera_svg_valido(perfil):
    raiz = ET.fromstring(pipeline.gerar(perfil))
    assert raiz.tag.endswith("svg")


def test_etapas_e_logs_vem_do_yaml(perfil):
    svg = pipeline.gerar(perfil)
    for etapa in perfil["pipeline"]:
        assert f'>{etapa["nome"]}</text>' in svg
        assert etapa["detalhe"] in svg
        assert etapa["log"] in svg


def test_etapa_so_comeca_depois_que_a_ligacao_anterior_encheu():
    for i in range(4):
        fim_anterior = pipeline.tempos(i)[1]
        assert pipeline.tempos(i + 1)[0] >= fim_anterior + pipeline.LIGANDO - 1e-9


def test_log_termina_de_ser_digitado_antes_da_etapa_acabar(perfil):
    for etapa in perfil["pipeline"]:
        linha = f'[{etapa["nome"]}] {etapa["log"]}'
        assert duracao_digitacao(linha, pipeline.VEL_LOG) <= pipeline.RODANDO


def test_animar_converte_segundos_em_fracao_do_ciclo():
    svg = pipeline.animar("x2", [(0, 0), (5, 10)], ciclo=10)
    assert 'values="0;10;10"' in svg
    assert 'keyTimes="0;0.5;1"' in svg


def test_keytimes_sempre_validos(perfil):
    # o navegador ignora a animação inteira se isto falhar
    svg = pipeline.gerar(perfil)
    pares = re.findall(r'values="([^"]+)" keyTimes="([^"]+)"', svg)
    assert pares
    for valores, tempos in pares:
        fracoes = [float(t) for t in tempos.split(";")]
        assert len(fracoes) == len(valores.split(";"))
        assert fracoes[0] == 0
        assert fracoes == sorted(fracoes)
        assert fracoes[-1] <= 1
