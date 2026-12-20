{{ config(enabled=env_var('DBT_AMBIENTE', 'publico') == 'privado') }}

-- Uma linha por município e ano, com o estado da reconciliação preservado.
SELECT
    localidade.sk_localidade,
    calendario.sk_calendario,
    projetos.ano_competencia AS ano,
    projetos.projeto_registrado
FROM {{ ref('projetos_ia_academico') }} AS projetos
INNER JOIN {{ ref('dim_localidade') }} AS localidade
    ON projetos.id_municipio = localidade.id_municipio
INNER JOIN {{ ref('dim_calendario') }} AS calendario
    ON projetos.ano_competencia = calendario.ano_referencia
