"""Tema visual e peças reutilizáveis dos SVGs do perfil.

Todas as seções (agente, rede, embeddings, pipeline, grafo) importam daqui
as cores, as fontes e as funções que montam pedaços de SVG. Assim, mudar
uma cor ou a velocidade de digitação aqui muda todas as imagens de uma vez.
"""

from html import escape

# ---------------------------------------------------------------- cores ---
CORES = {
    "fundo": "#0b0b10",
    "painel": "#121622",
    "borda": "#232a3b",
    "texto": "#e5e7eb",
    "cinza": "#6b7280",
    "ciano": "#22d3ee",
    "ciano_claro": "#67e8f9",
    "roxo": "#a78bfa",
    "roxo_claro": "#c084fc",
    "verde": "#4ade80",
    "amarelo": "#facc15",
    "vermelho": "#f87171",
}

# --------------------------------------------------------------- fontes ---
# Consolas só existe no Windows: as outras são reservas para Mac, Linux e celular.
FONTE_MONO = "Consolas, 'Courier New', monospace"
FONTE_TITULO = "'Segoe UI', Arial, sans-serif"

# ----------------------------------------------------- regras de digitar ---
# Numa fonte monospace, cada caractere ocupa ~0,55 do tamanho da fonte
# (Consolas 18px -> 9,9px por caractere).
PROPORCAO_CARACTERE = 0.55
VELOCIDADE = 22  # caracteres por segundo (o ritmo do seu agente_teste.svg)


def _num(valor):
    """Formata um número para o SVG com 2 casas: 1.1 -> '1.10'."""
    return f"{valor:.2f}"


# ================================================= efeito de digitar ===


def largura_texto(texto, tamanho=18):
    """Largura (px) da janela do clipPath para revelar `texto` inteiro.

    Regra 1: caracteres x largura de um caractere, com 1 caractere a mais
    de margem. A margem cobre símbolos como "◆" e "…", que a Consolas não
    tem e o navegador pega de uma fonte mais larga.

    Exemplo: largura_texto("abc", 18) -> (3 + 1) * 0.55 * 18 = 39.6
    """
    return (len(texto) + 1) * PROPORCAO_CARACTERE * tamanho


def duracao_digitacao(texto, velocidade=VELOCIDADE):
    """Quantos segundos leva para digitar `texto`.

    Regra 2: caracteres ÷ velocidade.

    Exemplo: duracao_digitacao("a" * 22, 22) -> 1.0
    """
    return len(texto) / velocidade


def digitar(texto, x, y, inicio, id_linha, cor=CORES["texto"], tamanho=18,
            velocidade=VELOCIDADE):
    """Monta UMA linha com efeito de digitar e diz quando ela termina.

    Devolve uma tupla (svg, fim):
      - svg: um clipPath (a "janela" que cresce) + o texto preso a ele;
      - fim: o segundo em que a digitação acaba (inicio + duração).
        Regra 3: a próxima linha usa esse `fim` como o `inicio` dela.
    """
    dur = duracao_digitacao(texto, velocidade)
    largura = largura_texto(texto, tamanho)
    clip = f"clip-{id_linha}"
    svg = (
        f'<clipPath id="{clip}">'
        f'<rect x="{_num(x - 2)}" y="{_num(y - tamanho)}" '
        f'height="{_num(tamanho * 1.45)}" width="0">'
        f'<animate attributeName="width" values="0;{_num(largura)}" '
        f'dur="{_num(dur)}s" begin="{_num(inicio)}s" fill="freeze"/>'
        f"</rect></clipPath>"
        f'<text x="{x}" y="{y}" font-family="{FONTE_MONO}" font-size="{tamanho}" '
        f'fill="{cor}" clip-path="url(#{clip})">{escape(texto, quote=False)}</text>'
    )
    return svg, inicio + dur


def cursor(x, y, inicio, tamanho=18, cor=CORES["texto"]):
    """Cursor de terminal piscando para sempre a partir de `inicio`."""
    largura = PROPORCAO_CARACTERE * tamanho
    return (
        f'<rect x="{_num(x)}" y="{_num(y - tamanho * 0.85)}" width="{_num(largura)}" '
        f'height="{_num(tamanho)}" fill="{cor}" opacity="0">'
        f'<animate attributeName="opacity" values="1;0" calcMode="discrete" '
        f'dur="1s" begin="{_num(inicio)}s" repeatCount="indefinite"/>'
        f"</rect>"
    )


# ======================================================= peças prontas ===


def aparecer(conteudo, inicio, dur=0.3):
    """Faz `conteudo` (um pedaço de SVG) surgir com fade-in em `inicio`.

    Serve para o que não é digitado: o selo do agente, um ícone, um nó.
    O grupo nasce invisível (opacity 0) e a animação leva a opacidade a 1.
    """
    return (
        f'<g opacity="0">'
        f'<animate attributeName="opacity" values="0;1" dur="{_num(dur)}s" '
        f'begin="{_num(inicio)}s" fill="freeze"/>'
        f"{conteudo}</g>"
    )


def janela_terminal(largura, altura, titulo, conteudo):
    """Devolve o SVG COMPLETO de uma janela de terminal com `conteudo` dentro.

    - viewBox: deixa a imagem encolher no celular sem distorcer;
    - barra de título com as 3 bolinhas (vermelha, amarela, verde) e o título;
    - `conteudo` é o SVG das linhas (o que digitar() e aparecer() devolvem).
    """
    barra = 36  # altura da barra de título
    bolinhas = "".join(
        f'<circle cx="{24 + i * 20}" cy="{barra / 2}" r="6" fill="{cor}"/>'
        for i, cor in enumerate((CORES["vermelho"], CORES["amarelo"], CORES["verde"]))
    )
    return cartao(
        largura,
        altura,
        f'<line x1="1" y1="{barra}" x2="{largura - 1}" y2="{barra}" stroke="{CORES["borda"]}"/>'
        f"{bolinhas}"
        f'<text x="{largura / 2}" y="{barra / 2 + 5}" text-anchor="middle" '
        f'font-family="{FONTE_MONO}" font-size="13" fill="{CORES["cinza"]}">'
        f"{escape(titulo, quote=False)}</text>"
        f"{conteudo}",
    )


def cartao(largura, altura, conteudo):
    """SVG COMPLETO: fundo escuro + painel com borda arredondada + `conteudo`.

    É a "moldura" comum de todas as seções (o terminal também usa).
    """
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} {altura}" '
        f'width="{largura}" height="{altura}">'
        f'<rect width="{largura}" height="{altura}" fill="{CORES["fundo"]}"/>'
        f'<rect x="1" y="1" width="{largura - 2}" height="{altura - 2}" rx="10" '
        f'fill="{CORES["painel"]}" stroke="{CORES["borda"]}"/>'
        f"{conteudo}</svg>"
    )


def titulo_secao(numero, texto, x=28, y=40):
    """Título no padrão "02 / Minha stack…": número em ciano, texto claro."""
    return (
        f'<text x="{x}" y="{y}" font-family="{FONTE_TITULO}" font-size="18" '
        f'font-weight="600" fill="{CORES["texto"]}">'
        f'<tspan fill="{CORES["ciano"]}">{numero} /</tspan> {escape(texto, quote=False)}</text>'
    )
