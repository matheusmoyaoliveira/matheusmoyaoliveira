"""Seção 04: como eu trabalho, desenhado como um pipeline de CI/CD.

As etapas (do perfil.yaml) rodam em sequência: cada uma fica cinza
(esperando), amarela (rodando) e verde (concluída). Quando termina, a
ligação até a próxima se preenche. Embaixo, o painel de logs é digitado
junto com a etapa. No fim, tudo espera um pouco e recomeça.
"""

from html import escape

from gerar.tema import (
    CORES,
    FONTE_MONO,
    _num,
    cartao,
    duracao_digitacao,
    largura_texto,
    titulo_secao,
)

LARGURA = 820
MARGEM = 28

# --- etapas ---
CAIXA_L, CAIXA_A = 128, 62
CAIXA_Y = 72

# --- logs ---
LOG_Y = 160
LOG_PASSO = 24
LOG_FONTE = 13
VEL_LOG = 45                     # caracteres por segundo

# --- tempos (segundos) ---
INICIO = 0.6                     # respiro antes da 1ª etapa
RODANDO = 1.8                    # quanto cada etapa fica amarela
LIGANDO = 0.4                    # quanto a ligação leva para se preencher
DESCANSO = 4.5                   # tudo verde, antes de recomeçar


def tempos(i):
    """(começo, fim) da etapa `i`. Ela só começa quando a ligação anterior encheu."""
    comeco = INICIO + i * (RODANDO + LIGANDO)
    return comeco, comeco + RODANDO


def duracao_ciclo(total):
    """Duração de uma volta completa do pipeline com `total` etapas."""
    return tempos(total - 1)[1] + DESCANSO


def animar(atributo, quadros, ciclo, salto=False):
    """<animate> em loop a partir de uma lista de quadros [(segundo, valor), ...].

    Todas as animações desta seção têm a MESMA duração (o ciclo inteiro) e
    dizem em que momento dele cada valor vale. Por isso elas continuam
    sincronizadas em todas as voltas.

    keyTimes não usa segundos, e sim frações do ciclo: num ciclo de 10s, o
    segundo 5 vira 0.5. Com salto=True o valor muda de uma vez (discrete);
    sem ele, desliza de um valor ao outro (linear).
    """
    if not salto:
        quadros = [*quadros, (ciclo, quadros[-1][1])]  # segura o último valor até o fim
    valores = ";".join(str(v) for _, v in quadros)
    fracoes = ";".join(f"{t / ciclo:.4f}".rstrip("0").rstrip(".") for t, _ in quadros)
    modo = ' calcMode="discrete"' if salto else ""
    return (
        f'<animate attributeName="{atributo}" values="{valores}" keyTimes="{fracoes}"{modo} '
        f'dur="{_num(ciclo)}s" repeatCount="indefinite"/>'
    )


def posicoes_x(total):
    """x de cada caixa, espalhando as etapas por toda a largura."""
    passo = (LARGURA - 2 * MARGEM - CAIXA_L) / max(total - 1, 1)
    return [MARGEM + i * passo for i in range(total)]


def etapa(dados, x, i, ciclo):
    """Caixa de uma etapa: borda e ícone acompanham o estado dela."""
    comeco, fim = tempos(i)
    cor = animar(
        "stroke",
        [(0, CORES["cinza"]), (comeco, CORES["amarelo"]), (fim, CORES["verde"])],
        ciclo,
        salto=True,
    )
    girando = animar("opacity", [(0, 0), (comeco, 1), (fim, 0)], ciclo, salto=True)
    feito = animar("opacity", [(0, 0), (fim, 1)], ciclo, salto=True)
    ix, iy = x + 18, CAIXA_Y + 24    # centro do ícone
    return (
        f'<rect x="{_num(x)}" y="{CAIXA_Y}" width="{CAIXA_L}" height="{CAIXA_A}" rx="8" '
        f'fill="{CORES["fundo"]}" stroke="{CORES["cinza"]}" stroke-width="1.5">{cor}</rect>'
        # esperando: círculo vazio
        f'<circle cx="{_num(ix)}" cy="{iy}" r="7" fill="none" stroke="{CORES["cinza"]}" '
        f'stroke-width="1.5">{cor}</circle>'
        # rodando: miolo amarelo piscando
        f'<g opacity="0">{girando}<circle cx="{_num(ix)}" cy="{iy}" r="3.5" '
        f'fill="{CORES["amarelo"]}"><animate attributeName="r" values="2;4.5;2" dur="0.6s" '
        f'repeatCount="indefinite"/></circle></g>'
        # concluída: ✓ desenhado como caminho (não depende da fonte ter o símbolo)
        f'<path d="M{_num(ix - 3.5)} {iy} l2.5 3 l4.5 -5.5" fill="none" '
        f'stroke="{CORES["verde"]}" stroke-width="1.8" opacity="0">{feito}</path>'
        f'<text x="{_num(x + 33)}" y="{CAIXA_Y + 29}" font-family="{FONTE_MONO}" font-size="14" '
        f'fill="{CORES["texto"]}">{escape(dados["nome"], quote=False)}</text>'
        f'<text x="{_num(x + 12)}" y="{CAIXA_Y + 49}" font-family="{FONTE_MONO}" font-size="11" '
        f'fill="{CORES["cinza"]}">{escape(dados["detalhe"], quote=False)}</text>'
    )


