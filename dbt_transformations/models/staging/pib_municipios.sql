WITH source AS (
        SELECT * FROM {{ source('raw_parquet', 'pib_municipios') }}
),

pib_municipios AS (
        renamed_and_casted AS (
        SELECT
        -- Chaves e Controle Temporal
        CAST("ANO" AS INTEGER)                                               AS ano,
        CAST("CODIGO_DO_MUNICIPIO" AS INTEGER)                               AS id_municipio,

        -- Valor Adicionado Bruto (VAB) por Setor (Valores em R$ 1.000)
        CAST("VALOR_ADICIONADO_BRUTO_DA_AGROPECUARIA" AS NUMERIC(18,2))      AS vab_agropecuaria,
        CAST("VALOR_ADICIONADO_BRUTO_DA_INDUSTRIA" AS NUMERIC(18,2))         AS vab_industria,
        CAST("VALOR_ADICIONADO_BRUTO_DOS_SERVICOS" AS NUMERIC(18,2))         AS vab_servicos,
        CAST("VALOR_ADICIONADO_BRUTO_DA_ADMINISTRACAO" AS NUMERIC(18,2))     AS vab_administracao_publica,
        CAST("VALOR_ADICIONADO_BRUTO_TOTAL" AS NUMERIC(18,2))                AS vab_total,
        CAST("IMPOSTOS_LIQUIDOS_DE_SUBSIDIOS" AS NUMERIC(18,2))              AS impostos_liquidos,

        -- Métricas Agregadas
        CAST("PRODUTO_INTERNO_BRUTO" AS NUMERIC(18,2))                       AS pib_total,
        CAST("PRODUTO_INTERNO_BRUTO_PER_CAPITA" AS NUMERIC(18,2))            AS pib_per_capita
        
        FROM source
        WHERE "Código do Município" IS NOT NULL 
        AND "Ano" IS NOT NULL
        )

SELECT * FROM pib_municipios
