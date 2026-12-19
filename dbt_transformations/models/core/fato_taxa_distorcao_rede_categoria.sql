-- Grão: município, ano, rede, categoria e etapa, excluindo o recorte TOTAL/TOTAL.
SELECT
    localidade.sk_localidade,
    rede.sk_rede,
    calendario.sk_calendario,
    tdi.categoria_localidade,
    tdi.etapa_ensino,
    tdi.taxa_distorcao
FROM {{ ref('taxa_distorcao') }} AS tdi
INNER JOIN {{ ref('dim_localidade') }} AS localidade
    ON tdi.id_municipio = localidade.id_municipio
INNER JOIN {{ ref('dim_calendario') }} AS calendario
    ON tdi.ano_competencia = calendario.ano_referencia
INNER JOIN {{ ref('dim_rede') }} AS rede
    ON tdi.dependencia_administrativa = rede.nome_rede
WHERE
    tdi.categoria_localidade <> 'TOTAL'
    OR tdi.dependencia_administrativa <> 'TOTAL'
