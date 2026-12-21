# Metodologia de Análise

## Indicadores

- **TDI municipal.** Percentual de matrículas com atraso escolar, na escala de 0 a 100. O dashboard usa a taxa oficial do INEP para cada etapa, no recorte `TOTAL/TOTAL` de rede e localização.
- **Mediana da UF.** Valor central das taxas municipais disponíveis na mesma UF, edição e etapa. Cada município com taxa disponível tem o mesmo peso, incluindo os que registram 0%.
- **Diferença em pontos percentuais.** TDI do município menos a mediana da UF. Em Campina Grande, nos anos finais de 2025, 24,7% menos 20,6% resulta em +4,1 p.p. A referência reúne 223 municípios com taxa disponível.
- **Presença documentada.** Evidência pública de atuação no município e ano. Uma presença conta uma vez por chave de município e ano, mesmo quando aparece nas duas etapas do dashboard.

## Estados de cobertura

| Estado | Interpretação |
| --- | --- |
| Zero observado | A taxa oficial é 0% e entra no cálculo da mediana. |
| Taxa indisponível | A linha existe e a célula tem o marcador `--`. A taxa fica nula e o município fica fora do cálculo da mediana nesse recorte. |
| Sem linha de TDI | Falta a combinação de município, ano e etapa na fonte. |
| Sem registro no recorte público | O ano está no período do extrato e a chave de município e ano não tem evidência pública nele. |
| Fora do período do extrato | O ano está fora da cobertura do extrato, como 2019 na série de TDI. |

## Comparação ao longo do tempo

Compare a mesma etapa e o mesmo recorte em cada edição. Registre o número de municípios com taxa quando apresentar a mediana. Mudanças de cobertura ou de composição territorial podem afetar a comparação. O [guia](dbt_transformations/GUIA_INTERNO.md#metodologia-da-aplicação) detalha os denominadores e os casos conferidos.
