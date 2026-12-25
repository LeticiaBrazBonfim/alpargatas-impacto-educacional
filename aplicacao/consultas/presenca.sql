-- Grão: município no ano selecionado. As contagens são independentes da etapa.
SELECT
    localidade.id_municipio,
    localidade.nome_municipio,
    projetos.nr_projetos,
    projetos.nr_instituicoes,
    projetos.nr_beneficiados,
    tdi.taxa_distorcao,
    projetos.sk_localidade IS NOT NULL AS tem_registro_projetos,
    tdi.sk_localidade IS NOT NULL AS tem_linha_tdi
FROM core.dim_localidade AS localidade
INNER JOIN core.dim_calendario AS calendario
    ON calendario.ano_referencia = $2
LEFT JOIN core.fato_projetos AS projetos
    ON
        localidade.sk_localidade = projetos.sk_localidade
        AND calendario.sk_calendario = projetos.sk_calendario
LEFT JOIN core.fato_taxa_distorcao_municipio AS tdi
    ON
        localidade.sk_localidade = tdi.sk_localidade
        AND calendario.sk_calendario = tdi.sk_calendario
        AND tdi.etapa_ensino = $3
WHERE
    localidade.sigla_uf = $1
    AND (CAST($4 AS INTEGER) IS NULL OR localidade.id_municipio = $4)
ORDER BY localidade.nome_municipio, localidade.id_municipio
