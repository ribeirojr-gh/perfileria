# Previsão de DTS: o que o modelo faz e os seus limites

Como prever o DTS (onda S) a partir das outras curvas, o escopo do modelo (FORCE 2020, Mar do Norte) e a ressalva honesta: o modelo embarcado não supera o LightGBM completo. Dados ilustrativos.

Duração: 2 min 14 s. Narração com voz sintética feminina, gerada no próprio computador (Kokoro, voz pf_dora). Todos os dados mostrados são ILUSTRATIVOS.

Neste tutorial, você vai prever o DTS e ler os limites do modelo, sem exagero. Os dados são ilustrativos, e a voz é sintetizada localmente.

## O que o DTS é

O DTS é o tempo de trânsito da onda S. A tela estima o DTS a partir das outras curvas. Ela serve quando o poço não tem sônico dipolar.

## O escopo

O escopo vem da ficha do modelo: arenitos e folhelhos do tipo Mar do Norte, do conjunto FORCE 2020. Não foi validado em carbonatos, em rochas ígneas, nem fora do Mar do Norte. Fora das faixas vistas no treino, a previsão é extrapolação.

## Prever

O modelo precisa de cinco curvas: DT, GR, RHOB, NPHI e RT. Clique em Prever DTS. O resultado traz quantas amostras foram previstas, a mediana do DTS e o erro típico do modelo: 14,8 µs/ft, ou 0,123 km/s. Esse erro é a mediana entre poços do FORCE 2020. Ele não é o erro deste poço: aqui não há DTS medido para comparar.

## O gráfico

No gráfico, o DT medido aparece em verde, e o DTS previsto, tracejado.

## A ressalva honesta

Agora, a ressalva honesta, na tela Sobre os modelos. No FORCE 2020, com 46 poços, a física de Castagna erra cerca de 0,16 km/s. O LightGBM completo, com dez variáveis, erra cerca de 0,11. A física com resíduo fica no mesmo patamar, 0,11: não há diferença detectável, com p de cerca de 0,7.

## O modelo embarcado

E o modelo embarcado, que a tela de previsão usa, tem só cinco curvas e erra 0,12: o LightGBM completo é melhor. O embarcado vence em apenas 15 dos 46 poços. Ou seja: o modelo embarcado não supera o LightGBM completo, e a física de apoio não trouxe ganho medido.

## Limites

Para levar deste tutorial: o escopo é o Mar do Norte, do FORCE 2020; o erro mostrado não é o erro do poço; o modelo embarcado não supera o LightGBM completo; e o DTS previsto não substitui um perfil sônico dipolar medido.
