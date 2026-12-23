"""Seção 03: os projetos como resultado de uma busca por similaridade.

À esquerda, um mapa de pontos em 3 grupos. O ponto "matheus" aparece no
centro e traça uma linha até cada projeto. À direita, a lista de resultados
com a nota de cada um.

As notas são calculadas, não inventadas: comparamos as palavras do perfil
com as palavras de cada projeto (similaridade de cosseno). No mapa, quanto
maior a nota, mais perto do centro o projeto fica. Os pontos pequenos são
só cenário.
"""

import math
import random
import re
import unicodedata
from html import escape

from gerar.tema import (
    CORES,
    FONTE_MONO,
    _num,
    aparecer,
    cartao,
    digitar,
    titulo_secao,
)

LARGURA = 820
ALTURA = 400
SEMENTE = 42                     # mesma semente -> sempre o mesmo desenho

# --- mapa (esquerda) ---
CENTRO = (225, 205)              # onde o ponto "matheus" aparece
PONTOS_POR_GRUPO = 16
GRUPOS = {                       # ângulo em graus a partir do centro (0 = direita, 90 = baixo)
    "python": {"rotulo": "Python", "angulo": 205, "cor": CORES["ciano"]},
    "java": {"rotulo": "Java", "angulo": 325, "cor": CORES["amarelo"]},
    "ia": {"rotulo": "IA", "angulo": 80, "cor": CORES["roxo"]},
}

# --- resultados (direita) ---
LISTA_X = 450
LISTA_LARGURA = 342
LISTA_Y = 150                    # linha de base do 1º resultado
LISTA_PASSO = 68

PALAVRAS_VAZIAS = {"a", "as", "com", "da", "de", "do", "dos", "e", "em", "o", "os", "para", "que"}


# ========================================================= similaridade ===


def palavras(texto):
    """Conjunto de palavras do texto, padronizadas para poder comparar.

    Tira acentos, maiúsculas e o "s" do plural ("APIs" e "API" viram "api")
    e descarta palavras que não dizem nada sozinhas ("de", "com", "para").
    """
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    achadas = re.findall(r"[a-z0-9#+]+", sem_acento.lower())
    return {
        p[:-1] if len(p) > 3 and p.endswith("s") else p
        for p in achadas
        if p not in PALAVRAS_VAZIAS
    }


def similaridade(a, b):
    """Cosseno entre dois conjuntos de palavras: 0 = nada em comum, 1 = iguais.

    Cada texto é um vetor com 1 nas palavras que tem e 0 nas que não tem.
    Nesse caso, o cosseno do ângulo entre eles vira:
        palavras em comum / raiz(palavras de A x palavras de B)
    """
    if not a or not b:
        return 0.0
    return len(a & b) / math.sqrt(len(a) * len(b))


def buscar(perfil):
    """Projetos com a nota de cada um, do mais parecido para o menos."""
    pessoa, stack = perfil["pessoa"], perfil["stack"]
    consulta = palavras(" ".join(
        [pessoa["cargo"], *pessoa["resumo"],
         *stack["linguagens"], *stack["ferramentas"], *stack["entregas"]]
    ))
    resultados = [
        (projeto, similaridade(
            consulta,
            palavras(" ".join([projeto["nome"], projeto["descricao"], *projeto["stack"]])),
        ))
        for projeto in perfil["projetos"]
    ]
    return sorted(resultados, key=lambda r: r[1], reverse=True)


# ================================================================= mapa ===


def posicao(grupo, nota):
    """Posição do projeto: a direção vem do grupo, a distância vem da nota."""
    angulo = math.radians(GRUPOS[grupo]["angulo"])
    distancia = 45 + (1 - nota) * 95
    return (CENTRO[0] + distancia * math.cos(angulo),
            CENTRO[1] + distancia * math.sin(angulo))


def nuvem(x, y, cor, sorteio):
    """Pontos pequenos espalhados em volta de (x, y): o cenário do grupo."""
    return "".join(
        f'<circle cx="{_num(sorteio.gauss(x, 26))}" cy="{_num(sorteio.gauss(y, 20))}" '
        f'r="2.5" fill="{cor}" opacity="0.4"/>'
        for _ in range(PONTOS_POR_GRUPO)
    )


