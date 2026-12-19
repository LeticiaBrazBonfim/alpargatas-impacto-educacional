-- Grão: município, ano e etapa, com categoria e dependência TOTAL.
SELECT
    localidade.sk_localidade,
    calendario.sk_calendario,
    tdi.etapa_ensino,
    tdi.taxa_distorcao
FROM {{ ref('taxa_distorcao') }} AS tdi
INNER JOIN {{ ref('dim_localidade') }} AS localidade
    ON tdi.id_municipio = localidade.id_municipio
INNER JOIN {{ ref('dim_calendario') }} AS calendario
    ON tdi.ano_competencia = calendario.ano_referencia
WHERE
    tdi.categoria_localidade = 'TOTAL'
    AND tdi.dependencia_administrativa = 'TOTAL'
