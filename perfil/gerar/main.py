"""Gera os SVGs do perfil a partir do perfil.yaml.

Uso (na raiz do repositório):
    python perfil/gerar/main.py              seções que só dependem do perfil.yaml
    python perfil/gerar/main.py git_grafo    só o grafo do Git (acessa a API do GitHub)

O grafo fica fora do modo padrão porque quem o atualiza é o workflow diário.
"""

import sys
from pathlib import Path

# Deixa "from gerar.tema import ..." funcionar rodando este arquivo direto:
# coloca a pasta perfil/ na lista de lugares onde o Python procura módulos.
PERFIL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PERFIL))

import yaml  # noqa: E402

from gerar import agente, embeddings, git_grafo, pipeline, rede  # noqa: E402

# nome do arquivo de saída -> módulo que sabe gerar aquela seção
SECOES = {
    "agente": agente,
    "rede": rede,
    "embeddings": embeddings,
    "pipeline": pipeline,
    "git_grafo": git_grafo,
}
PADRAO = [nome for nome in SECOES if nome != "git_grafo"]


def carregar_perfil(caminho=PERFIL / "perfil.yaml"):
    with open(caminho, encoding="utf-8") as arquivo:
        return yaml.safe_load(arquivo)


def main(nomes=None):
    nomes = nomes or PADRAO
    desconhecidas = [n for n in nomes if n not in SECOES]
    if desconhecidas:
        sys.exit(f"seção desconhecida: {', '.join(desconhecidas)}. Use: {', '.join(SECOES)}")
    perfil = carregar_perfil()
    pasta = PERFIL / "svg"
    pasta.mkdir(exist_ok=True)
    for nome in nomes:
        destino = pasta / f"{nome}.svg"
        # newline="\n": o mesmo arquivo no Windows e no Linux do GitHub Actions
        destino.write_text(SECOES[nome].gerar(perfil), encoding="utf-8", newline="\n")
        print(f"gerado: {destino.relative_to(PERFIL.parent)}")


if __name__ == "__main__":
    main(sys.argv[1:])
