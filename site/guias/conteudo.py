"""Conteúdo do guia do usuário, UMA fonte para o PDF e para as páginas do site.

Os capítulos são fragmentos HTML em ``capitulos/NN-slug.html`` (cada um começa por um ``<h2>`` e um ``<p class="lead">``).
Aqui eles são lidos, as figuras ``{{FIG:nome|alt|legenda}}`` viram ``<figure>`` e as chaves ``{{R_*}}`` / ``{{V_*}}`` são
preenchidas com números LIDOS de ``results/`` (``site/scripts/resultados.py``) e de ``img/valores.json`` (medidos por
``capture.py`` na interface). Nenhum número de resultado é digitado nos capítulos. Quem usa:
``build_guias.py`` (PDF, imagens ``img/*.png``) e ``site/scripts/build_site.py`` (páginas ``guia/<slug>/``, imagens WebP).
As imagens saem aqui como ``src="@IMG/<nome>"``: cada montagem troca pelo caminho e pelo formato dela.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
IMG = AQUI / "img"
CAPITULOS = AQUI / "capitulos"
sys.path.insert(0, str(RAIZ / "site" / "scripts"))
import resultados  # noqa: E402  # pyright: ignore[reportMissingImports]  (caminho posto em sys.path acima)

FIG = re.compile(r"\{\{FIG:([\w-]+)\|([^|}]*)\|([^}]*)\}\}")
CHAVE = re.compile(r"\{\{([A-Z_0-9]+)\}\}")


def tabela_rw(rw: list[dict]) -> str:
    """Varredura de Rw no poço de demonstração (medida por capture.py, via API): net pay, Sw média e o aviso de Sw > 1."""
    def aviso(a: list[str]) -> str:
        m = re.search(r"(\d+)\s*%", " ".join(a))
        return f"sim, em {m.group(1)} % das amostras de reservatório" if m else "não"
    linhas = "".join(
        f"<tr><td>{resultados.br(x['rw'], 2)}</td><td>{resultados.br(x['net_pay_m'], 1)} m</td>"
        f"<td>{resultados.br(100 * x['avg_sw'], 1)} %</td><td>{aviso(x['avisos'])}</td></tr>" for x in rw)
    return ("<table><thead><tr><th>Rw (ohm·m)</th><th>Net pay</th><th>Sw média (no net pay)</th><th>Aviso de Sw &gt; 1</th></tr></thead>"
            f"<tbody>{linhas}</tbody></table>")


def valores_guia(versao: str, data: str) -> dict[str, str]:
    arq = IMG / "valores.json"
    if not arq.is_file():
        raise SystemExit("img/valores.json ausente: rode site/guias/capture.py (veja o docstring) antes de montar o guia")
    v = json.loads(arq.read_text(encoding="utf-8"))
    out = dict(resultados.valores())
    out.update({"VERSION": versao, "DATA": data, "V_RW_TABELA": tabela_rw(v["rw"]),
                "V_DTS_MEDIANA": v["dts"]["mediana"], "V_DTS_RMSE": v["dts"]["rmse"]})
    return out


def _figura(m: re.Match) -> str:
    nome, alt, legenda = m.groups()
    if not (IMG / f"{nome}.png").is_file():
        raise SystemExit(f"figura ausente: img/{nome}.png (rode capture.py)")
    return (f'<figure id="fig-{nome}"><img src="@IMG/{nome}" alt="{html.escape(alt.strip(), quote=True)}" />'
            f"<figcaption>{html.escape(legenda.strip())}</figcaption></figure>")


def texto(fragmento: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragmento)).split())


def carregar(versao: str, data: str) -> list[dict]:
    """Capítulos na ordem dos arquivos: ``{slug, titulo, lead, corpo}``. Chave sem valor ou figura sem arquivo = erro."""
    v = valores_guia(versao, data)
    caps = []
    for arq in sorted(CAPITULOS.glob("[0-9][0-9]-*.html")):
        corpo = FIG.sub(_figura, arq.read_text(encoding="utf-8"))
        faltam = sorted({k for k in CHAVE.findall(corpo) if k not in v})
        if faltam:
            raise SystemExit(f"{arq.name}: chaves sem valor {faltam}")
        corpo = CHAVE.sub(lambda m: v[m.group(1)], corpo)
        h2 = re.search(r"<h2[^>]*>(.*?)</h2>", corpo, re.S)
        lead = re.search(r'<p class="lead">(.*?)</p>', corpo, re.S)
        assert h2, f"{arq.name}: sem <h2>"
        caps.append({"slug": arq.stem.split("-", 1)[1], "titulo": texto(h2.group(1)),
                     "lead": texto(lead.group(1)) if lead else "", "corpo": corpo})
    if not caps:
        raise SystemExit("nenhum capítulo em capitulos/")
    return caps
