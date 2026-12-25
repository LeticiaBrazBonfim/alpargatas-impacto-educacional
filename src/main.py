from argparse import ArgumentParser
from os import environ

import pandas as pd

import config.paths as pth
import data_ingestion as inj
import data_processing as proc
from config.ambientes import conferir_caminho, validar_preparacao
from gerar_projetos_sinteticos import gerar_projetos_sinteticos


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# UTILITÁRIO DE SAÍDA
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def salvar_parquet(
    df: pd.DataFrame,
    destino,
) -> None:
    """
    Salva um DataFrame como Parquet.
    """

    df.to_parquet(
        destino,
        index=False,
    )


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# DTB
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def processar_dtb() -> pd.DataFrame:
    print("PROCESSANDO: Divisão Geográfica do Brasil...")

    dtb = inj.ler_dtb(pth.FILE_DTB)

    df = proc.limpar_colunas_texto_alvo(
        dtb,
        [
            "NOME_UF",
            "NOME_REGIAO_GEOGRAFICA_IMEDIATA",
            "NOME_MUNICIPIO",
        ],
    )

    salvar_parquet(
        df,
        pth.FILE_DTB_PROCESSED,
    )

    print(f"-> SUCESSO: {pth.FILE_DTB_PROCESSED.name}")
    return df


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# IDEB
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def processar_ideb() -> None:
    print("PROCESSANDO: IDEB...")

    df = inj.ler_ideb(pth.FILE_IDEB)

    df = proc.limpar_colunas_texto_alvo(
        df,
        [
            "NO_MUNICIPIO",
            "REDE",
        ],
    )

    salvar_parquet(
        df,
        pth.FILE_IDEB_PROCESSED,
    )

    print(f"-> SUCESSO: {pth.FILE_IDEB_PROCESSED.name}")


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# PIB
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def processar_pib() -> None:
    print("PROCESSANDO: PIB Municipal...")

    df = inj.ler_pib(pth.FILE_PIB)

    df = proc.limpar_colunas_texto_alvo(
        df,
        [
            "NOME_DA_GRANDE_REGIAO",
            "NOME_DO_MUNICIPIO",
            "SIGLA_DA_UNIDADE_DA_FEDERACAO",
        ],
    )

    salvar_parquet(
        df,
        pth.FILE_PIB_PROCESSED,
    )

    print(f"-> SUCESSO: {pth.FILE_PIB_PROCESSED.name}")


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# TAXA DE DISTORÇÃO
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def processar_taxa_distorcao() -> pd.DataFrame:
    print("PROCESSANDO: Taxa de Distorção Idade-Série...")

    df = inj.ler_taxa_distorcao(pth.ARQUIVOS_TDI)

    df = proc.limpar_colunas_texto_alvo(
        df,
        [
            "NO_MUNICIPIO",
            "NO_DEPENDENCIA",
        ],
    )

    salvar_parquet(
        df,
        pth.FILE_TDI_PROCESSED,
    )

    print(f"-> SUCESSO: {pth.FILE_TDI_PROCESSED.name}")
    return df


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# ORQUESTRAÇÃO
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def executar_pipeline(*, apenas_dtb_tdi: bool = False) -> None:
    """Prepara os Parquets oficiais e o extrato sintético."""
    processar_dtb()
    if not apenas_dtb_tdi:
        processar_ideb()
        processar_pib()
    tdi = processar_taxa_distorcao()
    salvar_parquet(gerar_projetos_sinteticos(tdi), pth.FILE_PROJETOS_SINTETICOS)


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# ENTRYPOINT
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

if __name__ == "__main__":
    parser = ArgumentParser(description="Prepara as fontes do projeto em Parquet.")
    parser.add_argument(
        "--dtb-tdi",
        action="store_true",
        help="Prepara DTB, TDI e projetos sintéticos para a base de consulta.",
    )
    argumentos = parser.parse_args()
    try:
        ambiente = environ.get("DBT_AMBIENTE", "publico")
        validar_preparacao(pth.RAW_DIR, pth.PROCESSED_DIR, ambiente)
        pth.validar_infraestrutura(apenas_dtb_tdi=argumentos.dtb_tdi)
        if pth.PROCESSED_DIR.is_dir():
            for arquivo in pth.PROCESSED_DIR.iterdir():
                conferir_caminho(arquivo)
    except ValueError as erro:
        parser.error(str(erro))

    print("\n========================================")
    print("PIPELINE DE INGESTÃO E PROCESSAMENTO")
    print("========================================\n")

    executar_pipeline(apenas_dtb_tdi=argumentos.dtb_tdi)

    print("\n========================================")
    print("PIPELINE FINALIZADA COM SUCESSO")
    print("========================================")
    print("\nOs arquivos Parquet foram gerados em:")
    print(f"{pth.PROCESSED_DIR}")
    print("\nPróxima etapa: executar os modelos dbt.")
