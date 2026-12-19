-- Grão: município, ano e etapa. O fato municipal usa somente TOTAL/TOTAL.
WITH taxas_municipais AS (
    SELECT
        localidade.id_municipio,
        localidade.nome_municipio,
        localidade.sigla_uf,
        calendario.ano_referencia AS ano,
        tdi.sk_localidade,
        tdi.sk_calendario,
        tdi.etapa_ensino,
        tdi.taxa_distorcao
    FROM fato_taxa_distorcao_municipio AS tdi
    INNER JOIN dim_localidade AS localidade
        ON tdi.sk_localidade = localidade.sk_localidade
    INNER JOIN dim_calendario AS calendario
        ON tdi.sk_calendario = calendario.sk_calendario
),

taxas_com_referencia AS (
    SELECT
        id_municipio,
        nome_municipio,
        sigla_uf,
        ano,
        sk_localidade,
        sk_calendario,
        etapa_ensino,
        taxa_distorcao,
        -- A referência inclui todos os municípios da edição na UF, incluindo o selecionado.
        MEDIAN(taxa_distorcao) OVER recorte_uf AS mediana_uf,
        COUNT(taxa_distorcao) OVER recorte_uf AS municipios_com_tdi,
        COUNT(*) OVER recorte_uf AS municipios_edicao
    FROM taxas_municipais
    WINDOW recorte_uf AS (PARTITION BY sigla_uf, ano, etapa_ensino)
)

SELECT
    referencia.id_municipio,
    referencia.nome_municipio,
    referencia.sigla_uf,
    referencia.ano,
    referencia.etapa_ensino,
    referencia.taxa_distorcao,
    referencia.mediana_uf,
    referencia.municipios_com_tdi,
    referencia.municipios_edicao,
    projetos.fonte_url,
    referencia.taxa_distorcao - referencia.mediana_uf AS diferenca_pp
FROM taxas_com_referencia AS referencia
-- A evidência é contexto nas duas etapas. A cobertura de projetos usa o fato no grão município e ano.
LEFT JOIN fato_projetos_ia AS projetos
    ON
        referencia.sk_localidade = projetos.sk_localidade
        AND referencia.sk_calendario = projetos.sk_calendario;
