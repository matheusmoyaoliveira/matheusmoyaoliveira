"""Seção 05: o grafo do Git, desenhado com commits de verdade.

O caminho dos dados:
    API do GitHub -> commits e branches -> em que branch cada commit nasceu
    -> posição de cada um no desenho -> SVG

Só usa dados públicos. Se existir a variável de ambiente GITHUB_TOKEN, ela
vai junto no pedido (com token, o GitHub aceita muito mais pedidos por hora).
"""

import heapq
import json
import os
import re
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape

from gerar.tema import CORES, FONTE_MONO, _num, aparecer, cartao, titulo_secao

API = "https://api.github.com"
# Título dos commits que o workflow diário faz. Eles ficam fora do desenho e das
# contas: senão cada atualização mudaria o grafo e geraria outra, sem fim.
MENSAGEM_ROBO = "chore: atualiza grafo do git"

MAX_COMMITS = 24
REPOS_CANDIDATOS = 5             # entre quantos repositórios procurar o mais recente

LARGURA = 820
X_INICIO, X_FIM = 120, 780
Y_INICIO = 88
PISTA = 52                       # distância vertical entre as branches
LETRA_ROTULO = 6.1               # largura de um caractere na fonte 11
CORES_FEATURE = [CORES["ciano"], CORES["amarelo"], CORES["verde"], CORES["roxo_claro"]]


# ======================================================== API do GitHub ===