def ligacao(x1, x2, i, ciclo):
    """Linha entre a etapa `i` e a seguinte, que se preenche quando `i` termina."""
    y = CAIXA_Y + CAIXA_A / 2
    fim = tempos(i)[1]
    encher = animar("x2", [(0, _num(x1)), (fim, _num(x1)), (fim + LIGANDO, _num(x2))], ciclo)
    return (
        f'<line x1="{_num(x1)}" y1="{y}" x2="{_num(x2)}" y2="{y}" stroke="{CORES["borda"]}" '
        f'stroke-width="2"/>'
        f'<line x1="{_num(x1)}" y1="{y}" x2="{_num(x1)}" y2="{y}" stroke="{CORES["verde"]}" '
        f'stroke-width="2">{encher}</line>'
    )


def linha_log(prefixo, texto, i, comeco, ciclo, cor=CORES["texto"], cor_prefixo=CORES["ciano"]):
    """Linha do painel digitada a partir de `comeco`.

    É o mesmo clipPath da digitar(), mas em loop com o resto do pipeline.
    """
    completo = f"{prefixo} {texto}"
    x, y = MARGEM + 16, LOG_Y + 54 + i * LOG_PASSO
    fim = comeco + duracao_digitacao(completo, VEL_LOG)
    largura = _num(largura_texto(completo, LOG_FONTE))
    return (
        f'<clipPath id="log-{i}"><rect x="{x - 2}" y="{y - LOG_FONTE}" '
        f'height="{_num(LOG_FONTE * 1.45)}" width="0">'
        f'{animar("width", [(0, 0), (comeco, 0), (fim, largura)], ciclo)}</rect></clipPath>'
        f'<text x="{x}" y="{y}" font-family="{FONTE_MONO}" font-size="{LOG_FONTE}" '
        f'fill="{cor}" clip-path="url(#log-{i})">'
        f'<tspan fill="{cor_prefixo}">{escape(prefixo, quote=False)}</tspan> '
        f"{escape(texto, quote=False)}</text>"
    )


def gerar(perfil):
    """Devolve o SVG completo da seção 04."""
    etapas = perfil["pipeline"]
    total = len(etapas)
    ciclo = duracao_ciclo(total)
    xs = posicoes_x(total)

    ligacoes = "".join(
        ligacao(xs[i] + CAIXA_L, xs[i + 1], i, ciclo) for i in range(total - 1)
    )
    caixas = "".join(etapa(e, xs[i], i, ciclo) for i, e in enumerate(etapas))
    logs = "".join(
        linha_log(f'[{e["nome"]}]', e["log"], i, tempos(i)[0], ciclo)
        for i, e in enumerate(etapas)
    )
    logs += linha_log(
        "✓", "pipeline concluído", total, tempos(total - 1)[1] + 0.2, ciclo,
        cor=CORES["verde"], cor_prefixo=CORES["verde"],
    )

    altura_log = 54 + total * LOG_PASSO + 18
    painel = (
        f'<rect x="{MARGEM}" y="{LOG_Y}" width="{LARGURA - 2 * MARGEM}" height="{altura_log}" '
        f'rx="8" fill="{CORES["fundo"]}" stroke="{CORES["borda"]}"/>'
        f'<text x="{MARGEM + 16}" y="{LOG_Y + 24}" font-family="{FONTE_MONO}" font-size="12" '
        f'fill="{CORES["cinza"]}">logs</text>'
    )
    return cartao(
        LARGURA,
        LOG_Y + altura_log + MARGEM,
        titulo_secao("04", "Como eu trabalho, como um pipeline CI/CD")
        + ligacoes
        + caixas
        + painel
        + logs,
    )
