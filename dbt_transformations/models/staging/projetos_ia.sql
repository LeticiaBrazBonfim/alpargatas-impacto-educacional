-- Uma linha por município e ano com evidência pública de atuação.
SELECT
    CAST(id_municipio AS INTEGER) AS id_municipio,
    CAST(ano AS INTEGER) AS ano_competencia,
    fonte_url
FROM {{ source('raw_parquet', 'projetos_ia_publicos') }}
