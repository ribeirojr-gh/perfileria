# Experimento 03 — cobertura conformal (meta 0.80)

## Agrupado (todos os poços de todos os seeds empilhados)

|                              |   picp_media |   picp_mediana |   picp_p10 |   frac_pocos_picp_ge_0p7 |   mpiw |   rmse_mediana |   n_pocos |
|:-----------------------------|-------------:|---------------:|-----------:|-------------------------:|-------:|---------------:|----------:|
| ('denso', 'pooled')          |        0.803 |          0.873 |      0.485 |                     0.83 |  0.039 |          0.033 |       100 |
| ('denso', 'pooled_res')      |        0.811 |          0.88  |      0.503 |                     0.84 |  0.041 |          0.033 |       100 |
| ('denso', 'v01')             |        0.826 |          0.889 |      0.55  |                     0.84 |  0.043 |          0.033 |       100 |
| ('denso', 'v01_res')         |        0.833 |          0.898 |      0.581 |                     0.84 |  0.044 |          0.033 |       100 |
| ('testemunho', 'pooled')     |        0.876 |          0.894 |      0.785 |                     0.96 |  0.082 |          0.044 |       100 |
| ('testemunho', 'pooled_res') |        0.853 |          0.878 |      0.739 |                     0.95 |  0.072 |          0.044 |       100 |
| ('testemunho', 'v01')        |        0.925 |          0.951 |      0.819 |                     0.99 |  0.141 |          0.044 |       100 |
| ('testemunho', 'v01_res')    |        0.92  |          0.949 |      0.816 |                     0.98 |  0.135 |          0.044 |       100 |

PICP medido nas lâminas de reservatório (T_VLAM < 0.9), LOWO.

## Entre seeds (seeds 42 43 44 45 46)

Média e desvio-padrão (ddof=1) ENTRE SEEDS da PICP/MPIW média de cada seed.

|                              |   picp_media |   picp_dp |   picp_min |   picp_max |   mpiw_media |   mpiw_dp |   n_seeds |
|:-----------------------------|-------------:|----------:|-----------:|-----------:|-------------:|----------:|----------:|
| ('denso', 'pooled')          |        0.803 |     0.01  |      0.787 |      0.812 |        0.039 |     0.008 |         5 |
| ('denso', 'pooled_res')      |        0.811 |     0.01  |      0.795 |      0.821 |        0.041 |     0.008 |         5 |
| ('denso', 'v01')             |        0.826 |     0.013 |      0.809 |      0.842 |        0.043 |     0.01  |         5 |
| ('denso', 'v01_res')         |        0.833 |     0.007 |      0.824 |      0.84  |        0.044 |     0.009 |         5 |
| ('testemunho', 'pooled')     |        0.876 |     0.048 |      0.806 |      0.92  |        0.082 |     0.023 |         5 |
| ('testemunho', 'pooled_res') |        0.853 |     0.06  |      0.766 |      0.903 |        0.072 |     0.02  |         5 |
| ('testemunho', 'v01')        |        0.925 |     0.051 |      0.841 |      0.963 |        0.141 |     0.058 |         5 |
| ('testemunho', 'v01_res')    |        0.92  |     0.056 |      0.828 |      0.963 |        0.135 |     0.058 |         5 |

Comando: `python experiments/exp03_conformal_audit.py --seeds 42 43 44 45 46` (20 poços sintéticos por seed; 53 min 53 s de relógio, 5 seeds, após a correção "z limitado ao domínio calibrado"). Os seeds 42-46 são os do `FieldConfig(seed=...)`.
