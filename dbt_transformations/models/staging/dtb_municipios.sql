-- Grão: município da edição da DTB.
WITH territorios AS (
    SELECT
        CAST("CODIGO_MUNICIPIO_COMPLETO" AS INTEGER) AS id_municipio,
        "NOME_MUNICIPIO" AS nome_municipio,
        CAST("UF" AS INTEGER) AS id_uf,
        "SIGLA_UF" AS sigla_uf,
        "NOME_UF" AS nome_uf,
        CAST("REGIAO_GEOGRAFICA_IMEDIATA" AS INTEGER) AS id_regiao_geografica_imediata,
        "NOME_REGIAO_GEOGRAFICA_IMEDIATA" AS nome_regiao_geografica_imediata,
        CAST("REGIAO_GEOGRAFICA_INTERMEDIARIA" AS INTEGER) AS id_reg_geo_intermediaria,
        "NOME_REGIAO_GEOGRAFICA_INTERMEDIARIA" AS nome_reg_geo_intermediaria
    FROM {{ source('raw_parquet', 'dtb_municipios') }}
)

SELECT
    id_municipio,
    nome_municipio,
    id_uf,
    sigla_uf,
    nome_uf,
    id_regiao_geografica_imediata,
    nome_regiao_geografica_imediata,
    id_reg_geo_intermediaria,
    nome_reg_geo_intermediaria,
    CAST(id_municipio AS VARCHAR) || ' - ' || nome_municipio AS id_nome_municipio,
    CAST(id_uf AS VARCHAR) || ' - ' || nome_uf AS id_nome_uf,
    CAST(id_regiao_geografica_imediata AS VARCHAR)
    || ' - ' || nome_regiao_geografica_imediata AS id_nome_regiao_geografica_imediata,
    CAST(id_reg_geo_intermediaria AS VARCHAR)
    || ' - ' || nome_reg_geo_intermediaria AS id_nome_reg_geo_intermediaria
FROM territorios
