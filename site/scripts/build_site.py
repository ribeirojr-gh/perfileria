#!/usr/bin/env python3
"""Monta o site do PerfilerIA em ``site/_site/`` e o confere.

O site é só em português do Brasil. Cada página é um modelo HTML de ``site/src/`` (com os trechos comuns de
``site/src/_partials/``) preenchido com os valores de :data:`PAGES`, de ``site/site.toml`` e dos números de
``results/*.csv`` (``scripts/resultados.py``): nenhum número de resultado é digitado nas páginas.

Origem: o gerador de outro site do laboratório (mesmo visual, "AI Agency
Website", tema escuro por padrão com botão de tema, ícones SVG inline, ampliação das telas e perguntas do MDraft) com a
paleta do PerfilerIA (verde, branco e amarelo; ADR 0003) concentrada em dois blocos de variáveis de ``src/styles.css``.
Sem plano comercial, sem preço e sem demonstração: o botão principal é "Instalar e abrir".

Tamanho das imagens: os modelos NÃO escrevem ``width``/``height``. A montagem lê o tamanho real de cada imagem local
(:func:`size_images`) e grava os atributos, para que trocar uma captura de tela por outra de tamanho diferente não
quebre a conferência nem faça a página saltar.

A página ``guias/`` publica o documento técnico (``docs/pdf/guia-tecnico.pdf``, gerado por ``docs/build_docs.py``), o guia
do usuário e o folheto (os PDFs de ``src/assets/guias/``, achados por padrão de nome, para não depender do nome do
produto) e os vídeos narrados de ``src/assets/videos/`` (cartões gerados de ``videos.json``, com a transcrição de cada
``.md``; pôsteres reduzidos de ``scripts/make_posters.py``). Cada bloco que ainda não existe vira um aviso "em
preparação" com o selo XXX. O guia online (``guia/``) vem de ``site/guias/capitulos/`` (``scripts/guia_online.py``).

A montagem falha com: link local quebrado (inclui ``poster``, ``<source>`` e ``<track>``), imagem ausente, imagem sem
``alt`` ou com ``width``/``height`` diferentes do arquivo (SVG: só a existência), JSON-LD inválido ou com chave que o
produto não comprova (``offers``, ``price``, ``author``, ``provider``), pergunta do JSON-LD diferente da que está
visível, recurso de terceiros (script, folha de estilo, imagem, vídeo, legenda, ``url()`` no CSS), ``site.js`` com rede
ou cookie, página acima do orçamento de tamanho (os pôsteres contam; a 404 também é conferida, numa cópia com caminhos
relativos), "R$" em qualquer página (sem preço), cor escrita à mão no CSS fora dos dois blocos de variáveis, vídeo de
``videos.json`` sem ``.mp4``/``.vtt``/``.jpg``/``.md``, ``.mp4`` acima de 25 MB, ``.vtt`` que não começa por ``WEBVTT``,
``videos.json`` e a pasta divergentes, e e-mail, CPF ou CNPJ no HTML (exceto o contato configurado) ou trecho da lista
de confidencialidade (``site/scripts/banned.txt``, uma expressão regular por linha, fora do git; sem ele essa parte é
pulada e o resumo diz isso). Os testes em ``tests/site/`` rodam esta montagem e conferem a página num Chrome real.

    python site/scripts/build_site.py            # monta e confere
    python site/scripts/build_site.py --serve    # ... e serve _site/ em http://localhost:8000/

Ambiente (opcional, fora da publicação):
    SITE_ORIGIN     https://perfileria.example   (provisório: ver site.toml)
    SITE_BASE_PATH  /perfileria                  (vazio para domínio próprio)
"""
from __future__ import annotations

import argparse
import datetime as _dt
import html
import json
import os
import re
import shutil
import sys
import tomllib
import zlib
from html.parser import HTMLParser
from pathlib import Path

from PIL import Image  # só para ler o tamanho real das imagens (width/height sem salto de layout)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guia_online  # noqa: E402  (capítulos do guia do usuário online)
import resultados  # noqa: E402  (números lidos de results/*.csv)

ROOT = Path(__file__).resolve().parent.parent  # site/
REPO = ROOT.parent
SRC = ROOT / "src"
OUT = ROOT / "_site"
CONFIG = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))

ORIGIN = str(os.environ.get("SITE_ORIGIN") or CONFIG["site"]["origin"]).rstrip("/")
BASE = str(os.environ.get("SITE_BASE_PATH", CONFIG["site"]["base_path"])).strip()
BASE = "" if BASE in ("", "/") else "/" + BASE.strip("/")
SITE_URL = f"{ORIGIN}{BASE}/"
PAGE_BUDGET = 450_000  # bytes de HTML + CSS + JS + imagens carregadas de imediato (as de loading="lazy" não contam)
VERSION = CONFIG["produto"]["version"]
CONTACT_URL = CONFIG["produto"].get("contact_url", "").strip()
OWNER = CONFIG["produto"].get("owner", "").strip()
CONTACT_PHONE = CONFIG["produto"].get("contact_phone", "").strip()
CONTACT_LAB_EMAIL = CONFIG["produto"].get("contact_lab_email", "").strip()
#: campo sem dado real (versão piloto): selo visível para os colegas; a montagem conta e lista os que sobram
XXX = '<span class="xxx">XXX</span>'

