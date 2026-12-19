from pathlib import Path

import pandas as pd


# Código numérico da UF na DTB para a sigla oficial do IBGE.
UF_SIGLAS = {
    11: "RO",
    12: "AC",
    13: "AM",
    14: "RR",
    15: "PA",
    16: "AP",
    17: "TO",
    21: "MA",
    22: "PI",
    23: "CE",
    24: "RN",
    25: "PB",
    26: "PE",
    27: "AL",
    28: "SE",
    29: "BA",
    31: "MG",
    32: "ES",
    33: "RJ",
    35: "SP",
    41: "PR",
    42: "SC",
    43: "RS",
    50: "MS",
    51: "MT",
    52: "GO",
    53: "DF",
}


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# DTB
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def ler_dtb(arquivo: Path) -> pd.DataFrame:
    """
    Lê a Divisão Territorial Brasileira (DTB)
    e retorna o DataFrame com as colunas relevantes.
    """

    dtb = pd.read_excel(
        arquivo,
        skiprows=6,
        usecols=[
            "UF",
            "Nome_UF",
            "Região Geográfica Imediata",
            "Nome Região Geográfica Imediata",
            "Código Município Completo",
            "Nome_Município",
            "Nome Região Geográfica Intermediária",
            "Região Geográfica Intermediária",
        ],
    )
    dtb["sigla_uf"] = dtb["UF"].map(UF_SIGLAS)
    return dtb


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# IDEB
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def ler_ideb(arquivo: Path) -> pd.DataFrame:
    """
    Lê os dados do IDEB e seleciona os valores observados
    para os anos disponíveis.
    """

    colunas_ideb = [f"VL_OBSERVADO_{ano}" for ano in range(2005, 2025, 2)]

    return pd.read_excel(
        arquivo,
        skiprows=9,
        usecols=[
            "CO_MUNICIPIO",
            "NO_MUNICIPIO",
            "REDE",
            *colunas_ideb,
        ],
        na_values=["-", "--"],
    )


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# PIB
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def ler_pib(arquivo: Path) -> pd.DataFrame:
    """
    Lê os dados de PIB municipal.
    """

    return pd.read_excel(
        arquivo,
        usecols=[
            "Ano",
            "Nome da Grande Região",
            "Código do Município",
            "Nome do Município",
            "Sigla da Unidade da Federação",
            "Produto Interno Bruto, \na preços correntes\n(R$ 1.000)",
            "Produto Interno Bruto per capita, \na preços correntes\n(R$ 1,00)",
        ],
        na_values=["-", "--"],
    )


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# TAXA DE DISTORÇÃO IDADE-SÉRIE
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def ler_taxa_distorcao(arquivos_tdi: list[Path]) -> pd.DataFrame:
    """Lê o total oficial de cada etapa do Fundamental nas edições municipais."""
    taxas = ["FUN_AI_CAT_0", "FUN_AF_CAT_0"]
    df_final = []
    for arquivo in arquivos_tdi:
        df_ano = pd.read_excel(
            arquivo,
            skiprows=8,
            usecols=[
                "NU_ANO_CENSO",
                "CO_MUNICIPIO",
                "NO_MUNICIPIO",
                "SG_UF",
                "NO_CATEGORIA",
                "NO_DEPENDENCIA",
                *taxas,
            ],
            na_values=["-", "--"],
        )

        # As notas no rodapé não têm ano de censo.
        anos = pd.to_numeric(df_ano["NU_ANO_CENSO"], errors="coerce").dropna()
        df_ano = df_ano.loc[anos.index].copy()
        df_ano["NU_ANO_CENSO"] = anos.astype("Int64")
        df_ano["CO_MUNICIPIO"] = pd.to_numeric(df_ano["CO_MUNICIPIO"]).astype("Int64")
        for coluna in taxas:
            df_ano[coluna] = pd.to_numeric(df_ano[coluna])
        df_final.append(df_ano)

    return pd.concat(df_final, ignore_index=True)
