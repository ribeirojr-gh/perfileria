#!/usr/bin/env python3
"""Gera os pôsteres reduzidos dos vídeos do site: ``src/assets/videos/posters/<slug>.webp`` (640×360, WebP).

Por que: o ``<video poster>`` é baixado assim que a página abre (mesmo com ``preload="none"``), e os pôsteres
originais (``<slug>.jpg``, 1280×720, ~100 kB cada) estourariam o orçamento de 450 kB por página de
``build_site.py``. A versão reduzida tem ~20 a 30 kB e o mesmo enquadramento (16:9); o ``.jpg`` original continua sendo
a fonte. Os pôsteres ficam em ``src/`` (versionados) porque a montagem no GitHub Actions não roda este script.

Uso (na raiz do repositório), depois de trocar um vídeo ou o seu pôster:
    .venv/bin/python site/scripts/make_posters.py
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

VIDEOS = Path(__file__).resolve().parent.parent / "src" / "assets" / "videos"
SIZE = (640, 360)


def main() -> None:
    out = VIDEOS / "posters"
    out.mkdir(exist_ok=True)
    for v in json.loads((VIDEOS / "videos.json").read_text(encoding="utf-8")):
        dst = out / f"{v['slug']}.webp"
        with Image.open(VIDEOS / v["arquivos"]["jpg"]) as pic:
            pic.convert("RGB").resize(SIZE, Image.Resampling.LANCZOS).save(dst, "WEBP", quality=78, method=6)
        with Image.open(dst) as check:  # a montagem confere o arquivo pelo link; aqui, o tamanho de saída
            assert check.size == SIZE, (dst, check.size)
        print(f"{dst.relative_to(VIDEOS.parent.parent.parent)}  {dst.stat().st_size / 1000:.0f} kB")


if __name__ == "__main__":
    main()