def pedir(caminho):
    """GET na API do GitHub; devolve o JSON já convertido em listas e dicionários."""
    cabecalhos = {"Accept": "application/vnd.github+json", "User-Agent": "perfil-readme"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        cabecalhos["Authorization"] = f"Bearer {token}"
    pedido = urllib.request.Request(API + caminho, headers=cabecalhos)
    with urllib.request.urlopen(pedido, timeout=30) as resposta:
        return json.load(resposta)


def eh_robo(commit):
    return commit["mensagem"].startswith(MENSAGEM_ROBO)


def simplificar(bruto):
    """Do JSON enorme de um commit, guarda só o que o desenho usa."""
    return {
        "sha": bruto["sha"],
        "pais": [p["sha"] for p in bruto["parents"]],
        "mensagem": bruto["commit"]["message"].splitlines()[0],
        "data": bruto["commit"]["committer"]["date"],
    }


def repo_mais_recente(repos, pedir=pedir):
    """O repositório com o commit mais novo, sem contar os do workflow."""
    candidatos = []
    for repo in repos[:REPOS_CANDIDATOS]:
        base = f"/repos/{repo['full_name']}"
        commits = pedir(f"{base}/commits?per_page=30")
        # num repositório com Git Flow, o trabalho recente está na develop
        if any(b["name"] == "develop" for b in pedir(f"{base}/branches?per_page=100")):
            commits += pedir(f"{base}/commits?sha=develop&per_page=30")
        datas = [c["data"] for c in map(simplificar, commits) if not eh_robo(c)]
        if datas:
            candidatos.append((max(datas), repo["full_name"], repo["default_branch"]))
    _, nome, padrao = max(candidatos)
    return nome, padrao


def buscar_historico(nome, padrao, pedir=pedir):
    """Commits e branches de um repositório: ({sha: commit}, {branch: sha})."""
    pontas = {b["name"]: b["commit"]["sha"] for b in pedir(f"/repos/{nome}/branches?per_page=100")}
    commits = {}
    # principal e develop primeiro: elas costumam já trazer os commits das features
    for branch in sorted(pontas, key=lambda b: (b != padrao, b != "develop", b)):
        if pontas[branch] not in commits:
            for bruto in pedir(f"/repos/{nome}/commits?sha={pontas[branch]}&per_page=60"):
                commits[bruto["sha"]] = simplificar(bruto)
    return commits, pontas


def contar_commits(usuario, repos, desde, pedir=pedir):
    """(commits, repositórios) do usuário desde uma data, na branch principal de cada um."""
    total, com_commit = 0, 0
    for repo in repos:
        if repo["pushed_at"] < desde:
            continue
        do_repo, pagina = 0, 1
        while True:
            lote = pedir(f"/repos/{repo['full_name']}/commits?author={usuario}"
                         f"&since={desde}&per_page=100&page={pagina}")
            do_repo += sum(1 for c in lote if not eh_robo(simplificar(c)))
            if len(lote) < 100:
                break
            pagina += 1
        total += do_repo
        com_commit += do_repo > 0
    return total, com_commit


def coletar(usuario, pedir=pedir, hoje=None):
    """Junta tudo o que o desenho precisa."""
    hoje = hoje or datetime.now(timezone.utc)
    desde = (hoje - timedelta(days=365)).strftime("%Y-%m-%dT00:00:00Z")
    repos = [r for r in pedir(f"/users/{usuario}/repos?per_page=100&sort=pushed") if not r["fork"]]
    nome, padrao = repo_mais_recente(repos, pedir)
    commits, pontas = buscar_historico(nome, padrao, pedir)
    total, com_commit = contar_commits(usuario, repos, desde, pedir)
    return {"repo": nome, "padrao": padrao, "commits": commits, "pontas": pontas,
            "total_ano": total, "repos_ano": com_commit}


# ======================================== de commits para um grafo pronto ===


def sem_robo(commits, pontas):
    """Tira os commits do workflow, ligando cada filho direto ao "avô"."""

    def real(sha):
        while sha in commits and eh_robo(commits[sha]) and commits[sha]["pais"]:
            sha = commits[sha]["pais"][0]
        return sha

    limpos = {
        sha: {**c, "pais": [real(p) for p in c["pais"]]}
        for sha, c in commits.items() if not eh_robo(c)
    }
    return limpos, {branch: real(sha) for branch, sha in pontas.items()}


def nome_no_merge(mensagem):
    """Nome da branch escrito na mensagem de um merge, ou None."""
    achado = re.search(r"Merge pull request #\d+ from [^/\s]+/(\S+)", mensagem) or re.search(
        r"Merge (?:remote-tracking )?branch '(?:origin/)?([^']+)'", mensagem)
    return achado.group(1) if achado else None


def dar_branches(commits, pontas, padrao):
    """Descobre em que branch cada commit nasceu: {sha: branch}.

    O Git não guarda isso, uma branch é só uma etiqueta no último commit. A
    pista é o "primeiro pai": seguindo sempre por ele a partir da ponta,
    andamos pela própria branch, sem entrar nas que foram mergeadas nela.
    """
    dono = {}

    def andar(sha, branch):
        while sha in commits and sha not in dono:
            dono[sha] = branch
            sha = commits[sha]["pais"][0] if commits[sha]["pais"] else None

    def ordem(branch):
        data = commits[pontas[branch]]["data"] if pontas[branch] in commits else ""
        return (branch != padrao, branch != "develop", data, branch)

    for branch in sorted(pontas, key=ordem):
        andar(pontas[branch], branch)
    # branches já apagadas: o nome sobrou na mensagem do merge
    for sha in sorted(commits, key=lambda s: commits[s]["data"]):
        for pai in commits[sha]["pais"][1:]:
            andar(pai, nome_no_merge(commits[sha]["mensagem"]) or "branch")
    return dono


def em_ordem(commits):
    """Do mais antigo para o mais novo, com todo pai antes dos seus filhos."""
    faltam = {s: sum(p in commits for p in c["pais"]) for s, c in commits.items()}
    filhos = {}
    for sha, c in commits.items():
        for pai in c["pais"]:
            filhos.setdefault(pai, []).append(sha)
    fila = [(commits[s]["data"], s) for s, n in faltam.items() if n == 0]
    heapq.heapify(fila)
    ordem = []
    while fila:
        _, sha = heapq.heappop(fila)
        ordem.append(sha)
        for filho in filhos.get(sha, []):
            faltam[filho] -= 1
            if faltam[filho] == 0:
                heapq.heappush(fila, (commits[filho]["data"], filho))
    return ordem


def dar_pistas(ordem, dono, commits, padrao):
    """Linha horizontal de cada branch: principal = 0, develop = 1, features depois.

    Uma feature reaproveita a pista de outra que já terminou.
    """
    pistas = {padrao: 0}
    if "develop" in dono.values():
        pistas["develop"] = 1
    primeira = len(pistas)
    lugar = {sha: i for i, sha in enumerate(ordem)}
    trechos = {}
    for sha in ordem:
        if dono[sha] in pistas:
            continue
        fim = max([lugar[sha]] + [lugar[f] for f in ordem if sha in commits[f]["pais"]])
        inicio, antes = trechos.get(dono[sha], (lugar[sha], 0))
        trechos[dono[sha]] = (inicio, max(antes, fim))
    livre_em = []                # quando cada pista de feature fica livre
    for branch, (inicio, fim) in sorted(trechos.items(), key=lambda t: t[1]):
        for i, livre in enumerate(livre_em):
            if livre <= inicio:
                break
        else:
            i = len(livre_em)
            livre_em.append(0)
        livre_em[i] = fim
        pistas[branch] = primeira + i
    return pistas


# ============================================================== desenho ===


def aresta(x1, y1, x2, y2, merge, passo):
    """Caminho entre pai e filho. Curva na saída (branch nova) ou na chegada (merge)."""
    if y1 == y2:
        return f"M{_num(x1)} {y1} L{_num(x2)} {y2}"
    if merge:
        xc = x2 - passo
        return (f"M{_num(x1)} {y1} L{_num(xc)} {y1} "
                f"C{_num(x2 - passo / 2)} {y1} {_num(x2 - passo / 2)} {y2} {_num(x2)} {y2}")
    xc = x1 + passo
    return (f"M{_num(x1)} {y1} C{_num(x1 + passo / 2)} {y1} {_num(x1 + passo / 2)} {y2} "
            f"{_num(xc)} {y2} L{_num(x2)} {y2}")


def rotulos_features(ordem, dono, pistas, xs, cores, tempo_de):
    """Nome de cada feature embaixo da sua pista, em 2 alturas para não encostar."""
    svg, ocupado = "", {}
    vistos = set()
    for sha in ordem:
        branch = dono[sha]
        if branch in vistos or branch == "develop" or pistas[branch] == 0:
            continue
        vistos.add(branch)
        nome = branch.removeprefix("feature/")
        nome = nome if len(nome) <= 24 else nome[:23] + "…"
        largura = len(nome) * LETRA_ROTULO
        x = min(xs[sha] - 4, LARGURA - 24 - largura)
        for altura in (0, 1):
            chave = (pistas[branch], altura)
            if ocupado.get(chave, 0) + 8 <= x:
                break
        else:
            continue             # sem espaço: melhor sem rótulo do que ilegível
        ocupado[chave] = x + largura
        y = Y_INICIO + pistas[branch] * PISTA + 19 + altura * 13
        svg += aparecer(
            f'<text x="{_num(x)}" y="{y}" font-family="{FONTE_MONO}" font-size="11" '
            f'fill="{cores[branch]}">{escape(nome)}</text>', tempo_de[sha])
    return svg


def desenhar(dados):
    """Monta o SVG a partir do que coletar() devolveu. Não acessa a internet."""
    padrao = dados["padrao"]
    commits, pontas = sem_robo(dados["commits"], dados["pontas"])
    dono = dar_branches(commits, pontas, padrao)
    commits = {s: c for s, c in commits.items() if s in dono}
    ordem = em_ordem(commits)[-MAX_COMMITS:]
    pistas = dar_pistas(ordem, dono, commits, padrao)

    cores = {padrao: CORES["texto"], "develop": CORES["roxo"]}
    for branch in dict.fromkeys(dono[s] for s in ordem):
        if branch not in cores:
            cores[branch] = CORES_FEATURE[(len(cores) - 2) % len(CORES_FEATURE)]

    passo = (X_FIM - X_INICIO) / max(len(ordem) - 1, 1)
    xs = {s: X_INICIO + i * passo for i, s in enumerate(ordem)}
    ys = {s: Y_INICIO + pistas[dono[s]] * PISTA for s in ordem}
    tempo_de = {s: 0.4 + i * 0.16 for i, s in enumerate(ordem)}

    # guias apagadas e nomes das pistas, à esquerda
    n_pistas = max(pistas.values()) + 1
    nomes = {0: padrao, **({1: "develop"} if "develop" in pistas else {})}
    guias = "".join(
        f'<line x1="{X_INICIO - 12}" y1="{y}" x2="{X_FIM + 12}" y2="{y}" '
        f'stroke="{CORES["borda"]}" stroke-dasharray="2 5"/>'
        f'<text x="28" y="{y + 4}" font-family="{FONTE_MONO}" font-size="12" '
        f'fill="{cores.get(nome, CORES["cinza"])}">{escape(nome)}</text>'
        for i in range(n_pistas)
        for y, nome in [(Y_INICIO + i * PISTA, nomes.get(i, "feature/*"))]
    )

    arestas, nos = "", ""
    for sha in ordem:
        for n, pai in enumerate(commits[sha]["pais"]):
            if pai not in xs:
                continue
            cor = cores[dono[pai]] if n else cores[dono[sha]]
            d = aresta(xs[pai], ys[pai], xs[sha], ys[sha], n > 0, passo)
            # pathLength=1: o traço inteiro "mede" 1, então animar de 1 a 0 o desenha
            arestas += (
                f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="2" pathLength="1" '
                f'stroke-dasharray="1" stroke-dashoffset="1"><animate '
                f'attributeName="stroke-dashoffset" values="1;0" dur="0.30s" '
                f'begin="{_num(tempo_de[sha] - 0.15)}s" fill="freeze"/></path>'
            )
        merge = len(commits[sha]["pais"]) > 1
        cor = cores[dono[sha]]
        nos += aparecer(
            f'<circle cx="{_num(xs[sha])}" cy="{ys[sha]}" r="{6 if merge else 5}" '
            f'fill="{CORES["painel"] if merge else cor}" stroke="{cor}" stroke-width="2"/>',
            tempo_de[sha], dur=0.2)

    ultimo = ordem[-1]
    pulso = aparecer(
        f'<circle cx="{_num(xs[ultimo])}" cy="{ys[ultimo]}" r="6" fill="none" '
        f'stroke="{cores[dono[ultimo]]}"><animate attributeName="r" values="6;16" dur="1.8s" '
        f'repeatCount="indefinite"/><animate attributeName="opacity" values="0.8;0" dur="1.8s" '
        f'repeatCount="indefinite"/></circle>', tempo_de[ultimo])

    y_rodape = Y_INICIO + (n_pistas - 1) * PISTA + 66
    data = "/".join(reversed(commits[ultimo]["data"][:10].split("-")))
    mensagem = commits[ultimo]["mensagem"]
    mensagem = mensagem if len(mensagem) <= 70 else mensagem[:69] + "…"
    linhas = [
        (CORES["verde"], f"● {data} · {mensagem}"),
        (CORES["texto"], f"repositório: {dados['repo'].split('/')[1]} · "
                         f"últimos {len(ordem)} commits, círculo vazado = merge"),
        (CORES["cinza"], f"{dados['total_ano']} commits em {dados['repos_ano']} repositórios "
                         f"públicos nos últimos 12 meses (branch principal)"),
    ]
    rodape = "".join(
        f'<text x="28" y="{y_rodape + i * 21}" font-family="{FONTE_MONO}" font-size="12" '
        f'fill="{cor}">{escape(texto, quote=False)}</text>'
        for i, (cor, texto) in enumerate(linhas)
    )
    return cartao(
        LARGURA, y_rodape + 2 * 21 + 24,
        titulo_secao("05", "Atividade, direto do histórico do Git")
        + guias + arestas + nos + pulso
        + rotulos_features(ordem, dono, pistas, xs, cores, tempo_de) + rodape,
    )


def gerar(perfil):
    """Devolve o SVG completo da seção 05 (acessa a API do GitHub)."""
    return desenhar(coletar(perfil["pessoa"]["usuario_github"]))