#: (modelo, destino, título, descrição). O destino define a rota: ``resultados/index.html`` é servido em ``/resultados/``.
PAGES = [
    ("index.html", "index.html",
     "PerfilerIA: perfis de poço interpretados com ciência e inteligência artificial, com o escopo à vista",
     "Leia arquivos LAS, confira as curvas e calcule volume de argila, porosidade, saturação de água e net pay por "
     "equações clássicas; um modelo de IA estima o DTS. Roda no seu computador, com o escopo de validação de cada resultado."),
    ("como-funciona.html", "como-funciona/index.html",
     "Como funciona o PerfilerIA: ciência, inteligência artificial e incerteza",
     "As equações petrofísicas, o modelo híbrido (física mais resíduo de IA), o intervalo conformal por poço e a "
     "validação deixando um poço inteiro de fora."),
    ("resultados.html", "resultados/index.html",
     "Resultados e limites do PerfilerIA",
     "Previsão de DTS em poços do Mar do Norte (FORCE 2020) e testes em poços sintéticos, com os números lidos dos "
     "arquivos de resultado, a ressalva A3 igual a A2 e o que não foi testado."),
    ("guias.html", "guias/index.html",
     "Guias e vídeos do PerfilerIA",
     "O guia do usuário, o folheto e o documento técnico em PDF, o guia online e vídeos narrados com legendas e "
     "transcrição."),
]
TECH_PDF = REPO / "docs" / "pdf" / "guia-tecnico.pdf"  # fonte única: copiado para _site/ na montagem
TECH_NAME = "PerfilerIA-documento-tecnico.pdf"
GUIDES = SRC / "assets" / "guias"
VIDEOS = SRC / "assets" / "videos"
MAX_MP4 = 25_000_000  # bytes: cada vídeo baixa sob demanda, mas um arquivo grande assim indica codificação errada

ROBOTS = "index, follow, max-image-preview:large"
#: o botão principal do cabeçalho e do início (não há demonstração comercial) e o segundo botão
CTA_HREF = "{{ROOT}}#instalar"
CTA_LABEL = "Instalar e abrir"

#: perguntas frequentes: a MESMA lista gera o HTML visível e o JSON-LD (FAQPage), para nunca divergirem
FAQ = [
    ("O PerfilerIA substitui o petrofísico?",
     "Não. Os resultados são estimativas com premissas visíveis e escopo de validação declarado. A decisão e a "
     "responsabilidade pela interpretação continuam com o profissional."),
    ("Funciona fora do Mar do Norte?",
     "Não foi validado. A previsão de DTS foi avaliada em 46 poços do conjunto FORCE 2020, do Mar do Norte "
     "norueguês. Nada foi testado em carbonatos nem em poços de outras bacias."),
    ("Que curvas o programa precisa?",
     "Para interpretar: GR, RHOB, NPHI e RT. Para prever o DTS: DT, GR, RHOB, NPHI e RT. A tela Poço mostra o que o "
     "arquivo tem e avisa o que falta."),
    ("A física com resíduo de IA é melhor que a IA sozinha?",
     "Na previsão de DTS do FORCE 2020, não houve diferença detectável entre as duas (A3 ≈ A2). Nos testes com poços "
     "sintéticos, o modelo híbrido foi melhor, mas esses testes são um teto otimista, porque o gerador usa o mesmo "
     "modelo de laminação da inversão."),
    ("O programa mostra o intervalo de incerteza?",
     "Ainda não. O intervalo P10–P90 por método conformal existe no núcleo de pesquisa e foi testado só em poços "
     "sintéticos; as telas da versão 1.0 mostram valores únicos, com os avisos do cálculo."),
    ("De onde vêm os dados dos resultados?",
     "Dos poços públicos do FORCE 2020 (com atribuição) e de poços sintéticos gerados pelo próprio projeto, que são "
     "dados ilustrativos. Nenhum dado de cliente foi usado."),
    ("Meus arquivos saem do meu computador?",
     "Não. O programa roda no seu computador: o servidor escuta só em 127.0.0.1 e guarda os poços em memória, sem "
     "banco de dados. Este site não grava cookies e não carrega nada de terceiros."),
    ("Como instalo e abro o programa?",
     "Com Python 3.10 ou mais novo e um ambiente virtual ativo, instale com pip install -e \".[web]\" na pasta do "
     "projeto e abra com python -m perfilpoco.api --port 8300. Depois, abra http://127.0.0.1:8300/ no navegador. O "
     "nome do pacote Python continua perfilpoco; só o nome de exibição mudou para PerfilerIA."),
    ("O que vem nas versões 1.1 e 1.2?",
     "Estão em planejamento, sem data. A 1.1 revisa o backend e o frontend (modelo, composição, ciência e "
     "treinamento) com dados adicionais; a 1.2 repete o trabalho com um conjunto bem maior, no servidor local. Cada "
     "etapa traz uma nova rodada de documentação."),
]

#: ícones de traço (estilo lucide, desenhados à mão; ISC), em grade de 24×24. Cada um vira um <svg> inline com a cor,
#: a espessura e o tamanho como ATRIBUTOS do próprio elemento: mesmo se o CSS não carregar, o ícone é um contorno na
#: cor do texto, nunca uma mancha preta. Nos modelos: {{ICON_NOME}}.
ICONS = {
    "shield": '<path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6l7-3z"/><path d="m9 12 2 2 4-4"/>',
    "file_check": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/>'
                  '<path d="m9 15 2 2 4-4"/>',
    "upload": '<path d="M12 15V4"/><path d="m7 9 5-5 5 5"/><path d="M5 20h14"/>',
    "download": '<path d="M12 4v11"/><path d="m7 11 5 5 5-5"/><path d="M5 20h14"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "clipboard": '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 2h6v4H9z"/><path d="m9 14 2 2 4-4"/>',
    "database": '<ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6"/>'
                '<path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "hash": '<path d="M5 9h14M5 15h14M10 4 8 20M16 4l-2 16"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7"/>'
             '<path d="M18 14.5a6.5 6.5 0 0 1 3.5 5.5"/>',
    "chat": '<path d="M5 5h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-8l-5 4v-4H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z"/>',
    "sparkles": '<path d="M11 3l1.9 5.1L18 10l-5.1 1.9L11 17l-1.9-5.1L4 10l5.1-1.9z"/><path d="M19 15v5M16.5 17.5h5"/>',
    "layers": '<path d="m12 3 9 5-9 5-9-5 9-5z"/><path d="m3 13 9 5 9-5"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "gauge": '<path d="M4 18a8 8 0 1 1 16 0"/><path d="m12 18 4-5"/>',
    "flask": '<path d="M9 3h6"/><path d="M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4a2 2 0 0 0 1.8-3l-5-9V3"/><path d="M7.5 15h9"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7"/>',
    "check_circle": '<circle cx="12" cy="12" r="9"/><path d="m8 12.5 3 3 5-6"/>',
    "server": '<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/>'
              '<path d="M7 7.5h.01M7 16.5h.01"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18 14 14 0 0 1 0-18z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2'
           'M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    "moon": '<path d="M20.5 14.5A8.5 8.5 0 0 1 9.5 3.5 8.5 8.5 0 1 0 20.5 14.5Z"/>',
    "x": '<path d="M6 6l12 12M18 6 6 18"/>',
    "book": '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5z"/><path d="M4 21.5V5.5"/><path d="M9 8h7"/>',
    "terminal": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="m7 9 3 3-3 3M13 15h4"/>',
    "play": '<circle cx="12" cy="12" r="9"/><path d="m10 8.5 5 3.5-5 3.5z"/>',
    "chart": '<path d="M4 20V4"/><path d="M4 20h16"/><path d="m7 15 4-5 3 3 5-7"/>',
}


