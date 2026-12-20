{{ config(enabled=env_var('DBT_AMBIENTE', 'publico') == 'privado') }}

-- Uma linha por município e ano reconciliados com a DTB.
SELECT
    CAST(projetos.id_municipio AS INTEGER) AS id_municipio,
    CAST(projetos.ano AS INTEGER) AS ano_competencia,
    projetos.projeto_registrado
FROM {{ source('raw_parquet', 'projetos_ia_academico') }} AS projetos
