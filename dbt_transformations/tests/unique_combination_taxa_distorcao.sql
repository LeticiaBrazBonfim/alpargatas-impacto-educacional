SELECT
    id_municipio,
    ano_competencia,
    categoria_localidade,
    dependencia_administrativa,
    etapa_ensino,
    COUNT(*) AS qtd_duplicatas
FROM {{ ref('taxa_distorcao') }}
GROUP BY id_municipio, ano_competencia, categoria_localidade, dependencia_administrativa, etapa_ensino
HAVING COUNT(*) > 1
