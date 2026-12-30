"""Testes da seção 05 (grafo do Git). Nenhum deles acessa a internet."""

import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from gerar import git_grafo


def commit(sha, pais=(), mensagem="feat: algo", dia=1):
    return {"sha": sha, "pais": list(pais), "mensagem": mensagem,
            "data": f"2026-12-{dia:02d}T10:00:00Z"}


@pytest.fixture
def dados():
    """main: a · develop: a -> m1 · feature/x: b -> c, mergeada em m1 e já apagada."""
    lista = [
        commit("a", dia=1),
        commit("b", ["a"], dia=2),
        commit("c", ["b"], dia=3),
        commit("m1", ["a", "c"], "Merge pull request #1 from fulano/feature/x", dia=4),
    ]
    return {"repo": "fulano/projeto", "padrao": "main",
            "commits": {c["sha"]: c for c in lista},
            "pontas": {"main": "a", "develop": "m1"},
            "total_ano": 4, "repos_ano": 1}


def test_gera_svg_valido_com_um_no_por_commit(dados):
    svg = git_grafo.desenhar(dados)
    ET.fromstring(svg)
    # 4 commits + o pulso no último
    assert svg.count("<circle") == 5
    assert "4 commits em 1 repositórios" in svg


def test_descobre_a_branch_de_cada_commit(dados):
    dono = git_grafo.dar_branches(dados["commits"], dados["pontas"], "main")
    assert dono == {"a": "main", "m1": "develop", "b": "feature/x", "c": "feature/x"}


def test_pai_vem_sempre_antes_do_filho_mesmo_com_datas_trocadas():
    commits = {"filho": commit("filho", ["pai"], dia=1), "pai": commit("pai", dia=9)}
    assert git_grafo.em_ordem(commits) == ["pai", "filho"]


def test_features_seguidas_usam_a_mesma_pista(dados):
    dados["commits"].update({
        "d": commit("d", ["m1"], dia=5),
        "m2": commit("m2", ["m1", "d"], "Merge pull request #2 from fulano/feature/y", dia=6),
    })
    dados["pontas"]["develop"] = "m2"
    dono = git_grafo.dar_branches(dados["commits"], dados["pontas"], "main")
    ordem = git_grafo.em_ordem(dados["commits"])
    pistas = git_grafo.dar_pistas(ordem, dono, dados["commits"], "main")
    assert pistas == {"main": 0, "develop": 1, "feature/x": 2, "feature/y": 2}


def test_commit_do_workflow_nao_muda_o_desenho(dados):
    antes = git_grafo.desenhar(dados)
    dados["commits"]["r"] = commit("r", ["a"], git_grafo.MENSAGEM_ROBO, dia=9)
    dados["pontas"]["main"] = "r"
    assert git_grafo.desenhar(dados) == antes


def test_mensagem_de_commit_e_escapada(dados):
    dados["commits"]["m1"]["mensagem"] = "fix: a < b & c"
    svg = git_grafo.desenhar(dados)
    ET.fromstring(svg)
    assert "a &lt; b &amp; c" in svg


def test_contagem_ignora_o_workflow_e_repos_parados():
    def bruto(mensagem):
        return {"sha": "s", "parents": [],
                "commit": {"message": mensagem, "committer": {"date": "2026-12-01T00:00:00Z"}}}

    def pedir_falso(caminho):
        assert "parado" not in caminho  # nem gasta pedido com ele
        return [bruto("feat: a"), bruto(git_grafo.MENSAGEM_ROBO)]

    repos = [{"full_name": "f/ativo", "pushed_at": "2026-12-01T00:00:00Z"},
             {"full_name": "f/parado", "pushed_at": "2020-01-01T00:00:00Z"}]
    assert git_grafo.contar_commits("f", repos, "2026-01-01T00:00:00Z", pedir_falso) == (1, 1)


def test_workflow_usa_a_mensagem_que_o_grafo_ignora():
    # se as duas divergirem, cada atualização geraria outra no dia seguinte
    workflow = Path(__file__).resolve().parents[2] / ".github/workflows/perfil.yml"
    assert f'git commit -m "{git_grafo.MENSAGEM_ROBO}"' in workflow.read_text(encoding="utf-8")
