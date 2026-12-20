-- Lista territorial da DTB 2024 para os filtros.
SELECT
    id_municipio,
    nome_municipio,
    sigla_uf,
    nome_uf
FROM core.dim_localidade
WHERE sigla_uf = $1
ORDER BY nome_municipio, id_municipio
