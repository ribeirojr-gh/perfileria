# Experimento 01 — escada sintética (Sw, LOWO, 20 poços, seed 42)


## Rótulos: denso (100.0% das amostras com Sw de referência) — 185 s

| model           |   rmse_mediana |   rmse_p25 |   rmse_p75 |    mae |   violacao_fisica |     picp |     mpiw |   erro_netpay_m_mediana_abs |
|:----------------|---------------:|-----------:|-----------:|-------:|------------------:|---------:|---------:|----------------------------:|
| B0_classico     |         0.4199 |     0.3844 |     0.4762 | 0.3046 |            0.2413 | nan      | nan      |                        2    |
| B1a_TS_Rh       |         0.2856 |     0.2172 |     0.3347 | 0.1762 |            0.1431 | nan      | nan      |                        7.25 |
| B1b_inv_RhRv    |         0.0764 |     0.0652 |     0.0977 | 0.0453 |            0.0246 | nan      | nan      |                        0    |
| B2_ridge        |         0.14   |     0.1109 |     0.1858 | 0.0878 |            0      | nan      | nan      |                        3.5  |
| B3_lgbm         |         0.0449 |     0.0299 |     0.065  | 0.0224 |            0      | nan      | nan      |                        0    |
| B4a_B1a+residuo |         0.0306 |     0.0243 |     0.0377 | 0.0201 |            0      |   0.8415 |   0.0542 |                        0    |
| B4b_B1b+residuo |         0.0334 |     0.0253 |     0.0422 | 0.0227 |            0      |   0.8213 |   0.056  |                        0    |


Testes pareados por poço (Wilcoxon, RMSE):

- B4b_B1b+residuo vs B1b_inv_RhRv: mediana Δ=-0.0529 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 18/20 poços, Wilcoxon p=6.3e-05
- B4b_B1b+residuo vs B3_lgbm: mediana Δ=-0.0141 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 17/20 poços, Wilcoxon p=8.2e-05
- B4b_B1b+residuo vs B4a_B1a+residuo: mediana Δ=+0.0019 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 8/20 poços, Wilcoxon p=0.33
- B1a_TS_Rh vs B0_classico: mediana Δ=-0.1521 (negativo = B1a_TS_Rh melhor), B1a_TS_Rh vence em 17/20 poços, Wilcoxon p=4.8e-05
- B1b_inv_RhRv vs B1a_TS_Rh: mediana Δ=-0.1782 (negativo = B1b_inv_RhRv melhor), B1b_inv_RhRv vence em 20/20 poços, Wilcoxon p=1.9e-06

## Rótulos: testemunho (6.1% das amostras com Sw de referência) — 133 s

| model           |   rmse_mediana |   rmse_p25 |   rmse_p75 |    mae |   violacao_fisica |     picp |     mpiw |   erro_netpay_m_mediana_abs |
|:----------------|---------------:|-----------:|-----------:|-------:|------------------:|---------:|---------:|----------------------------:|
| B0_classico     |         0.4199 |     0.3844 |     0.4762 | 0.3046 |            0.2413 | nan      | nan      |                        2    |
| B1a_TS_Rh       |         0.2856 |     0.2172 |     0.3347 | 0.1762 |            0.1431 | nan      | nan      |                        7.25 |
| B1b_inv_RhRv    |         0.0764 |     0.0652 |     0.0977 | 0.0453 |            0.0246 | nan      | nan      |                        0    |
| B2_ridge        |         0.1299 |     0.1028 |     0.1818 | 0.0813 |            0      | nan      | nan      |                        3.75 |
| B3_lgbm         |         0.0815 |     0.0596 |     0.0944 | 0.0364 |            0      | nan      | nan      |                        0.75 |
| B4a_B1a+residuo |         0.0462 |     0.043  |     0.0636 | 0.031  |            0      |   0.8914 |   0.1212 |                        0.5  |
| B4b_B1b+residuo |         0.0451 |     0.0376 |     0.0584 | 0.0264 |            0      |   0.9099 |   0.137  |                        0.5  |


Testes pareados por poço (Wilcoxon, RMSE):

- B4b_B1b+residuo vs B1b_inv_RhRv: mediana Δ=-0.0326 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 18/20 poços, Wilcoxon p=0.00026
- B4b_B1b+residuo vs B3_lgbm: mediana Δ=-0.0261 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 20/20 poços, Wilcoxon p=1.9e-06
- B4b_B1b+residuo vs B4a_B1a+residuo: mediana Δ=-0.0025 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 14/20 poços, Wilcoxon p=0.048
- B1a_TS_Rh vs B0_classico: mediana Δ=-0.1521 (negativo = B1a_TS_Rh melhor), B1a_TS_Rh vence em 17/20 poços, Wilcoxon p=4.8e-05
- B1b_inv_RhRv vs B1a_TS_Rh: mediana Δ=-0.1782 (negativo = B1b_inv_RhRv melhor), B1b_inv_RhRv vence em 20/20 poços, Wilcoxon p=1.9e-06
