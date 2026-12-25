SELECT
    sk_localidade,
    sk_calendario,
    COUNT(*) AS qtd_duplicatas
FROM {{ ref('fato_projetos') }}
GROUP BY sk_localidade, sk_calendario
HAVING COUNT(*) > 1
