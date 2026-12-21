"""Peças compartilhadas pelos testes (o pytest carrega este arquivo sozinho)."""

from pathlib import Path

import pytest
import yaml

PERFIL_YAML = Path(__file__).resolve().parents[1] / "perfil.yaml"


@pytest.fixture
def perfil():
    """O perfil.yaml de verdade, carregado de novo a cada teste."""
    with open(PERFIL_YAML, encoding="utf-8") as arquivo:
        return yaml.safe_load(arquivo)