def icon(name: str) -> str:
    return ('<svg class="ic" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
            f"{ICONS[name]}</svg>")


failures: list[str] = []
skipped: list[str] = []


def check(ok: bool, msg: str, quiet: bool = False) -> bool:
    if not ok or not quiet:
        print(("  PASS  " if ok else "  FAIL  ") + msg)
    if not ok:
        failures.append(msg)
    return ok


def partial(name: str) -> str:
    return (SRC / "_partials" / f"{name}.html").read_text(encoding="utf-8")


def fill(text: str, values: dict) -> str:
    """Inclui os ``{{> trecho}}`` e depois os ``{{CHAVE}}`` (repetido até estabilizar: trechos usam valores)."""
    for _ in range(5):
        text = re.sub(r"\{\{>\s*([\w-]+)\s*\}\}", lambda m: partial(m.group(1)), text)
        new = re.sub(r"\{\{([A-Z_0-9]+)\}\}", lambda m: str(values.get(m.group(1), m.group(0))), text)
        if new == text:
            break
        text = new
    left = sorted(set(re.findall(r"\{\{[^}]+\}\}", text)))
    check(not left, f"placeholders não preenchidos {left}" if left else "placeholders preenchidos", quiet=not left)
    return text


def contact_block() -> str:
    """O canal de contato vem de ``site.toml``; vazio, a seção mostra o selo XXX (nada inventado)."""
    if CONTACT_URL.startswith("mailto:"):
        addr = CONTACT_URL.removeprefix("mailto:")
        itens = [f'<li>{icon("mail")}E-mail: <a href="{html.escape(CONTACT_URL)}">{html.escape(addr)}</a></li>']
        if CONTACT_LAB_EMAIL:
            itens.append(f'<li>{icon("mail")}Laboratório (LCCMat): <a href="mailto:{html.escape(CONTACT_LAB_EMAIL)}">'
                         f"{html.escape(CONTACT_LAB_EMAIL)}</a></li>")
        if CONTACT_PHONE:
            tel = "+55" + re.sub(r"\D", "", CONTACT_PHONE)
            itens.append(f'<li>Telefone: <a href="tel:{tel}">{html.escape(CONTACT_PHONE)}</a></li>')
        return '          <ul class="facts">' + "".join(itens) + "</ul>"
    if CONTACT_URL:
        return (f'          <div class="actions actions-center"><a class="btn btn-primary btn-arrow" '
                f'href="{html.escape(CONTACT_URL)}">Entrar em contato</a></div>')
    return f'          <p class="notice">{XXX} Canal de contato (formulário ou e-mail) a definir. Quando existir, ele aparece aqui.</p>'


def force_attribution() -> str:
    """Atribuição do FORCE 2020 onde ele for citado (licença e endereço de ``site.toml``, ``[dados]``)."""
    d = CONFIG["dados"]
    return ('FORCE 2020 Machine Learning Competition with well log data, '
            f'<a href="{html.escape(d["force_url"])}">Zenodo, registro 4351156</a>, '
            f'licença <a href="{html.escape(d["force_licenca_url"])}">{html.escape(d["force_licenca"])}</a>.')


def faq_html() -> str:
    return "\n".join(f"            <details>\n              <summary>{html.escape(q)}</summary>\n"
                     f"              <p>{html.escape(a)}</p>\n            </details>" for q, a in FAQ)


def faq_jsonld() -> str:
    return json.dumps([{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                       for q, a in FAQ], ensure_ascii=False, indent=2)


#: nome de cada página de primeiro nível no ``BreadcrumbList``
CRUMBS = {"como-funciona/": "Como funciona", "resultados/": "Resultados e limites", "guias/": "Guias e vídeos",
          "guia/": "Guia online"}


def breadcrumb(dst: str, title: str) -> str:
    """``BreadcrumbList`` das páginas internas (a do início tem o próprio JSON-LD, e a 404 não tem)."""
    if dst in ("index.html", "404.html"):
        return ""
    path = dst.removesuffix("index.html")
    trail = [("Início", SITE_URL)]
    if path in CRUMBS:
        trail.append((CRUMBS[path], SITE_URL + path))
    else:  # capítulo do guia online
        trail += [(CRUMBS["guia/"], f"{SITE_URL}guia/"), (title.split(" · ")[0], SITE_URL + path)]
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(trail, 1)]}
    return '<script type="application/ld+json">\n      ' + json.dumps(data, ensure_ascii=False) + "\n    </script>"


def values(dst: str, title: str, description: str) -> dict[str, object]:
    depth = dst.count("/")
    rel = "../" * depth or "./"
    url_path = dst.removesuffix("index.html")
    cur = ' aria-current="page"'
    v: dict[str, object] = {
        "ROOT": rel, "AROOT": rel, "TITLE": html.escape(title), "DESCRIPTION": html.escape(description),
        "SITE_URL": SITE_URL, "CANONICAL": SITE_URL + url_path, "ROBOTS": ROBOTS,
        "CANONICAL_LINK": f'<link rel="canonical" href="{SITE_URL + url_path}" />',
        "CTA_HREF": CTA_HREF, "CTA_LABEL": CTA_LABEL, "OG_IMAGE": SITE_URL + "assets/og.png", "VERSION": VERSION,
        "YEAR": str(_dt.date.today().year), "CONTACT_BLOCK": contact_block(), "XXX_TAG": XXX,
        "OWNER": html.escape(OWNER) if OWNER else XXX, "OWNER_NOTE": "" if OWNER else " (nome da organização)",
        "FORCE_ATRIBUICAO": force_attribution(), "FAQ_HTML": faq_html(), "FAQ_JSONLD": faq_jsonld(),
        "JSONLD_PAGE": breadcrumb(dst, title),
        "NAV_COMO": cur if dst.startswith("como-funciona/") else "",
        "NAV_RESULTADOS": cur if dst.startswith("resultados/") else "",
        "NAV_GUIAS": cur if dst.startswith("guias/") else "",
        "NAV_GUIA": cur if dst.startswith("guia/") else "",
    }
    v.update({f"ICON_{k.upper()}": icon(k) for k in ICONS})
    return v


