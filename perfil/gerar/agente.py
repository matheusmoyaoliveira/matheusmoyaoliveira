"""Seção 01: apresentação no estilo "agente de IA no terminal".

O agente recebe uma tarefa, "pensa", chama 3 ferramentas e responde com o
resumo do perfil. Os textos das ferramentas vêm do perfil.yaml.
"""

from html import escape

from gerar.tema import (
    CORES,
    FONTE_MONO,
    PROPORCAO_CARACTERE,
    _num,
    aparecer,
    cursor,
    digitar,
    janela_terminal,
)

LARGURA = 820
TAMANHO = 16          # tamanho da fonte das linhas
ALTURA_LINHA = 26
X = 28                # margem esquerda do texto
TOPO = 36 + 34        # barra de título + respiro até a 1ª linha

# velocidades: quem digita o comando é "a pessoa"; o agente escreve mais rápido
VEL_PESSOA = 22
VEL_AGENTE = 45


def roteiro(perfil):
    """Lista de passos do terminal: (texto, cor, tipo, pausa_depois).

    tipo:
      - "pessoa": digitado no ritmo de uma pessoa;
      - "agente": digitado no ritmo do agente;
      - "saida": resultado de ferramenta, aparece de uma vez (como num terminal real).
    """
    linguagens = ", ".join(perfil["stack"]["linguagens"])
    repos = " · ".join(p["apelido"] for p in perfil["projetos"])
    pessoa = perfil["pessoa"]
    status = "disponível" if pessoa["disponivel"] else "indisponível"

    passos = [
        ('$ matheus-agent run --tarefa "apresentar perfil"', CORES["ciano_claro"], "pessoa", 0.5),
        ("◆ pensando…", CORES["roxo_claro"], "agente", 0.7),
        ('→ tool: ler_arquivo("perfil.yaml")', CORES["ciano"], "agente", 0.25),
        (f"✓ stack: {linguagens}", CORES["verde"], "saida", 0.35),
        ("→ tool: pytest.rodar()", CORES["ciano"], "agente", 0.25),
        ("✓ testes passando", CORES["verde"], "saida", 0.35),
        ("→ tool: github.listar_repos()", CORES["ciano"], "agente", 0.25),
        (f"✓ {repos}", CORES["verde"], "saida", 0.5),
        ("◆ resposta", CORES["roxo_claro"], "agente", 0.2),
    ]
    passos += [(linha, CORES["texto"], "agente", 0.1) for linha in pessoa["resumo"]]
    passos.append((f"● {status} · {pessoa['cidade']}", CORES["verde"], "agente", 0))
    return passos


def contar_ferramentas(passos):
    """Quantas ferramentas o agente chamou (linhas que começam com '→ tool')."""
    return sum(1 for texto, *_ in passos if texto.startswith("→ tool"))


def selo(texto, x_direita, y, inicio):
    """Etiqueta arredondada alinhada à direita, que surge no fim da animação."""
    tamanho = 12
    largura = (len(texto) + 2) * PROPORCAO_CARACTERE * tamanho
    x = x_direita - largura
    conteudo = (
        f'<rect x="{_num(x)}" y="{_num(y - 14)}" width="{_num(largura)}" height="20" rx="10" '
        f'fill="none" stroke="{CORES["roxo"]}"/>'
        f'<text x="{_num(x + largura / 2)}" y="{_num(y)}" text-anchor="middle" '
        f'font-family="{FONTE_MONO}" font-size="{tamanho}" fill="{CORES["roxo"]}">{texto}</text>'
    )
    return aparecer(conteudo, inicio, dur=0.5)


def gerar(perfil):
    """Devolve o SVG completo da seção 01."""
    passos = roteiro(perfil)
    partes = []
    tempo = 0.4  # respiro antes de começar a digitar

    for i, (texto, cor, tipo, pausa) in enumerate(passos):
        y = TOPO + i * ALTURA_LINHA
        if tipo == "saida":
            svg = aparecer(
                f'<text x="{X}" y="{y}" font-family="{FONTE_MONO}" font-size="{TAMANHO}" '
                f'fill="{cor}">{escape(texto, quote=False)}</text>',
                tempo,
                dur=0.2,
            )
            fim = tempo + 0.2
        else:
            velocidade = VEL_PESSOA if tipo == "pessoa" else VEL_AGENTE
            svg, fim = digitar(texto, X, y, tempo, f"l{i}", cor, TAMANHO, velocidade)
        partes.append(svg)
        tempo = fim + pausa  # regra 3: a próxima linha começa onde esta terminou

    # cursor piscando logo depois do último caractere
    ultimo = passos[-1][0]
    y_ultimo = TOPO + (len(passos) - 1) * ALTURA_LINHA
    x_cursor = X + (len(ultimo) + 1) * PROPORCAO_CARACTERE * TAMANHO
    partes.append(cursor(x_cursor, y_ultimo, tempo, TAMANHO, CORES["verde"]))

    n = contar_ferramentas(passos)
    partes.append(selo(f"agente · {n} ferramentas usadas", LARGURA - 16, 23, tempo))

    altura = TOPO + (len(passos) - 1) * ALTURA_LINHA + 30
    return janela_terminal(LARGURA, altura, "matheus-agent · terminal", "".join(partes))
