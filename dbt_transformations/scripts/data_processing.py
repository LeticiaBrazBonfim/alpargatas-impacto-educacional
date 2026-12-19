import re
import unicodedata

import pandas as pd


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# REGRAS DE DOMÍNIO
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

EXCECOES_TEXTO = {
    "MIXING CENTER": "",
}


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# NORMALIZAÇÃO DE TEXTO
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

def remover_acentos(serie: pd.Series) -> pd.Series:
    """
    Remove acentos e caracteres diacríticos.
    """

    return (
        serie
        .str.normalize("NFKD")
        .str.encode(
            "ascii",
            errors="ignore",
        )
        .str.decode("utf-8")
    )


def tratar_excecoes(
    serie: pd.Series,
) -> pd.Series:
    """
    Aplica regras de exceção específicas do domínio.

    Novas exceções devem ser adicionadas ao dicionário
    EXCECOES_TEXTO.
    """

    for origem, substituicao in EXCECOES_TEXTO.items():
        serie = serie.str.replace(
            origem,
            substituicao,
            regex=False,
        )

    return serie


def tratar_texto(
    serie: pd.Series,
) -> pd.Series:
    """
    Padroniza uma série textual.

    Etapas:
    1. conversão para string nullable;
    2. letras maiúsculas;
    3. aplicação das regras de exceção;
    4. remoção de caracteres indesejados;
    5. normalização de espaços;
    6. remoção de espaços nas extremidades;
    7. remoção de acentos.
    """

    serie = serie.astype("string").str.upper()

    serie = tratar_excecoes(serie)

    serie = (
        serie
        .str.replace(
            r'[-.!?"`()*]',
            "",
            regex=True,
        )
        .str.replace(
            r"\s+",
            " ",
            regex=True,
        )
        .str.strip()
    )

    return remover_acentos(serie)


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# PADRONIZAÇÃO DE NOMES DE COLUNAS
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

def padronizar_nome_coluna(
    coluna: str,
) -> str:
    """
    Converte o nome de uma coluna para uma convenção
    compatível com SQL/dbt.

    Exemplo:
        'Nome do Município'
        ->
        'NOME_DO_MUNICIPIO'
    """

    coluna = str(coluna).upper()

    coluna = unicodedata.normalize(
        "NFKD",
        coluna,
    )

    coluna = (
        coluna
        .encode(
            "ascii",
            errors="ignore",
        )
        .decode("utf-8")
    )

    coluna = re.sub(
        r'[-.!?"`()*]',
        "",
        coluna,
    )

    coluna = re.sub(
        r"\s+",
        "_",
        coluna.strip(),
    )

    return coluna


def tratar_colunas(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Padroniza os nomes de todas as colunas do DataFrame.
    """

    df = df.copy()

    df.columns = [
        padronizar_nome_coluna(coluna)
        for coluna in df.columns
    ]

    return df


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# LIMPEZA DE COLUNAS TEXTUAIS
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

def limpar_colunas_texto_alvo(
    df: pd.DataFrame,
    colunas_alvo: list[str],
) -> pd.DataFrame:
    """
    Padroniza os nomes das colunas e aplica normalização
    apenas às colunas textuais explicitamente informadas.

    Levanta erro caso uma coluna esperada não exista.
    """

    df = tratar_colunas(df)

    for coluna in colunas_alvo:

        if coluna not in df.columns:
            raise KeyError(
                f"Coluna alvo '{coluna}' não encontrada "
                f"após a padronização dos cabeçalhos."
            )

        df[coluna] = tratar_texto(
            df[coluna]
        )

    return df
