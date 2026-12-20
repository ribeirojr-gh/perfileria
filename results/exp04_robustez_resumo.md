# Experimento 04 — robustez a outro modelo de mistura Rh/Rv (RMSE de Sw, LOWO)

|   gamma |   B0_classico |   B1b_inv_RhRv |   B3_lgbm |   B4b_B1b+residuo |
|--------:|--------------:|---------------:|----------:|------------------:|
|     0.4 |        0.3516 |         0.1181 |    0.0519 |            0.0336 |
|     0.6 |        0.3776 |         0.0887 |    0.0496 |            0.0339 |
|     0.8 |        0.3993 |         0.0761 |    0.0471 |            0.0327 |
|     1   |        0.4199 |         0.0764 |    0.0449 |            0.0334 |


Testes pareados por poço (Wilcoxon, RMSE):

- gamma=0.4: B4b_B1b+residuo vs B1b_inv_RhRv: mediana Δ=-0.0756 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 20/20 poços, Wilcoxon p=1.9e-06
- gamma=0.4: B4b_B1b+residuo vs B3_lgbm: mediana Δ=-0.0162 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 19/20 poços, Wilcoxon p=8.2e-05
- gamma=0.4: B1b_inv_RhRv vs B3_lgbm: mediana Δ=+0.0686 (negativo = B1b_inv_RhRv melhor), B1b_inv_RhRv vence em 1/20 poços, Wilcoxon p=1.3e-05
- gamma=0.6: B4b_B1b+residuo vs B1b_inv_RhRv: mediana Δ=-0.0508 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 20/20 poços, Wilcoxon p=1.9e-06
- gamma=0.6: B4b_B1b+residuo vs B3_lgbm: mediana Δ=-0.0151 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 17/20 poços, Wilcoxon p=0.00013
- gamma=0.6: B1b_inv_RhRv vs B3_lgbm: mediana Δ=+0.0404 (negativo = B1b_inv_RhRv melhor), B1b_inv_RhRv vence em 2/20 poços, Wilcoxon p=0.00071
- gamma=0.8: B4b_B1b+residuo vs B1b_inv_RhRv: mediana Δ=-0.0426 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 18/20 poços, Wilcoxon p=1.9e-05
- gamma=0.8: B4b_B1b+residuo vs B3_lgbm: mediana Δ=-0.0147 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 18/20 poços, Wilcoxon p=8.2e-05
- gamma=0.8: B1b_inv_RhRv vs B3_lgbm: mediana Δ=+0.0359 (negativo = B1b_inv_RhRv melhor), B1b_inv_RhRv vence em 3/20 poços, Wilcoxon p=0.0032
- gamma=1.0: B4b_B1b+residuo vs B1b_inv_RhRv: mediana Δ=-0.0529 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 18/20 poços, Wilcoxon p=6.3e-05
- gamma=1.0: B4b_B1b+residuo vs B3_lgbm: mediana Δ=-0.0141 (negativo = B4b_B1b+residuo melhor), B4b_B1b+residuo vence em 17/20 poços, Wilcoxon p=8.2e-05
- gamma=1.0: B1b_inv_RhRv vs B3_lgbm: mediana Δ=+0.0405 (negativo = B1b_inv_RhRv melhor), B1b_inv_RhRv vence em 4/20 poços, Wilcoxon p=0.0042
