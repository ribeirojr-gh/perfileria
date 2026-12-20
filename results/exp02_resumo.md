# Experimento 02 — FORCE 2020, síntese de DTS (LOWO, 46 poços com DTS, 296 813 amostras)

VS em km/s; mediana entre poços.

| model             |   rmse |    mae |     r2 |
|:------------------|-------:|-------:|-------:|
| A0_castagna       | 0.1576 | 0.1179 | 0.7316 |
| A1_ridge          | 0.1486 | 0.1127 | 0.7957 |
| A2_lgbm           | 0.114  | 0.0868 | 0.8757 |
| A3_fisica+residuo | 0.1125 | 0.0872 | 0.8838 |

Dados: zip oficial do Zenodo 4351156 (MD5 da0d72d5783a780ac71779453d9fbfbf), 118 LAS; 46 poços passam o filtro (DTS válido, >200 amostras).
Testes pareados (Wilcoxon por poço): A2 vs A0 p=2.8e-14 (46/46); A3 vs A0 p=2e-13 (45/46); **A3 vs A2: Δ≈0, A3 vence 23/46, p=0.7 — a física+resíduo não supera o LightGBM puro neste problema.**
