-- Grão: município e ano. Métricas independentes da etapa de ensino.
SELECT
    l.sk_localidade,
    c.sk_calendario,
    p.ano_competencia AS ano,
    p.nr_projetos,
    p.nr_instituicoes,
    p.nr_beneficiados
FROM {{ ref('projetos_municipais') }} AS p
INNER JOIN {{ ref('dim_localidade') }} AS l
    ON p.id_municipio = l.id_municipio
INNER JOIN {{ ref('dim_calendario') }} AS c
    ON p.ano_competencia = c.ano_referencia
