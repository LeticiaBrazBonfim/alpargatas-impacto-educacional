-- Grão: município e ano. Totais de projetos e alcance.
SELECT
    CAST(id_municipio AS INTEGER) AS id_municipio,
    CAST(ano AS INTEGER) AS ano_competencia,
    CAST(nr_projetos AS INTEGER) AS nr_projetos,
    CAST(nr_instituicoes AS INTEGER) AS nr_instituicoes,
    CAST(nr_beneficiados AS INTEGER) AS nr_beneficiados
FROM {{ source('raw_parquet', 'projetos_municipais') }}
