-- Grão: município, ano e etapa. A referência inclui toda a UF na edição.
WITH referencia AS (
    SELECT
        calendario.ano_referencia AS ano,
        MEDIAN(tdi.taxa_distorcao) AS mediana_uf,
        COUNT(tdi.taxa_distorcao) AS municipios_com_tdi,
        COUNT(*) AS municipios_edicao
    FROM core.fato_taxa_distorcao_municipio AS tdi
    INNER JOIN core.dim_localidade AS localidade
        ON tdi.sk_localidade = localidade.sk_localidade
    INNER JOIN core.dim_calendario AS calendario
        ON tdi.sk_calendario = calendario.sk_calendario
    WHERE localidade.sigla_uf = $1 AND tdi.etapa_ensino = $2
    GROUP BY calendario.ano_referencia
)

SELECT
    calendario.ano_referencia AS ano,
    tdi.taxa_distorcao,
    referencia.mediana_uf,
    COALESCE(referencia.municipios_com_tdi, 0) AS municipios_com_tdi,
    COALESCE(referencia.municipios_edicao, 0) AS municipios_edicao,
    tdi.taxa_distorcao - referencia.mediana_uf AS diferenca_pp,
    tdi.sk_localidade IS NOT NULL AS tem_linha_tdi,
    COALESCE(projetos.nr_projetos > 0, FALSE) AS tem_projeto
FROM core.dim_calendario AS calendario
LEFT JOIN referencia
    ON calendario.ano_referencia = referencia.ano
LEFT JOIN core.dim_localidade AS localidade
    ON localidade.id_municipio = $3
LEFT JOIN core.fato_taxa_distorcao_municipio AS tdi
    ON
        localidade.sk_localidade = tdi.sk_localidade
        AND calendario.sk_calendario = tdi.sk_calendario
        AND tdi.etapa_ensino = $2
LEFT JOIN core.fato_projetos AS projetos
    ON
        localidade.sk_localidade = projetos.sk_localidade
        AND calendario.sk_calendario = projetos.sk_calendario
WHERE calendario.ano_referencia <= $4
ORDER BY calendario.ano_referencia
