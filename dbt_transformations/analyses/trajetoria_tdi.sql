-- Grão: município, ano e etapa. O fato municipal usa somente TOTAL/TOTAL.
WITH taxas_municipais AS (
    SELECT
        localidade.id_municipio,
        localidade.nome_municipio,
        localidade.sigla_uf,
        calendario.ano_referencia AS ano,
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
        etapa_ensino,
        taxa_distorcao,
        -- A referência inclui todos os municípios da edição na UF, incluindo o selecionado.
        MEDIAN(taxa_distorcao) OVER recorte_uf AS mediana_uf,
        COUNT(taxa_distorcao) OVER recorte_uf AS municipios_com_tdi,
        COUNT(*) OVER recorte_uf AS municipios_edicao
    FROM taxas_municipais
    WINDOW recorte_uf AS (PARTITION BY sigla_uf, ano, etapa_ensino)
),

-- A presença é resolvida no seu próprio grão antes de compor a trajetória.
projetos_municipais AS (
    SELECT
        localidade.id_municipio,
        calendario.ano_referencia AS ano,
        presenca.nr_projetos,
        presenca.nr_instituicoes,
        presenca.nr_beneficiados
    FROM fato_projetos AS presenca
    INNER JOIN dim_localidade AS localidade
        ON presenca.sk_localidade = localidade.sk_localidade
    INNER JOIN dim_calendario AS calendario
        ON presenca.sk_calendario = calendario.sk_calendario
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
    projetos.nr_projetos,
    projetos.nr_instituicoes,
    projetos.nr_beneficiados,
    referencia.taxa_distorcao - referencia.mediana_uf AS diferenca_pp
FROM taxas_com_referencia AS referencia
-- As contagens aparecem nas duas etapas. Conte projetos no grão município e ano.
LEFT JOIN projetos_municipais AS projetos
    ON
        referencia.id_municipio = projetos.id_municipio
        AND referencia.ano = projetos.ano;
