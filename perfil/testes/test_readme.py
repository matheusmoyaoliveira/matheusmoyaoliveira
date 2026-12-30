"""O README é escrito à mão: estes testes garantem que ele acompanha o perfil.yaml."""

import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]


@pytest.fixture
def readme():
    return (RAIZ / "README.md").read_text(encoding="utf-8")


def test_certificacoes_formacao_e_links_do_yaml(perfil, readme):
    for certificacao in perfil["certificacoes"]:
        assert certificacao in readme
    assert perfil["pessoa"]["formacao"] in readme
    for link in perfil["links"].values():
        assert link in readme


def test_todo_arquivo_citado_existe(readme):
    citados = re.findall(r'(?:src|href)="(?!https?:|mailto:)([^"]+)"', readme)
    assert citados
    for caminho in citados:
        assert (RAIZ / caminho).is_file(), caminho
