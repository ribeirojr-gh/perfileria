"""Guia do usuário online: as MESMAS páginas do PDF (``site/guias/capitulos/*.html``, via ``site/guias/conteudo.py``) como
páginas HTML do site, em ``guia/`` (índice) e ``guia/<capítulo>/`` (uma por capítulo). Sem JavaScript e sem terceiros.

Chamado por ``build_site.py``. Aqui só se transforma o corpo de cada capítulo para o tema do site:

* o ``<h2>`` e o primeiro ``<p class="lead">`` do capítulo viram o título (``<h1>``) e o resumo da página;
* ``<h3>`` vira ``<h2>`` (a página tem um ``<h1>`` só), ``class="aviso"`` vira ``class="notice"`` (estilo do site) e cada
  ``<table>`` ganha um ``<div class="tabela">`` (rolagem horizontal no celular);
* as capturas (``site/guias/img/*.png``, 2x, grandes) viram WebP reduzido em ``_site/guia/img/`` (largura máxima
  :data:`LARGURA_MAX`, qualidade :data:`QUALIDADE`), com ``width``/``height`` reais e ``loading="lazy"``. Nada de binário novo
  vai para o git: a conversão é feita a cada montagem.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

from PIL import Image

AQUI = Path(__file__).resolve().parent
GUIAS = AQUI.parent / "guias"
sys.path.insert(0, str(GUIAS))
import conteudo  # noqa: E402  # pyright: ignore[reportMissingImports]  (caminho posto em sys.path acima)

LARGURA_MAX = 1400  # px; as capturas são 2x (≈2560 px): metade basta para a coluna de texto e para telas de alta densidade
QUALIDADE = 80      # WebP com perda; as marcas numeradas e o texto das telas continuam legíveis (conferido nas capturas)
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
         "novembro", "dezembro"]


def converter_imagens(destino: Path) -> dict[str, tuple[int, int]]:
    """PNG de ``site/guias/img`` -> WebP em ``destino``; devolve ``{nome: (largura, altura)}`` do arquivo gravado."""
    destino.mkdir(parents=True, exist_ok=True)
    tamanhos = {}
    for png in sorted(conteudo.IMG.glob("*.png")):
        with Image.open(png) as im:
            im = im.convert("RGB")
            if im.width > LARGURA_MAX:
                im = im.resize((LARGURA_MAX, round(im.height * LARGURA_MAX / im.width)), Image.Resampling.LANCZOS)
            im.save(destino / f"{png.stem}.webp", "WEBP", quality=QUALIDADE, method=6)
            tamanhos[png.stem] = im.size
    return tamanhos


def _corpo(c: dict, tamanhos: dict[str, tuple[int, int]], prefixo_img: str) -> str:
    corpo = c["corpo"]
    corpo = re.sub(r"<h2[^>]*>.*?</h2>\s*", "", corpo, count=1, flags=re.S)
    corpo = re.sub(r'<p class="lead">.*?</p>\s*', "", corpo, count=1, flags=re.S)
    corpo = re.sub(r"<h3(\b[^>]*)>(.*?)</h3>", r"<h2\1>\2</h2>", corpo, flags=re.S)
    corpo = corpo.replace('class="aviso"', 'class="notice"')
    corpo = re.sub(r"(<table>.*?</table>)", r'<div class="tabela">\1</div>', corpo, flags=re.S)

    def img(m: re.Match) -> str:
        nome = m.group(1)
        w, h = tamanhos[nome]
        return f'src="{prefixo_img}{nome}.webp" width="{w}" height="{h}" loading="lazy" decoding="async"'

    corpo = re.sub(r'src="@IMG/([\w-]+)"', img, corpo)
    # ids estáveis nas seções (âncora para citar): "3.1 O cabeçalho" -> id="s3-1"
    return re.sub(r"<h2>(\d+)\.(\d+) ", lambda m: f'<h2 id="s{m.group(1)}-{m.group(2)}">{m.group(1)}.{m.group(2)} ', corpo)


def paginas(versao: str, destino_img: Path) -> list[dict]:
    """Capítulos prontos para o site: ``slug, titulo, lead, corpo`` (corpo já no tema), ``anterior``/``proximo``."""
    hoje = __import__("datetime").date.today()
    caps = conteudo.carregar(versao, f"{hoje.day} de {MESES[hoje.month - 1]} de {hoje.year}")
    tamanhos = converter_imagens(destino_img)
    for c in caps:
        c["corpo"] = _corpo(c, tamanhos, "../img/")
    for i, c in enumerate(caps):
        c["anterior"] = caps[i - 1] if i else None
        c["proximo"] = caps[i + 1] if i + 1 < len(caps) else None
    return caps


def navegacao(c: dict) -> str:
    """Links para o capítulo anterior e o seguinte (relativos a ``guia/<slug>/``)."""
    def link(x, rotulo, cls):
        return f'<a class="{cls}" href="../{x["slug"]}/">{rotulo}: {html.escape(x["titulo"])}</a>' if x else ""
    return f'<nav class="guia-nav" aria-label="Capítulos">{link(c["anterior"], "Anterior", "ant")}' \
           f'{link(c["proximo"], "Próximo", "prox")}</nav>'


def lista_capitulos(caps: list[dict], prefixo: str) -> str:
    """Lista dos capítulos com o resumo, para o índice do guia e para a página ``guias``."""
    itens = "".join(f'<li><a href="{prefixo}{c["slug"]}/">{html.escape(c["titulo"])}</a>'
                    f'<span class="fonte"> · {html.escape(c["lead"])}</span></li>' for c in caps)
    return f'<ol class="guia-lista">{itens}</ol>'
