"""Seção 02: a stack desenhada como uma rede neural.

4 camadas (linguagens -> ferramentas -> entregas -> saída), todas ligadas
à camada seguinte. Um "forward pass" fica rodando em loop: os sinais saem
da 1ª camada, atravessam as ligações de uma camada por vez e, quando chegam,
os nós daquela camada pulsam.
"""

from html import escape

from gerar.tema import (
    CORES,
    FONTE_MONO,
    PROPORCAO_CARACTERE,
    _num,
    aparecer,
    cartao,
    titulo_secao,
)

LARGURA = 820
ALTURA = 380
TAMANHO = 13                     # fonte dos rótulos dos nós
ALTURA_NO = 30
COLUNAS_X = [120, 320, 520, 715]  # centro de cada camada
CENTRO_Y = 205                   # meio vertical da área dos nós
ESPACO_Y = 58                    # distância entre nós da mesma camada
CICLO = 4.2                      # segundos de um forward pass completo (com descanso)
ATIVO = 0.75                     # fração do ciclo com sinais andando; o resto é descanso
NOMES_CAMADAS = ["linguagens", "ferramentas", "entregas", "saída"]


def camadas(perfil):
    """As 4 listas de rótulos, na ordem da rede, vindas do perfil.yaml."""
    stack = perfil["stack"]
    return [stack["linguagens"], stack["ferramentas"], stack["entregas"], [stack["saida"]]]


def posicoes(rotulos_por_camada):
    """Calcula (x, y) do centro de cada nó. Cada camada fica centrada em CENTRO_Y."""
    resultado = []
    for x, rotulos in zip(COLUNAS_X, rotulos_por_camada):
        topo = CENTRO_Y - (len(rotulos) - 1) * ESPACO_Y / 2
        resultado.append([(x, topo + i * ESPACO_Y) for i in range(len(rotulos))])
    return resultado


def largura_no(rotulos):
    """Largura do nó de uma camada: cabe o rótulo mais longo, com folga."""
    maior = max(len(r) for r in rotulos)
    return (maior + 4) * PROPORCAO_CARACTERE * TAMANHO


def ligacoes(pos, larguras):
    """Lista de (camada, id, caminho) ligando cada nó a todos da camada seguinte.

    O caminho é uma curva de Bézier ("C"): sai da borda direita de um nó e
    chega na borda esquerda do outro, suavizada no meio do caminho.
    """
    resultado = []
    for c in range(len(pos) - 1):
        for i, (x1, y1) in enumerate(pos[c]):
            for j, (x2, y2) in enumerate(pos[c + 1]):
                xa, xb = x1 + larguras[c] / 2, x2 - larguras[c + 1] / 2
                meio = (xa + xb) / 2
                d = (f"M{_num(xa)} {_num(y1)} C{_num(meio)} {_num(y1)} "
                     f"{_num(meio)} {_num(y2)} {_num(xb)} {_num(y2)}")
                resultado.append((c, f"lig-{c}-{i}-{j}", d))
    return resultado


def janela_da_camada(c, total_camadas):
    """Fração do ciclo (início, fim) em que os sinais da camada `c` andam."""
    passo = ATIVO / (total_camadas - 1)
    return c * passo + 0.01, (c + 1) * passo - 0.01


def sinal(id_caminho, c, total_camadas):
    """Bolinha que percorre a ligação só durante a janela da sua camada.

    animateMotion faz o elemento andar sobre um caminho (<mpath> aponta para
    ele). keyPoints/keyTimes dizem "parado no começo até `a`, anda até o fim
    entre `a` e `b`, parado depois". Assim, as camadas disparam em sequência.
    """
    a, b = janela_da_camada(c, total_camadas)
    tempos = f"0;{a:.3f};{b:.3f};1"
    opacidade_tempos = f"0;{a:.3f};{a + 0.03:.3f};{b - 0.03:.3f};{b:.3f};1"
    return (
        f'<circle r="3.5" fill="{CORES["ciano_claro"]}" opacity="0">'
        f'<animateMotion dur="{CICLO}s" repeatCount="indefinite" calcMode="linear" '
        f'keyPoints="0;0;1;1" keyTimes="{tempos}">'
        f'<mpath href="#{id_caminho}"/></animateMotion>'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
        f'keyTimes="{opacidade_tempos}" dur="{CICLO}s" repeatCount="indefinite"/>'
        f"</circle>"
    )