def size_images(text: str, here: Path) -> str:
    """Grava ``width``/``height`` de cada ``<img>`` local a partir do arquivo (os modelos não os escrevem). Trocar uma
    captura por outra de tamanho diferente passa a funcionar sem editar HTML. SVG fica de fora (sem tamanho em pixels),
    e a imagem da ampliação (sem ``src``) também."""
    def one(m: re.Match) -> str:
        tag = m.group(0)
        src = re.search(r'\ssrc="([^"]+)"', tag)
        if not src or src.group(1).startswith(("http", "//", "data:")) or src.group(1).lower().endswith(".svg"):
            return tag
        f = (here / src.group(1).split("?")[0]).resolve()
        if not f.is_file():
            return tag  # ausente: a conferência de links acusa
        with Image.open(f) as pic:
            w, h = pic.size
        tag = re.sub(r'\s(?:width|height)="[^"]*"', "", tag)
        return tag[:-2].rstrip() + f' width="{w}" height="{h}" />' if tag.endswith("/>") else tag[:-1] + f' width="{w}" height="{h}">'

    return re.sub(r"<img\b[^>]*>", one, text)


# ------------------------------------------------------------------ guias e vídeos
def _inflate(raw: bytes) -> bytes:
    try:
        return zlib.decompressobj().decompress(raw)
    except zlib.error:
        return b""


def pdf_pages(path: Path) -> int:
    """Páginas do PDF sem dependência nova (o runner do GitHub não tem ``pdfinfo``): conta os objetos ``/Type /Page``
    soltos e dentro dos fluxos de objetos compactados (o WeasyPrint grava as páginas neles). 0 = não achou: a página
    omite a contagem em vez de mostrar um número errado."""
    data = path.read_bytes()
    chunks = [data] + [_inflate(m.group(1))
                       for m in re.finditer(rb"/Type\s*/ObjStm\b.*?stream\r?\n(.*?)endstream", data, re.S)]
    return sum(len(re.findall(rb"/Type\s*/Page(?![A-Za-z])", c)) for c in chunks)


def mb(n: int) -> str:
    return f"{n / 1e6:.1f} MB".replace(".", ",")


def duration(seconds: float) -> str:
    m, s = divmod(round(seconds), 60)
    return f"{m} min {s:02d} s" if m else f"{s} s"


def iso_duration(seconds: float) -> str:
    m, s = divmod(round(seconds), 60)
    return f"PT{m}M{s:02d}S"


def pdf_meta(path: Path) -> str:
    pages = pdf_pages(path)
    return " · ".join(["PDF"] + ([f"{pages} páginas"] if pages else []) + [mb(path.stat().st_size)])


def find_pdf(pattern: str) -> Path | None:
    """O PDF de ``src/assets/guias/`` pelo padrão do nome (``*-guia-do-usuario.pdf``): o nome começa pelo do produto, que
    mudou de PerfilPoço para PerfilerIA, e a montagem não deve quebrar na troca. Vários: o mais recente."""
    found = sorted(GUIDES.glob(pattern), key=lambda p: p.stat().st_mtime)
    return found[-1] if found else None


def pdf_card(path: Path | None, href_name: str, titulo: str, texto: str, falta: str, icon_name: str) -> str:
    """Cartão de um PDF; sem o arquivo, um aviso com o selo XXX (nada de link para arquivo que não existe)."""
    if path is None or not path.is_file():
        return (f'<article class="card feature-card"><span class="icon-box">{icon(icon_name)}</span><h3>{html.escape(titulo)}</h3>'
                f'<p class="notice">{XXX} {html.escape(falta)}</p></article>')
    return (f'<article class="card feature-card"><span class="icon-box">{icon(icon_name)}</span>'
            f'<h3>{html.escape(titulo)}</h3><p class="video-meta">{pdf_meta(path)}</p><p>{texto}</p>'
            f'<div class="actions"><a class="btn btn-primary" href="{{{{AROOT}}}}assets/guias/{href_name}" download>'
            f'{icon("download")}Baixar o PDF</a></div></article>')


def transcript(md: str, description: str) -> str:
    """O ``.md`` do vídeo em HTML, sem o preâmbulo (título, descrição e duração, que o cartão já mostra). Cada bloco é
    escapado; ``## Seção`` vira ``<h4>`` (abaixo do ``<h3>`` do vídeo, sem salto de nível)."""
    out = []
    for block in (b.strip() for b in md.split("\n\n")):
        if not block or block.startswith(("# ", "Duração:")) or block == description:
            continue
        if block.startswith("## "):
            out.append(f"<h4>{html.escape(block[3:].strip())}</h4>")
        else:
            out.append(f"<p>{html.escape(' '.join(block.split()))}</p>")
    return "\n".join(out)


