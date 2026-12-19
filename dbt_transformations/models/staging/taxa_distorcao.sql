-- Grão: município, ano, categoria, dependência e etapa do Fundamental.
SELECT
    tdi."SG_UF" AS sigla_uf,
    tdi."NO_MUNICIPIO" AS nome_municipio,
    tdi."NO_DEPENDENCIA" AS dependencia_administrativa,
    etapa.etapa_ensino,
    CAST(tdi."CO_MUNICIPIO" AS INTEGER) AS id_municipio,
    CAST(tdi."NU_ANO_CENSO" AS INTEGER) AS ano_competencia,
    CAST(etapa.taxa_distorcao AS DOUBLE PRECISION) AS taxa_distorcao,
    UPPER(TRIM(tdi."NO_CATEGORIA")) AS categoria_localidade
FROM {{ source('raw_parquet', 'taxa_distorcao') }} AS tdi
CROSS JOIN LATERAL (
    VALUES
        ('ANOS_INICIAIS', tdi."FUN_AI_CAT_0"),
        ('ANOS_FINAIS', tdi."FUN_AF_CAT_0")
) AS etapa (etapa_ensino, taxa_distorcao)
