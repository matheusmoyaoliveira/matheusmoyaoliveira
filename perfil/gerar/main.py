"""Gera todos os SVGs do perfil a partir do perfil.yaml.

Uso (na raiz do repositório):
    python perfil/gerar/main.py
"""

import sys
from pathlib import Path

# Deixa "from gerar.tema import ..." funcionar rodando este arquivo direto:
# coloca a pasta perfil/ na lista de lugares onde o Python procura módulos.
PERFIL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PERFIL))

import yaml  # noqa: E402

from gerar import agente, embeddings, pipeline, rede  # noqa: E402

# nome do arquivo de saída -> módulo que sabe gerar aquela seção
SECOES = {
    "agente": agente,
    "rede": rede,
    "embeddings": embeddings,
    "pipeline": pipeline,
}


def carregar_perfil(caminho=PERFIL / "perfil.yaml"):
    with open(caminho, encoding="utf-8") as arquivo:
        return yaml.safe_load(arquivo)


def main():
    perfil = carregar_perfil()
    pasta = PERFIL / "svg"
    pasta.mkdir(exist_ok=True)
    for nome, modulo in SECOES.items():
        destino = pasta / f"{nome}.svg"
        destino.write_text(modulo.gerar(perfil), encoding="utf-8")
        print(f"gerado: {destino.relative_to(PERFIL.parent)}")


if __name__ == "__main__":
    main()