def video_card(v: dict, mp4_size: int, md: str, featured: bool) -> str:
    """Um vídeo: ``preload="none"`` (nada do vídeo baixa antes do clique), sem autoplay nem loop, legenda pt-BR ligada,
    pôster reduzido (``make_posters.py``) e a transcrição completa num ``<details>``, que funciona sem JS."""
    slug, title = v["slug"], html.escape(v["titulo"])
    base = "{{AROOT}}assets/videos/"
    mp4 = base + html.escape(v["arquivos"]["mp4"])
    return f"""<article class="card video-card{' video-featured' if featured else ''}" id="{slug}">
            <video controls preload="none" playsinline poster="{base}posters/{slug}.webp" width="1280" height="720"
                   aria-labelledby="{slug}-title">
              <source src="{mp4}" type="video/mp4" />
              <track kind="captions" srclang="pt-BR" label="Português" src="{base}{html.escape(v['arquivos']['vtt'])}" default />
              <p>Este navegador não toca o vídeo. <a href="{mp4}">Baixe o arquivo MP4</a>.</p>
            </video>
            <div class="video-body">
              <h3 id="{slug}-title">{title}</h3>
              <p>{html.escape(v['descricao'])}</p>
              <p class="video-meta">{duration(v['duracao_s'])} · {mb(mp4_size)} · <a href="{mp4}" download>Baixar o MP4</a></p>
              <div class="faq transcript">
                <details>
                  <summary>Transcrição completa</summary>
{transcript(md, v['descricao'])}
                </details>
              </div>
            </div>
          </article>"""


def video_jsonld(entries: list[dict]) -> str:
    """``VideoObject`` de cada vídeo da página (sem ``uploadDate``: o projeto não registra a data de publicação e a
    montagem não a inventa). Em JSON válido: a montagem confere."""
    graph = [{"@type": "VideoObject", "@id": f"{SITE_URL}guias/#{v['slug']}", "name": v["titulo"],
              "description": v["descricao"], "inLanguage": "pt-BR", "duration": iso_duration(v["duracao_s"]),
              "thumbnailUrl": f"{SITE_URL}assets/videos/posters/{v['slug']}.webp",
              "contentUrl": f"{SITE_URL}assets/videos/{v['arquivos']['mp4']}"} for v in entries]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)


def media() -> dict[str, str]:
    """Blocos da página ``guias/``: os PDFs e os cartões dos vídeos, na ordem de ``videos.json`` (a propaganda é o
    destaque). Confere aqui o que o navegador só descobriria tarde: arquivos faltando ou sobrando, ``.mp4`` grande demais,
    ``.vtt`` que não é WebVTT (ou sem nenhuma fala). Tolera a ausência de qualquer bloco (aviso com selo XXX)."""
    guide, leaflet = find_pdf("*-guia-do-usuario.pdf"), find_pdf("*-em-uma-pagina.pdf")
    out = {
        "PDF_GUIA": pdf_card(guide, guide.name if guide else "", "Guia do usuário em PDF",
                             "Do arquivo LAS à exportação, tela por tela, com capturas da interface (dados ilustrativos), os "
                             "limites de cada resultado, solução de problemas e glossário.",
                             "O guia do usuário ainda não foi gerado (site/guias/build_guias.py).", "book"),
        "PDF_FOLHETO": pdf_card(leaflet, leaflet.name if leaflet else "", "Folheto de uma página",
                                "Uma folha A4 para imprimir: o que o programa faz, o que não faz e como abrir.",
                                "O folheto ainda não foi gerado (site/guias/build_guias.py).", "file_check"),
        "PDF_TECNICO": pdf_card(TECH_PDF if TECH_PDF.is_file() else None, TECH_NAME, "Documento técnico em PDF",
                                "Modelos e equações, o gerador sintético, a validação por poço, os resultados lidos de "
                                "<code>results/</code> e os limites, com as referências.",
                                "O documento técnico ainda não foi gerado (docs/build_docs.py).", "flask"),
        "GUIDE_HREF": ("{{AROOT}}assets/guias/" + guide.name) if guide else "{{ROOT}}guia/",
        "LEAFLET_HREF": ("{{AROOT}}assets/guias/" + leaflet.name) if leaflet else "{{ROOT}}guias/",
        "N_VIDEOS": "0", "VIDEO_CARDS": "", "VIDEO_FEATURED": f'<p class="notice">{XXX} Vídeos em preparação.</p>',
        "VIDEO_JSONLD": "{}",
    }
    index = VIDEOS / "videos.json"
    entries = json.loads(index.read_text(encoding="utf-8")) if index.is_file() else []
    if not entries:
        return out
    listed = {f for v in entries for f in v["arquivos"].values()}
    present = {p.name for p in VIDEOS.iterdir() if p.is_file() and p.name != "videos.json"}  # posters/ é pasta
    check(listed == present, "videos.json e a pasta de vídeos têm os mesmos arquivos"
          + (f" — sem entrada {sorted(present - listed)}, sem arquivo {sorted(listed - present)}"
             if listed != present else ""))
    problems, featured, grid = [], [], []
    for v in entries:
        files = {k: v["arquivos"].get(k, "") for k in ("mp4", "vtt", "jpg", "md")}
        missing = [k for k, name in files.items() if not name or not (VIDEOS / name).is_file()]
        if missing:
            problems.append(f"{v['slug']} sem {missing}")
            continue
        size = (VIDEOS / files["mp4"]).stat().st_size
        if size > MAX_MP4:
            problems.append(f"{files['mp4']} tem {mb(size)} (máximo {mb(MAX_MP4)})")
        vtt = (VIDEOS / files["vtt"]).read_text(encoding="utf-8").lstrip("\ufeff")
        if not vtt.startswith("WEBVTT"):
            problems.append(f"{files['vtt']} não começa por WEBVTT")
        elif "-->" not in vtt:
            problems.append(f"{files['vtt']} não tem nenhuma fala (marca de tempo -->)")
        card = video_card(v, size, (VIDEOS / files["md"]).read_text(encoding="utf-8"), v.get("tipo") == "propaganda")
        (featured if v.get("tipo") == "propaganda" else grid).append(card)
    check(not problems, f"{len(entries)} vídeo(s): mp4 (até {mb(MAX_MP4)}), vtt (WEBVTT com falas), jpg e md presentes"
          + (f" — {problems}" if problems else ""))
    out.update({"N_VIDEOS": str(len(entries)), "VIDEO_FEATURED": "\n".join(featured), "VIDEO_CARDS": "\n".join(grid),
                "VIDEO_JSONLD": video_jsonld(entries)})
    return out


# ------------------------------------------------------------------ conferências
#: ``url(http...)``, ``url(//...)`` ou ``@import`` de endereço absoluto (``url(data:...)`` não casa)
REMOTE_URL = re.compile(r"""(?:url\(\s*|@import\s+)["']?(?:https?:)?//""", re.I)


class Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs, self.imgs, self.remote, self.jsonld, self._json = [], [], [], [], None
        self.posters: list[str] = []  # o navegador baixa o pôster ao abrir a página, mesmo com preload="none"
        self.inline_js: list[str] = []
        self._inline: list[str] | None = None

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}  # atributo sem valor (ex.: defer) vira ""
        # srcset puxa imagens: URL absoluta ou sem protocolo é terceiro (url() em style/<style> e nos .css: validate)
        if re.search(r"(^|,)\s*(https?:)?//", a.get("srcset", "")):
            self.remote.append(f"<{tag}> srcset")
        if tag == "a" and a.get("href"):
            self.refs.append(a["href"])
        if tag == "link" and a.get("href") and a.get("rel") not in ("canonical", "alternate"):
            self.refs.append(a["href"])
            if a["href"].startswith(("http", "//")):
                self.remote.append(a["href"])
        if tag == "img":
            self.imgs.append(a)
            if a.get("src"):
                self.refs.append(a["src"])
        if tag in ("script", "iframe", "source", "video", "audio", "track") and a.get("src"):
            self.refs.append(a["src"])
            if a["src"].startswith(("http", "//")):
                self.remote.append(a["src"])
        if tag == "video" and a.get("poster"):
            self.refs.append(a["poster"])
            if a["poster"].startswith(("http", "//")):
                self.remote.append(a["poster"])
            else:
                self.posters.append(a["poster"])
        if tag == "script" and a.get("type") == "application/ld+json":
            self._json = []
        elif tag == "script" and not a.get("src"):
            self._inline = []

    def handle_data(self, data):
        if self._json is not None:
            self._json.append(data)
        elif self._inline is not None:
            self._inline.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._json is not None:
            self.jsonld.append("".join(self._json))
            self._json = None
        elif tag == "script" and self._inline is not None:
            self.inline_js.append("".join(self._inline))
            self._inline = None


#: o produto não comprova (ainda) preço, autoria nem provedor: essas chaves não podem aparecer no JSON-LD
JSONLD_PROIBIDAS = {"offers", "price", "priceCurrency", "author", "provider", "publisher", "creator", "sameAs"}
#: o que um script do site não pode fazer: rede, cookie (o site é estático, sem rastreio)
JS_PROIBIDO = re.compile(r"\bfetch\s*\(|XMLHttpRequest|sendBeacon|WebSocket|document\.cookie|navigator\.geolocation|\bimport\s*\(|https?://",
                         re.I)


def _chaves(obj) -> set[str]:
    if isinstance(obj, dict):
        return set(obj) | {k for v in obj.values() for k in _chaves(v)}
    if isinstance(obj, list):
        return {k for v in obj for k in _chaves(v)}
    return set()


