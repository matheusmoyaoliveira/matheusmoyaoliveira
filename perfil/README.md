# Como este perfil é gerado

As imagens do meu perfil são SVGs animados, gerados em Python a partir de um único arquivo de dados. Não há JavaScript, porque o GitHub bloqueia: as animações usam só SMIL, os elementos de animação do próprio SVG.

```
perfil.yaml ──► gerar/main.py ──► svg/*.svg ──► README.md
                     ▲
API do GitHub ───────┘  (só o grafo do Git, uma vez por dia)
```

## Seções

| Imagem | Módulo | O que mostra | Técnica |
|---|---|---|---|
| `agente.svg` | `agente.py` | Apresentação como um agente no terminal | `clipPath` com largura animada (efeito de digitar) |
| `rede.svg` | `rede.py` | Stack como rede neural | `animateMotion` com `keyPoints` e `keyTimes` |
| `embeddings.svg` | `embeddings.py` | Projetos como busca por similaridade | similaridade de cosseno calculada em Python |
| `pipeline.svg` | `pipeline.py` | Forma de trabalho como pipeline CI/CD | animações em loop com o mesmo ciclo |
| `git_grafo.svg` | `git_grafo.py` | Commits, branches e merges reais | API do GitHub e `stroke-dashoffset` |

`tema.py` reúne as cores, as fontes e as peças que as seções compartilham.

## Decisões

- **Os números são reais.** As notas de similaridade comparam as palavras do perfil com as de cada projeto; não há um modelo de embeddings. O grafo vem do histórico público do GitHub.
- **Saída estável.** Semente fixa e nenhuma data de geração na imagem: com os mesmos dados, o arquivo sai idêntico, e o workflow só faz commit quando algo mudou.
- **O workflow não se conta.** Os commits que ele mesmo faz ficam fora do grafo. Senão, cada atualização geraria outra.
- **Permissão mínima.** O workflow usa o `GITHUB_TOKEN` temporário do próprio Actions, só com `contents: write`. Não há token pessoal.

## Como rodar

Precisa de Python 3.12 ou mais novo. Na raiz do repositório:

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt   # no Linux e no Mac: .venv/bin/python
.venv/Scripts/python -m pytest
.venv/Scripts/python perfil/gerar/main.py                 # seções do perfil.yaml
.venv/Scripts/python perfil/gerar/main.py git_grafo       # grafo do Git (acessa a API)
```

Para atualizar o perfil, edite o `perfil.yaml` e rode o `main.py`.
