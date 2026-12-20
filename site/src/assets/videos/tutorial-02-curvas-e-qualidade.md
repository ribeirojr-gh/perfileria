# Conferir as curvas e a qualidade do poço

Como ler a tabela de curvas, o perfil e os avisos de qualidade (QC) de um poço, inclusive de um arquivo com defeitos. Dados ilustrativos.

Duração: 2 min 04 s. Narração com voz sintética feminina, gerada no próprio computador (Kokoro, voz pf_dora). Todos os dados mostrados são ILUSTRATIVOS.

Neste tutorial, você vai conferir as curvas de um poço e entender os avisos de qualidade. Os dados são ilustrativos, e a voz é sintetizada localmente.

## A tabela de curvas

Na tela Poço, a tabela lista as curvas: o mnemônico do arquivo e o nome padronizado. O nome padronizado mostra como o programa reconheceu cada curva. Depois vêm a unidade, quantos valores são válidos, a porcentagem válida, o mínimo e o máximo. Confira se as unidades e as faixas fazem sentido: o GR em gAPI, o DT em µs/ft.

## Curvas necessárias

A interpretação precisa de GR, RHOB, NPHI e RT. A previsão de DTS usa essas e mais o DT.

## O perfil

Abaixo, o perfil das curvas medidas: GR, resistividade em escala logarítmica, densidade com neutrão e sônico. O amarelo entre a densidade e o neutrão marca o cruzamento: indício de baixa densidade ou gás.

## QC sem avisos

Acima da tabela, o QC. Neste poço, nenhum aviso. Ou seja, as faixas, a continuidade da profundidade e os valores nulos estão dentro do esperado.

## Um arquivo com defeitos

Agora, um arquivo com defeitos, feito de propósito. Ele também é ilustrativo. Nele, o NPHI está em porcentagem, e o DT tem quase todos os valores nulos. Envie o arquivo pela tela Início.

## Os avisos

Agora o QC mostra dois avisos. O NPHI está fora da faixa plausível, e o programa pede para você conferir a unidade. E o DT tem mais de cinquenta por cento de valores nulos. Na tabela, a unidade do NPHI é porcentagem, e o DT tem só vinte por cento de valores válidos.

## O QC só avisa

Repare: o QC só avisa. Ele não corrige a unidade nem preenche os nulos. Se for preciso, corrija o arquivo e envie de novo.

## Resumo

Recapitulando: leia a tabela de curvas, com as unidades e as faixas, olhe o perfil, leia os avisos de QC, e corrija o arquivo, se preciso. No próximo tutorial: a interpretação petrofísica.