def no(x, y, largura, rotulo, c, total_camadas):
    """Nó em forma de pílula. Pulsa quando os sinais da camada anterior chegam."""
    saida = c == total_camadas - 1
    cor = CORES["verde"] if saida else (CORES["roxo"] if c == 0 else CORES["ciano"])
    chegada = c * ATIVO / (total_camadas - 1)  # fração do ciclo em que os sinais chegam
    pico = chegada + 0.08
    x0, y0 = x - largura / 2, y - ALTURA_NO / 2
    return (
        # brilho que pulsa
        f'<rect x="{_num(x0 - 3)}" y="{_num(y0 - 3)}" width="{_num(largura + 6)}" '
        f'height="{ALTURA_NO + 6}" rx="{(ALTURA_NO + 6) / 2}" fill="none" '
        f'stroke="{cor}" stroke-width="2" opacity="0">'
        f'<animate attributeName="opacity" values="0;0;0.8;0;0" '
        f'keyTimes="0;{chegada:.3f};{chegada + 0.005:.3f};{pico:.3f};1" '
        f'dur="{CICLO}s" repeatCount="indefinite"/></rect>'
        # o nó
        f'<rect x="{_num(x0)}" y="{_num(y0)}" width="{_num(largura)}" height="{ALTURA_NO}" '
        f'rx="{ALTURA_NO / 2}" fill="{CORES["fundo"]}" stroke="{cor}"/>'
        f'<text x="{x}" y="{_num(y + 4.5)}" text-anchor="middle" font-family="{FONTE_MONO}" '
        f'font-size="{TAMANHO}" fill="{cor if saida else CORES["texto"]}">'
        f"{escape(rotulo, quote=False)}</text>"
    )


def gerar(perfil):
    """Devolve o SVG completo da seção 02."""
    rotulos = camadas(perfil)
    pos = posicoes(rotulos)
    larguras = [largura_no(r) for r in rotulos]
    total = len(rotulos)
    ligs = ligacoes(pos, larguras)

    # <defs> guarda os caminhos para os sinais usarem; eles também são desenhados
    defs = "".join(f'<path id="{i}" d="{d}"/>' for _, i, d in ligs)
    linhas = "".join(
        f'<use href="#{i}" fill="none" stroke="{CORES["cinza"]}" stroke-opacity="0.35" stroke-width="1.2"/>'
        for _, i, _ in ligs
    )
    sinais = "".join(sinal(i, c, total) for c, i, _ in ligs)

    nos = ""
    for c, camada in enumerate(rotulos):
        grupo = "".join(
            no(x, y, larguras[c], rotulo, c, total) for (x, y), rotulo in zip(pos[c], camada)
        )
        nos += aparecer(grupo, inicio=0.2 + c * 0.25, dur=0.4)  # surgem camada por camada

    legendas = "".join(
        f'<text x="{x}" y="{ALTURA - 28}" text-anchor="middle" font-family="{FONTE_MONO}" '
        f'font-size="12" fill="{CORES["cinza"]}">{nome}</text>'
        for x, nome in zip(COLUNAS_X, NOMES_CAMADAS)
    )

    conteudo = (
        titulo_secao("02", "Minha stack, como uma rede neural")
        + f"<defs>{defs}</defs>"
        + linhas
        + aparecer(sinais, inicio=1.2, dur=0.3)  # sinais só depois que a rede apareceu
        + nos
        + legendas
    )
    return cartao(LARGURA, ALTURA, conteudo)
