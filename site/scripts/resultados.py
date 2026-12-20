"""Números do site e do documento técnico, LIDOS de ``results/*.csv`` na montagem (nada é digitado nas páginas).

Por quê: o ``docs/modelos_e_equacoes.md`` tem uma seção 10 anterior à correção do teto de Sw=1 no intervalo conformal
(cobertura 0,77); o ``results/exp02_resumo.md`` é escrito à mão. Aqui os valores saem direto dos CSV por poço, de modo
que site, PDF e testes concordam com os arquivos de resultado e com o ``REPORT.md``.

Escopo dos números (repetido onde forem exibidos): exp02 = FORCE 2020, Mar do Norte norueguês, 46 poços com DTS;
exp01 e exp04 = campo SINTÉTICO de 20 poços, seed 42; exp03 = o mesmo campo gerado com 5 seeds (42 a 46), 20 poços por
seed; validação leave-one-well-out (LOWO) em todos.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from scipy.stats import wilcoxon

RAIZ = Path(__file__).resolve().parents[2]
RESULTS = RAIZ / "results"

#: nomes legíveis dos modelos (como em docs/modelos_e_equacoes.md)
NOMES_A = {"A0_castagna": "A0 Castagna (física)", "A1_ridge": "A1 Ridge", "A2_lgbm": "A2 LightGBM",
           "A3_fisica+residuo": "A3 física + resíduo"}
NOMES_B = {"B0_classico": "B0 Archie clássico", "B1a_TS_Rh": "B1a Thomas–Stieber + Rh",
           "B1b_inv_RhRv": "B1b inversão Rh/Rv", "B2_ridge": "B2 Ridge", "B3_lgbm": "B3 LightGBM",
           "B4a_B1a+residuo": "B4a B1a + resíduo", "B4b_B1b+residuo": "B4b B1b + resíduo"}


def br(x: float, nd: int = 3) -> str:
    """Número no padrão brasileiro (vírgula decimal)."""
    return f"{x:.{nd}f}".replace(".", ",")


def milhar(n: int) -> str:
    """296813 -> '296 813' (espaço fino não separável, para não quebrar na linha)."""
    return f"{n:,}".replace(",", "\u202f")


def p_txt(p: float) -> str:
    return "< 0,001" if p < 1e-3 else br(p, 2)


def exp02(results: Path = RESULTS) -> dict:
    """DTS (VS, km/s) no FORCE 2020: mediana entre poços de RMSE, MAE e R², vitórias pareadas e Wilcoxon."""
    d = pd.read_csv(results / "exp02_por_poco.csv")
    rmse = d.pivot(index="well", columns="model", values="rmse")
    med = d.groupby("model")[["rmse", "mae", "r2"]].median()
    n_amostras = int(d[d.model == "A0_castagna"]["n"].sum())

    def par(a: str, b: str) -> dict:
        """a contra b: em quantos poços ``a`` tem RMSE menor e o p do Wilcoxon pareado (unidade = poço)."""
        x, y = rmse[a], rmse[b]
        return {"vence": int((x < y).sum()), "n": int(len(x)), "p": float(wilcoxon(x, y).pvalue),
                "delta_mediano": float((x - y).median())}

    return {"n_pocos": int(len(rmse)), "n_amostras": n_amostras, "mediana": med, "A2_vs_A0": par("A2_lgbm", "A0_castagna"),
            "A3_vs_A0": par("A3_fisica+residuo", "A0_castagna"), "A3_vs_A2": par("A3_fisica+residuo", "A2_lgbm")}


def exp02_embarcado(results: Path = RESULTS) -> dict:
    """Modelo DTS embarcado (5 curvas, LOWO) contra A0 e A2 do exp02, pareado por poço (mesmos 46 poços).

    ``exp02_dts_embarcado_por_poco.csv`` vem de ``scripts/treinar_modelo_dts.py``. Aqui só se lê: mediana do RMSE, em quantos
    poços o embarcado tem RMSE menor que A0 e que A2, e a diferença mediana (embarcado menos A2, positivo = embarcado pior).
    """
    emb = pd.read_csv(results / "exp02_dts_embarcado_por_poco.csv").set_index("well")["rmse_km_s"]
    rmse = pd.read_csv(results / "exp02_por_poco.csv").pivot(index="well", columns="model", values="rmse").loc[emb.index]
    return {"rmse": float(emb.median()), "n": int(len(emb)), "vence_a0": int((emb < rmse["A0_castagna"]).sum()),
            "vence_a2": int((emb < rmse["A2_lgbm"]).sum()), "dif_a2": float((emb - rmse["A2_lgbm"]).median())}


def exp01(results: Path = RESULTS) -> dict:
    """Escada B0–B4b em Sw sintético: RMSE mediano entre poços e taxa de violação física, rótulos densos e testemunho."""
    out = {}
    for rot in ("denso", "testemunho"):
        out[rot] = pd.read_csv(results / f"exp01_resumo_{rot}.csv").set_index("model")
    return out


def exp03(results: Path = RESULTS) -> pd.DataFrame:
    """Cobertura P10–P90 (meta 0,80), por (rótulos, variante), ENTRE SEEDS.

    Método (o mesmo do ``REPORT.md`` e de ``exp03_conformal_resumo.md``): primeiro a PICP e a MPIW médias de cada seed
    (20 poços, LOWO); depois média e desvio-padrão (ddof = 1) desses valores. O desvio é entre campos sintéticos
    (seeds), não entre poços. Colunas: picp_media, picp_dp, picp_min, picp_max, mpiw_media, mpiw_dp, n_seeds.
    """
    d = pd.read_csv(results / "exp03_conformal_por_poco.csv")
    por_seed = d.groupby(["rotulos", "model", "seed"])[["picp", "mpiw"]].mean()
    g = por_seed.groupby(["rotulos", "model"])
    out = pd.DataFrame({"picp_media": g["picp"].mean(), "picp_dp": g["picp"].std(ddof=1), "picp_min": g["picp"].min(),
                        "picp_max": g["picp"].max(), "mpiw_media": g["mpiw"].mean(), "mpiw_dp": g["mpiw"].std(ddof=1),
                        "n_seeds": g["picp"].count()})
    return out


def exp04(results: Path = RESULTS) -> dict:
    """Robustez a outro modelo de mistura: RMSE mediano de Sw por gamma e vitórias de B4b."""
    d = pd.read_csv(results / "exp04_robustez_por_poco.csv")
    med = d.groupby(["gamma", "model"])["rmse"].median().unstack()
    wins = {}
    for g, sub in d.groupby("gamma"):
        r = sub.pivot(index="well", columns="model", values="rmse")
        wins[float(g)] = {"b4b_vs_b1b": int((r["B4b_B1b+residuo"] < r["B1b_inv_RhRv"]).sum()),
                          "b4b_vs_b3": int((r["B4b_B1b+residuo"] < r["B3_lgbm"]).sum()),
                          "b3_vs_b1b": int((r["B3_lgbm"] < r["B1b_inv_RhRv"]).sum()), "n": int(len(r))}
    return {"mediana": med, "vitorias": wins}


def tudo(results: Path = RESULTS) -> dict:
    return {"exp01": exp01(results), "exp02": exp02(results), "exp03": exp03(results), "exp04": exp04(results)}


# ---------------------------------------------------------------- HTML das tabelas (usadas pelo site e pelo PDF)
def tabela_exp02(r: dict) -> str:
    m = r["mediana"]
    linhas = "".join(
        f"<tr><td>{nome}</td><td>{br(m.loc[k, 'rmse'])}</td><td>{br(m.loc[k, 'mae'])}</td><td>{br(m.loc[k, 'r2'])}</td></tr>"
        for k, nome in NOMES_A.items())
    return ('<div class="tabela"><table><caption>Previsão de DTS (VS, km/s): mediana entre os '
            f'{r["n_pocos"]} poços</caption><thead><tr><th scope="col">Modelo</th><th scope="col">RMSE</th>'
            f'<th scope="col">MAE</th><th scope="col">R²</th></tr></thead><tbody>{linhas}</tbody></table></div>')


def tabela_exp01(r: dict) -> str:
    d, t = r["denso"], r["testemunho"]
    linhas = "".join(
        f"<tr><td>{nome}</td><td>{br(d.loc[k, 'rmse_mediana'])}</td><td>{br(t.loc[k, 'rmse_mediana'])}</td>"
        f"<td>{br(100 * d.loc[k, 'violacao_fisica'], 1)} %</td></tr>" for k, nome in NOMES_B.items())
    return ('<div class="tabela"><table><caption>Saturação de água (Sw), campo sintético de 20 poços: RMSE '
            'mediano entre poços</caption><thead><tr><th scope="col">Modelo</th><th scope="col">Rótulos densos</th>'
            '<th scope="col">Rótulos de testemunho (6 %)</th><th scope="col">Violação física</th></tr></thead>'
            f"<tbody>{linhas}</tbody></table></div>")


def pm(x: float, dp: float, nd: int = 3) -> str:
    """'média ± desvio' no padrão brasileiro."""
    return f"{br(x, nd)} ± {br(dp, nd)}"


def tabela_exp03(r: pd.DataFrame) -> str:
    nomes = {"v01": "Por poço (padrão)", "v01_res": "Por poço, só reservatório",
             "pooled": "Agrupado", "pooled_res": "Agrupado, só reservatório"}
    n = int(r["n_seeds"].iloc[0])

    def cel(rot: str, v: str, col: str) -> str:
        return pm(r.loc[(rot, v), f"{col}_media"], r.loc[(rot, v), f"{col}_dp"])

    linhas = "".join(
        f"<tr><td>{nomes[v]}</td><td>{cel('denso', v, 'picp')}</td><td>{cel('denso', v, 'mpiw')}</td>"
        f"<td>{cel('testemunho', v, 'picp')}</td><td>{cel('testemunho', v, 'mpiw')}</td></tr>" for v in nomes)
    return ('<div class="tabela"><table><caption>Intervalo P10–P90 (meta de cobertura 0,80): média ± desvio-padrão '
            f'entre {n} seeds (42 a 46), 20 poços sintéticos por seed</caption><thead><tr><th scope="col">Calibração</th>'
            '<th scope="col">PICP (denso)</th><th scope="col">Largura (denso)</th><th scope="col">PICP (testemunho)</th>'
            f'<th scope="col">Largura (testemunho)</th></tr></thead><tbody>{linhas}</tbody></table></div>')


def tabela_exp04(r: dict) -> str:
    m = r["mediana"]
    linhas = "".join(
        f"<tr><td>{br(g, 1)}</td><td>{br(m.loc[g, 'B1b_inv_RhRv'])}</td><td>{br(m.loc[g, 'B3_lgbm'])}</td>"
        f"<td>{br(m.loc[g, 'B4b_B1b+residuo'])}</td></tr>" for g in sorted(m.index, reverse=True))
    return ('<div class="tabela"><table><caption>Robustez a outro modelo de mistura (RMSE mediano de Sw, 20 poços '
            'sintéticos; gamma = 1 é o modelo da própria inversão)</caption><thead><tr><th scope="col">gamma</th>'
            '<th scope="col">B1b inversão</th><th scope="col">B3 LightGBM</th><th scope="col">B4b física + resíduo</th>'
            f"</tr></thead><tbody>{linhas}</tbody></table></div>")


def valores(results: Path = RESULTS) -> dict[str, str]:
    """Chaves ``{{R_*}}`` dos modelos de página: tabelas e os números citados no texto."""
    r = tudo(results)
    e2, e1, e3, e4 = r["exp02"], r["exp01"], r["exp03"], r["exp04"]
    m = e2["mediana"]
    emb = exp02_embarcado(results)
    return {
        "R_EMB_RMSE": br(emb["rmse"]), "R_EMB_A0_VENCE": f"{emb['vence_a0']} de {emb['n']}",
        "R_EMB_A2_VENCE": f"{emb['vence_a2']} de {emb['n']}", "R_EMB_A2_DIFF": br(emb["dif_a2"]),
        "R_TABELA_EXP02": tabela_exp02(e2), "R_TABELA_EXP01": tabela_exp01(e1), "R_TABELA_EXP03": tabela_exp03(e3),
        "R_TABELA_EXP04": tabela_exp04(e4),
        "R_N_POCOS": str(e2["n_pocos"]), "R_N_AMOSTRAS": milhar(e2["n_amostras"]),
        "R_A0_RMSE": br(m.loc["A0_castagna", "rmse"]), "R_A1_RMSE": br(m.loc["A1_ridge", "rmse"]),
        "R_A2_RMSE": br(m.loc["A2_lgbm", "rmse"]), "R_A3_RMSE": br(m.loc["A3_fisica+residuo", "rmse"]),
        "R_A2_A0_VENCE": f"{e2['A2_vs_A0']['vence']} de {e2['A2_vs_A0']['n']}",
        "R_A3_A0_VENCE": f"{e2['A3_vs_A0']['vence']} de {e2['A3_vs_A0']['n']}",
        "R_A3_A2_VENCE": f"{e2['A3_vs_A2']['vence']} de {e2['A3_vs_A2']['n']}",
        "R_A3_A2_P": p_txt(e2["A3_vs_A2"]["p"]), "R_A2_A0_P": p_txt(e2["A2_vs_A0"]["p"]),
        "R_B0_DENSO": br(e1["denso"].loc["B0_classico", "rmse_mediana"]),
        "R_B1B_DENSO": br(e1["denso"].loc["B1b_inv_RhRv", "rmse_mediana"]),
        "R_B3_DENSO": br(e1["denso"].loc["B3_lgbm", "rmse_mediana"]),
        "R_B4B_DENSO": br(e1["denso"].loc["B4b_B1b+residuo", "rmse_mediana"]),
        "R_B3_TEST": br(e1["testemunho"].loc["B3_lgbm", "rmse_mediana"]),
        "R_B4B_TEST": br(e1["testemunho"].loc["B4b_B1b+residuo", "rmse_mediana"]),
        "R_PICP_DENSO": pm(e3.loc[("denso", "v01"), "picp_media"], e3.loc[("denso", "v01"), "picp_dp"]),
        "R_PICP_TEST": pm(e3.loc[("testemunho", "v01"), "picp_media"], e3.loc[("testemunho", "v01"), "picp_dp"]),
        "R_N_SEEDS": str(int(e3["n_seeds"].iloc[0])),
        "R_PICP_TEST_MIN": br(e3.loc[("testemunho", "v01"), "picp_min"]),
        "R_PICP_TEST_MAX": br(e3.loc[("testemunho", "v01"), "picp_max"]),
        "R_B1B_G04": br(e4["mediana"].loc[0.4, "B1b_inv_RhRv"]), "R_B4B_G04": br(e4["mediana"].loc[0.4, "B4b_B1b+residuo"]),
        "R_B3_VENCE_B1B_G1": f"{e4['vitorias'][1.0]['b3_vs_b1b']} de {e4['vitorias'][1.0]['n']}",
    }


if __name__ == "__main__":  # conferência rápida: python site/scripts/resultados.py
    v = valores()
    for k, x in v.items():
        if not k.startswith("R_TABELA"):
            print(f"{k:20} {x}")
