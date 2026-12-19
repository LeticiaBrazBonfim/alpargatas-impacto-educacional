-- A existência de uma linha indica presença registrada em fonte pública.
SELECT
    l.sk_localidade,
    c.sk_calendario,
    p.ano_competencia AS ano,
    p.fonte_url
FROM {{ ref('projetos_ia') }} AS p
INNER JOIN {{ ref('dim_localidade') }} AS l
    ON p.id_municipio = l.id_municipio
INNER JOIN {{ ref('dim_calendario') }} AS c
    ON p.ano_competencia = c.ano_referencia
