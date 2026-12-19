-- Redes do INEP com identificadores estáveis para os fatos de TDI e IDEB.
WITH redes (id_rede, nome_rede) AS (
    VALUES
    (0, 'TOTAL'),
    (2, 'ESTADUAL'),
    (4, 'MUNICIPAL'),
    (6, 'FEDERAL'),
    (8, 'PRIVADA'),
    (10, 'PUBLICA'),
    (-1, 'DESCONHECIDO')
)

SELECT
    nome_rede,
    id_rede,
    MD5(nome_rede) AS sk_rede,
    CONCAT(CAST(id_rede AS VARCHAR), ' - ', nome_rede) AS id_nome_rede
FROM redes
