# Site do PerfilerIA

Site estático em pt-BR, gerado por `scripts/build_site.py` a partir de modelos em `src/`. Visual de "agência de IA":
tema escuro por padrão (verde muito escuro) com botão para o claro, ícones SVG embutidos, ampliação das telas e perguntas
frequentes sem dependência. Sem cookies, sem recurso externo, sem fonte externa, sem rastreador. O único JavaScript é o do
próprio site (`src/site.js`: tema, menu, ampliação) e um trecho no `<head>` que aplica o tema antes da pintura.

## Como montar e testar

```sh
.venv/bin/python site/scripts/build_site.py            # monta site/_site/ e roda todas as conferências
.venv/bin/python site/scripts/build_site.py --serve    # ... e serve em http://localhost:8000/
.venv/bin/python -m pytest -q tests/site               # testes (texto, números, contraste, Chrome em 375 e 1280 px)
.venv/bin/python site/scripts/make_brand.py            # favicon, apple-touch e og.png a partir de brand/logo.svg
.venv/bin/python site/scripts/pack_publish.py          # monta site/_publish/ (só local; nada é publicado por este script)
```

Nunca use `uv run` nem `uv sync` neste projeto. As dependências da montagem estão em `requirements.txt` (Pillow, pandas, scipy).
A montagem lê `results/*.csv`, `docs/pdf/guia-tecnico.pdf` e `site/guias/` (capítulos e capturas do guia online).

## O que a montagem confere

Falha se qualquer uma não passar: placeholders `{{...}}` sem preenchimento; links internos e âncoras; imagens (existência,
`alt`, tamanho real gravado em `width`/`height`); nenhuma requisição ou recurso de terceiros; JSON-LD válido, igual ao texto
das perguntas e sem chaves inventadas (preço, autor, provedor); orçamento de 450 kB por página (HTML, CSS, JS e imagens
carregadas de imediato); nenhuma cor fixa fora dos dois blocos de variáveis do CSS; JavaScript sem `fetch`, XHR, beacon,
cookie, geolocalização nem URL externa; ausência de "R$"; e-mail, CPF e CNPJ; lista de confidencialidade (`scripts/banned.txt`);
nenhum nome de outro produto ou empresa nos arquivos de texto. Avisa (sem falhar) onde o nome antigo "PerfilPoço" ainda aparece
em PDFs, vídeos e legendas.

## Paleta: um só lugar

Todas as cores vivem em dois blocos de variáveis no topo de `src/styles.css`: `:root` (escuro, o padrão) e
`:root[data-theme="light"]`. Para trocar a paleta, edite só esses blocos; a montagem falha se aparecer cor fixa no resto do CSS.
Papéis: `--bg`, `--fg`, `--card`, `--border`, `--muted` (superfícies e texto); `--primary` (preenchimento de botões e marcadores:
amarelo no escuro, verde no claro); `--accent` e `--accent-2` (destaque como TEXTO e fim do degradê dos títulos); `--tint*`,
`--alt`, `--panel` (camadas translúcidas); `--mesh-*`, `--blob`, `--glow-*` (brilhos do herói e das seções); `--xxx-*` (selo XXX).

| Token | Escuro | Claro |
|---|---|---|
| fundo `--bg` | `#03140B` | `#F4F9F6` |
| texto `--fg` | `#F2F8F4` | `#0E1F16` |
| primário `--primary` | amarelo `#FFC72C` | verde `#00843D` |
| destaque como texto `--accent` | amarelo `#FFC72C` | verde `#005A2B` |

Regra do amarelo: nunca é texto sobre fundo claro. `tests/site/test_contraste.py` lê os dois blocos, compõe as cores com
transparência sobre o fundo real e exige 4,5:1 nos pares de texto (3:1 no anel de foco); falha se o claro usar o amarelo como texto.

## Campos sem dado real (selo XXX)

Domínio, responsável e canal de contato ainda não existem. Em `site.toml` ficam vazios (`origin`, `[produto] owner`,
`contact_url`) e as páginas mostram o selo amarelo **XXX** no lugar. Não invente valor: preencha em `site.toml` (ou com as
variáveis `SITE_ORIGIN` e `SITE_BASE_PATH` na montagem) quando houver. A forma de distribuição do programa (instalador,
endereço do repositório) também está como XXX na seção "Instalar e abrir". A licença dos dados FORCE 2020 (CC BY 4.0 no
registro do Zenodo, NLOD 2.0 no texto do conjunto) também fica para confirmar.

## Estrutura

- `src/`: modelos de página (`index.html`, `como-funciona.html`, `resultados.html`, `guias.html`, `guia-indice.html`,
  `guia-capitulo.html`, `404.html`), trechos (`_partials/`), `styles.css`, `site.js`, imagens e mídia em `assets/`.
- `scripts/build_site.py`: gerador e conferências. `resultados.py`: números lidos de `results/*.csv`. `guia_online.py`: guia online.
- Números de resultado: lidos de `results/*.csv`, nunca digitados nas páginas (chaves `{{R_*}}`).
- O guia online vem dos mesmos capítulos do PDF (`site/guias/capitulos/`); `site/guias/RASTREIO.md` liga cada afirmação ao código e aos testes.
- PDFs são achados por padrão de nome (`*-guia-do-usuario.pdf`, `*-em-uma-pagina.pdf`), então trocar o nome do produto não quebra a montagem.
- `LICENSE-MDraft.txt`: licença MIT do trecho de ampliação e perguntas.

## Pendências

- Domínio, responsável e contato (XXX); forma de distribuição do programa (XXX).
- PDFs, vídeos, legendas e capturas foram regerados com o nome PerfilerIA (20/12/2026); a montagem avisa se o nome antigo voltar.
- Publicação: nada foi publicado. `scripts/pack_publish.py` monta a árvore local e confere; o repositório público e o GitHub Pages dependem do usuário.