def ponto_busca(inicio):
    """O ponto "matheus", com uma onda que se expande em loop."""
    x, y = CENTRO
    onda = (
        f'<circle cx="{x}" cy="{y}" r="6" fill="none" stroke="{CORES["verde"]}">'
        f'<animate attributeName="r" values="6;38" dur="2s" begin="{_num(inicio)}s" '
        f'repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.8;0" dur="2s" begin="{_num(inicio)}s" '
        f'repeatCount="indefinite"/></circle>'
    )
    return aparecer(
        f'{onda}<circle cx="{x}" cy="{y}" r="6" fill="{CORES["verde"]}"/>'
        # abaixo e à esquerda: o único lado por onde nenhuma linha passa
        f'<text x="{x - 12}" y="{y + 22}" text-anchor="end" font-family="{FONTE_MONO}" '
        f'font-size="13" fill="{CORES["verde"]}">matheus</text>',
        inicio,
    )


def linha_ate(x, y, cor, inicio, dur=0.4):
    """Linha que cresce do ponto de busca até (x, y): anima a ponta (x2, y2)."""
    cx, cy = CENTRO
    tempo = f'dur="{_num(dur)}s" begin="{_num(inicio)}s" fill="freeze"'
    return (
        f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy}" stroke="{cor}" stroke-width="1.5">'
        f'<animate attributeName="x2" values="{cx};{_num(x)}" {tempo}/>'
        f'<animate attributeName="y2" values="{cy};{_num(y)}" {tempo}/></line>'
    )


# =========================================================== resultados ===


def resultado(projeto, nota, y, cor, inicio):
    """Um item da lista: nome, nota e a barra que cresce até a nota."""
    trilho = f'x="{LISTA_X}" y="{y + 12}" height="6" rx="3"'
    nota_texto = f"{nota:.2f}".replace(".", ",")
    return aparecer(
        f'<text x="{LISTA_X}" y="{y}" font-family="{FONTE_MONO}" font-size="13" '
        f'fill="{CORES["texto"]}">{escape(projeto["nome"], quote=False)}</text>'
        f'<text x="{LISTA_X + LISTA_LARGURA}" y="{y}" text-anchor="end" '
        f'font-family="{FONTE_MONO}" font-size="13" fill="{cor}">{nota_texto}</text>'
        f'<rect {trilho} width="{LISTA_LARGURA}" fill="{CORES["borda"]}"/>'
        f'<rect {trilho} width="0" fill="{cor}">'
        f'<animate attributeName="width" values="0;{_num(nota * LISTA_LARGURA)}" dur="0.70s" '
        f'begin="{_num(inicio + 0.2)}s" fill="freeze"/></rect>',
        inicio,
    )


def gerar(perfil):
    """Devolve o SVG completo da seção 03."""
    achados = buscar(perfil)
    sorteio = random.Random(SEMENTE)

    consulta, fim = digitar(
        'query("quem é o matheus?")', LISTA_X, 100, 1.2, "query", CORES["ciano_claro"], 15
    )
    inicio_busca = fim + 0.3

    mapa, linhas, projetos, lista = "", "", "", ""
    for i, (projeto, nota) in enumerate(achados):
        grupo = GRUPOS[projeto["grupo"]]
        x, y = posicao(projeto["grupo"], nota)
        chegada = inicio_busca + 0.7 + i * 0.6  # um vizinho de cada vez

        # rótulo acima da nuvem; no grupo de baixo, ao lado, para não bater no rodapé
        embaixo = y > CENTRO[1]
        rotulo_x, rotulo_y = (x + 60, y + 4) if embaixo else (x, y - 52)
        mapa += aparecer(
            nuvem(x, y, grupo["cor"], sorteio)
            + f'<text x="{_num(rotulo_x)}" y="{_num(rotulo_y)}" text-anchor="middle" '
              f'font-family="{FONTE_MONO}" font-size="12" fill="{grupo["cor"]}">'
              f'{grupo["rotulo"]}</text>',
            0.2 + i * 0.25,
            dur=0.5,
        )
        linhas += linha_ate(x, y, grupo["cor"], chegada)
        projetos += (
            f'<circle cx="{_num(x)}" cy="{_num(y)}" r="6" fill="{grupo["cor"]}" '
            f'stroke="{CORES["painel"]}" stroke-width="2"/>'
        )
        lista += resultado(projeto, nota, LISTA_Y + i * LISTA_PASSO, grupo["cor"], chegada + 0.3)

    rodape = (
        f'<text x="28" y="{ALTURA - 20}" font-family="{FONTE_MONO}" font-size="11" '
        f'fill="{CORES["cinza"]}">nota = similaridade de cosseno entre as palavras do meu '
        f"perfil e as de cada projeto</text>"
    )
    return cartao(
        LARGURA,
        ALTURA,
        titulo_secao("03", "Projetos, como uma busca por embeddings")
        + mapa
        + linhas
        + aparecer(projetos, 1.0)
        + ponto_busca(inicio_busca)
        + consulta
        + lista
        + rodape,
    )