def css_hardcoded_colors() -> list[str]:
    """Cores escritas à mão no CSS fora dos dois blocos de variáveis do topo (``:root`` e ``:root[data-theme="light"]``):
    trocar a paleta inteira tem de ser editar só esses blocos."""
    css = (SRC / "styles.css").read_text(encoding="utf-8")
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)  # comentários podem citar cores
    css = re.sub(r"(?:^|\n):root(?:\[data-theme=\"light\"\])?\s*\{.*?\n\}", "", css, count=2, flags=re.S)
    return sorted(set(re.findall(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)", css)))


def validate(pages: dict[str, str]) -> None:
    ids = {rel: set(re.findall(r'\sid="([^"]+)"', text)) for rel, text in pages.items()}
    n_ok = 0
    for rel, text in pages.items():
        s = Scan()
        s.feed(text)
        here = (OUT / rel).parent
        broken = []
        for ref in s.refs:
            if not ref or ref.startswith(("http://", "https://", "mailto:", "tel:")):
                continue
            path, _, frag = ref.partition("#")
            path = path.split("?")[0]
            if not path:
                if frag and frag not in ids[rel]:
                    broken.append(ref)
                continue
            target = (here / path).resolve()
            if target.is_dir():
                target = target / "index.html"
            if not target.is_relative_to(OUT.resolve()) or not target.exists():  # sair de _site/ é link quebrado
                broken.append(ref)
            elif frag:
                key = str(target.relative_to(OUT.resolve()))
                if key in ids and frag not in ids[key]:
                    broken.append(ref)
        ok1 = check(not broken, f"{rel}: links locais resolvem" + (f" — quebrados {broken}" if broken else ""),
                    quiet=True)
        bad = []
        size = len(text.encode())
        for im in s.imgs:
            src = im.get("src", "")
            if not src:
                continue  # a imagem da ampliação (lightbox) recebe o src pelo site.js
            if src.startswith(("http", "//")):
                bad.append(f"{src} (remota)")
                continue
            f = (here / src.split("?")[0]).resolve()
            if not f.exists():
                continue  # já contado como link quebrado
            if im.get("loading") != "lazy":
                size += f.stat().st_size
            if "alt" not in im:
                bad.append(f"{src} sem alt")
            if "width" not in im or "height" not in im:
                bad.append(f"{src} sem width/height")
                continue
            if f.suffix.lower() == ".svg":
                continue  # vetor: não há tamanho em pixels para conferir
            with Image.open(f) as pic:
                if (int(im["width"]), int(im["height"])) != pic.size:
                    bad.append(f"{src} tem {pic.size}, os atributos dizem {im['width']}×{im['height']}")
        for poster in s.posters:  # sem conferir width/height: o <video> diz 1280×720 e o pôster reduzido tem 640×360
            f = (here / poster.split("?")[0]).resolve()
            if f.exists():  # o ausente já é link quebrado
                size += f.stat().st_size
        ok2 = check(not bad, f"{rel}: imagens com tamanho real e alt" + (f" — {bad}" if bad else ""), quiet=True)
        s.remote += [m.group(0) for m in REMOTE_URL.finditer(text)]  # url() em style="" e em <style>
        ok3 = check(not s.remote, f"{rel}: nenhum recurso de terceiros {s.remote}", quiet=True)
        ok4 = True
        for block in s.jsonld:
            try:
                dados = json.loads(block)
            except json.JSONDecodeError:
                ok4 = check(False, f"{rel}: JSON-LD é JSON válido")
                continue
            ruins = _chaves(dados) & JSONLD_PROIBIDAS
            if ruins:
                ok4 = check(False, f"{rel}: JSON-LD com chave não comprovada pelo produto {sorted(ruins)}")
        ruim_js = [c for c in s.inline_js if JS_PROIBIDO.search(c)]
        if ruim_js:
            ok4 = check(False, f"{rel}: script embutido com rede ou cookie")
        if rel == "index.html":  # SoftwareApplication e FAQPage, com as perguntas iguais às visíveis
            tipos = {n.get("@type"): n for n in json.loads(s.jsonld[0])["@graph"]} if s.jsonld else {}
            ok4 &= check({"SoftwareApplication", "FAQPage"} <= set(tipos), f"{rel}: JSON-LD tem SoftwareApplication e FAQPage")
            if "FAQPage" in tipos:
                q_ld = [q["name"] for q in tipos["FAQPage"]["mainEntity"]]
                q_html = [html.unescape(x) for x in re.findall(r"<summary>(.*?)</summary>", text)]
                ok4 &= check(q_ld == q_html, f"{rel}: perguntas do JSON-LD iguais às visíveis")
        for asset in ("styles.css", "site.js"):
            if asset in text:
                size += (OUT / asset).stat().st_size
        ok5 = check(size <= PAGE_BUDGET, f"{rel}: {size / 1000:.0f} kB dentro do orçamento de "
                    f"{PAGE_BUDGET // 1000} kB", quiet=True)
        n_ok += all((ok1, ok2, ok3, ok4, ok5))
    check(n_ok == len(pages), f"{n_ok} de {len(pages)} páginas: links, imagens, terceiros, JSON-LD e tamanho")
    css_remote = [f"{f.relative_to(OUT)}: {m.group(0)}" for f in sorted(OUT.rglob("*.css"))
                  for m in REMOTE_URL.finditer(f.read_text(encoding="utf-8"))]
    check(not css_remote, f"nenhum recurso de terceiros nos .css {css_remote}", quiet=not css_remote)
    js_files = sorted(OUT.rglob("*.js"))
    js_bad = [f"{f.relative_to(OUT)}: {m.group(0)}" for f in js_files for m in JS_PROIBIDO.finditer(f.read_text(encoding="utf-8"))]
    check(not js_bad, f"{len(js_files)} arquivo(s) .js sem rede nem cookie {js_bad}", quiet=not js_bad)
    cores = css_hardcoded_colors()
    check(not cores, f"CSS sem cor escrita à mão fora dos blocos de variáveis {cores}", quiet=not cores)
    preco = [rel for rel, t in pages.items() if "R$" in t]
    check(not preco, f"sem preço (R$) em nenhuma página {preco}", quiet=not preco)


#: sempre ligadas (não dependem de arquivo fora do git): e-mail, CPF e CNPJ nunca entram no site público, salvo o
#: contato configurado em ``site.toml``
PADROES_FIXOS = {"e-mail": r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "CPF": r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b",
                 "CNPJ": r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b"}


def confidentiality(pages: dict[str, str]) -> None:
    """Nada da lista de confidencialidade (nomes de terceiros e de outros produtos, por exemplo) entra no site público.
    A lista fica fora do git (``site/.gitignore``): sem o arquivo essa parte é PULADA, e o resumo diz isso, em vez de
    aparecer como aprovada. Varre o HTML inteiro, com os valores de todos os atributos e o JSON-LD. Os padrões fixos
    (e-mail, CPF, CNPJ) rodam sempre."""
    # e-mails do contato configurado (do responsável e do laboratório) podem aparecer; qualquer outro, não
    contatos = [c for c in (CONTACT_URL.removeprefix("mailto:"), CONTACT_LAB_EMAIL) if c]
    fixos = re.compile("|".join(f"(?P<{k.replace('-', '_')}>{p})" for k, p in PADROES_FIXOS.items()), re.I)
    hits = []
    for rel, text in pages.items():
        plano = html.unescape(text)
        # confere cada e-mail achado inteiro (um "x.ribeirojr@unb.br" não pode passar por conter o contato permitido)
        for m in fixos.finditer(plano):
            if m.group(0).lower() not in {c.lower() for c in contatos}:
                hits.append(f"{rel}: {m.group(0)}")
    check(not hits, "e-mail, CPF e CNPJ ausentes do HTML" + (f" — {hits}" if hits else ""))
    banned = ROOT / "scripts" / "banned.txt"
    pats = [ln.strip() for ln in banned.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.startswith("#")] if banned.exists() else []
    if not pats:
        msg = "lista de confidencialidade: scripts/banned.txt ausente ou vazio, conferência não feita"
        print("  SKIP  " + msg)
        skipped.append(msg)
        return
    rx = re.compile("|".join(f"(?:{p})" for p in pats), re.I)
    hits = [f"{rel}: {m.group(0)}" for rel, text in pages.items() if (m := rx.search(html.unescape(text)))]
    check(not hits, f"lista de confidencialidade: {len(pats)} padrões, nenhuma página casa"
          + (f" — {hits}" if hits else ""))


#: nomes que não podem sobrar de onde o gerador veio (outro produto e empresa do laboratório) nem de marca de terceiros
#: (escrito em pedaços para o próprio arquivo não conter os nomes: a conferência da publicação varre este arquivo também)
OUTROS_PRODUTOS = re.compile("evi" "dentia|ino" "vacta|laribeiro" "jr|petro" "bras", re.I)
#: nome antigo do produto: só vale AVISO, porque PDFs, vídeos e capturas ainda levam o nome até serem regerados
NOME_ANTIGO = re.compile(r"PerfilPo[çc]o")


def nomes_no_site() -> None:
    """Varre os arquivos de TEXTO de ``_site`` (html, css, js, xml, txt, json, svg, vtt): nenhum nome de outro produto
    (falha); o nome antigo do produto vira aviso com a contagem (os PDFs, vídeos e capturas são regerados à parte)."""
    exts = {".html", ".css", ".js", ".xml", ".txt", ".json", ".svg", ".vtt", ".md"}
    outros, antigos = [], {}
    for f in sorted(OUT.rglob("*")):
        if f.is_file() and f.suffix in exts:
            t = f.read_text(encoding="utf-8", errors="ignore")
            if OUTROS_PRODUTOS.search(t):
                outros.append(str(f.relative_to(OUT)))
            if n := len(NOME_ANTIGO.findall(t)):
                antigos[str(f.relative_to(OUT))] = n
    check(not outros, "nenhum nome de outro produto ou empresa nos arquivos de texto" + (f" — {outros}" if outros else ""))
    if antigos:
        print(f"  AVISO nome antigo \"PerfilPoço\" em {len(antigos)} arquivo(s) ({sum(antigos.values())} ocorrências): "
              + ", ".join(f"{k} ({v})" for k, v in list(antigos.items())[:8]) + (" ..." if len(antigos) > 8 else ""))


# ------------------------------------------------------------------ montagem
def render(tpl: str, dst: str, title: str, desc: str, extra: dict) -> str:
    """Preenche um modelo duas vezes (os blocos de mídia trazem ``{{AROOT}}``) e grava o tamanho real das imagens."""
    v = {**values(dst, title, desc), **extra}
    text = fill(fill((SRC / tpl).read_text(encoding="utf-8"), v), v)
    return size_images(text, (OUT / dst).parent)


def build() -> int:
    failures.clear()
    skipped.clear()
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    for item in SRC.iterdir():  # arquivos estáticos; os modelos (.html) e os trechos (_partials) não são copiados
        if item.name.startswith("_") or item.suffix == ".html":
            continue
        (shutil.copytree if item.is_dir() else shutil.copy2)(item, OUT / item.name)
    shutil.copy2(ROOT / "LICENSE-MDraft.txt", OUT / "assets" / "LICENSE-MDraft.txt")
    (OUT / "assets" / "guias").mkdir(parents=True, exist_ok=True)
    if TECH_PDF.is_file():  # fonte única em docs/pdf/: o site publica uma cópia
        shutil.copy2(TECH_PDF, OUT / "assets" / "guias" / TECH_NAME)
    caps = guia_online.paginas(VERSION, OUT / "guia" / "img")  # capítulos do guia (mesma fonte do PDF) + capturas em WebP
    extra = {**media(), **resultados.valores(), "N_CAPITULOS": str(len(caps)),
             "CHAP_LISTA_HOME": guia_online.lista_capitulos(caps, "{{ROOT}}guia/")}
    pages: dict[str, str] = {}
    for tpl, dst, title, desc in PAGES:
        pages[dst] = render(tpl, dst, title, desc, extra)
    gtitle, gdesc = ("Guia do usuário do PerfilerIA, online",
                     "Do arquivo LAS à exportação: instalar, carregar um poço, conferir curvas, interpretar, prever a "
                     "onda S, exportar e os limites de cada resultado.")
    pages["guia/index.html"] = render("guia-indice.html", "guia/index.html", gtitle, gdesc,
                                      {**extra, "CHAP_LISTA": guia_online.lista_capitulos(caps, "")})
    for c in caps:
        dst = f"guia/{c['slug']}/index.html"
        ctitle = f"{c['titulo']} · Guia do usuário do PerfilerIA"
        cv = {"CHAP_TITLE": html.escape(c["titulo"]), "CHAP_LEAD": html.escape(c["lead"]), "CHAP_BODY": c["corpo"],
              "CHAP_NAV": guia_online.navegacao(c), "CHAP_N": str(caps.index(c) + 1)}
        pages[dst] = render("guia-capitulo.html", dst, ctitle, c["lead"], {**extra, **cv})
    # 404: servida em qualquer profundidade, então caminhos absolutos sob a base
    r = f"{BASE}/"
    v404 = values("404.html", "Página não encontrada · PerfilerIA", "Esta página não existe.")
    # sem canonical (não é uma página a indexar) e com noindex; og:url aponta para o início
    v404.update(ROOT=r, AROOT=r, ROBOTS="noindex", CANONICAL=SITE_URL, CANONICAL_LINK="")
    tpl404 = (SRC / "404.html").read_text(encoding="utf-8")
    pages["404.html"] = fill(fill(tpl404, v404), v404)
    # os caminhos absolutos da 404 não resolvem em disco: a conferência usa uma cópia com caminhos relativos (não gravada)
    v404_rel = {**v404, "ROOT": "./", "AROOT": "./"}
    check_404 = size_images(fill(fill(tpl404, v404_rel), v404_rel), OUT)
    for dst, text in pages.items():
        (OUT / dst).parent.mkdir(parents=True, exist_ok=True)
        (OUT / dst).write_text(text, encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n")
    urls = [SITE_URL + d.removesuffix("index.html") for d in pages if d != "404.html"]
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{html.escape(u)}</loc></url>\n" for u in urls) + "</urlset>\n")
    print(f"{len(pages)} páginas montadas em {OUT.relative_to(REPO)}/ para {SITE_URL}")
    validate({**{k: v for k, v in pages.items() if k != "404.html"}, "404.html": check_404})
    confidentiality(pages)
    nomes_no_site()
    for dst, text in pages.items():  # só informa: o piloto sai com XXX de propósito
        n = text.count('class="xxx"')
        if n:
            print(f"  AVISO {dst}: {n} campo(s) XXX a preencher com dado real")
    if ".example" in ORIGIN:
        print(f"  AVISO origem provisória {ORIGIN} (canonical, sitemap e og:url): defina SITE_ORIGIN ou site.toml")
    if failures:
        print(f"\n{len(failures)} conferência(s) falharam")
        return 1
    print("\ntodas as conferências feitas passaram" + (f" ({len(skipped)} pulada(s): {'; '.join(skipped)})" if skipped else ""))
    return 0


def serve() -> None:
    import functools
    import http.server
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    print("Servindo _site/ em http://localhost:8000/ (Ctrl+C para)")
    http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--serve", action="store_true")
    args = ap.parse_args()
    code = build()
    if args.serve and code == 0:
        serve()
    sys.exit(code)
