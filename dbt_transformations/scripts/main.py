from argparse import ArgumentParser
from json import dumps
from os import environ
from pathlib import Path

import pandas as pd

import config.paths as pth
import data_ingestion as inj
import data_processing as proc
from config.ambientes import conferir_caminho, validar_preparacao
from projetos_ia import ler_presenca_publica, reconciliar_planilha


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
    return dtb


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
# PROJETOS IA
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def processar_projetos_academicos(dtb: pd.DataFrame) -> None:
    print("PROCESSANDO: Registros acadêmicos do Instituto Alpargatas...")
    extrato, reconciliacao = reconciliar_planilha(pth.FILE_PROJETOS_IA, dtb)
    salvar_parquet(extrato, pth.FILE_PROJETOS_ACADEMICOS)
    pth.FILE_RECONCILIACAO_PROJETOS.write_text(
        dumps(reconciliacao, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"-> SUCESSO: {pth.FILE_PROJETOS_ACADEMICOS.name} e {pth.FILE_RECONCILIACAO_PROJETOS.name}"
    )


def processar_projetos_publicos(dtb: pd.DataFrame) -> None:
    print("PROCESSANDO: Evidências públicas do Instituto Alpargatas...")
    extrato = ler_presenca_publica(pth.FILE_PROJETOS_PUBLICOS, dtb)
    salvar_parquet(extrato, pth.FILE_PROJETOS_PUBLICOS_PROCESSED)
    print(f"-> SUCESSO: {pth.FILE_PROJETOS_PUBLICOS_PROCESSED.name}")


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


def processar_taxa_distorcao() -> None:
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


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# ORQUESTRAÇÃO
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def executar_pipeline(
    *, apenas_dtb_tdi: bool = False, fonte_projetos: Path | None = None
) -> None:
    """Executa a preparação acadêmica completa ou um recorte das fontes."""
    dtb = processar_dtb()
    if fonte_projetos == pth.FILE_PROJETOS_PUBLICOS:
        processar_projetos_publicos(dtb)
        return
    if fonte_projetos == pth.FILE_PROJETOS_IA:
        processar_projetos_academicos(dtb)
        return
    if not apenas_dtb_tdi:
        processar_ideb()
        processar_projetos_academicos(dtb)
        processar_pib()
    processar_taxa_distorcao()


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# ENTRYPOINT
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

if __name__ == "__main__":
    parser = ArgumentParser(description="Prepara as fontes do projeto em Parquet.")
    modos = parser.add_mutually_exclusive_group()
    modos.add_argument(
        "--dtb-tdi", action="store_true", help="Prepara apenas DTB e TDI."
    )
    modos.add_argument(
        "--projetos-publicos",
        dest="fonte_projetos",
        action="store_const",
        const=pth.FILE_PROJETOS_PUBLICOS,
        help="Prepara DTB e o extrato de fontes abertas.",
    )
    modos.add_argument(
        "--projetos-academicos",
        dest="fonte_projetos",
        action="store_const",
        const=pth.FILE_PROJETOS_IA,
        help="Reconcilia a planilha de uso acadêmico com a DTB.",
    )
    argumentos = parser.parse_args()
    try:
        academico = argumentos.fonte_projetos == pth.FILE_PROJETOS_IA or (
            argumentos.fonte_projetos is None and not argumentos.dtb_tdi
        )
        ambiente = environ.get("DBT_AMBIENTE", "publico")
        validar_preparacao(pth.RAW_DIR, pth.PROCESSED_DIR, ambiente, academico)
        if ambiente == "privado" and not academico:
            raise ValueError("Selecione a preparação acadêmica no ambiente privado.")
        pth.validar_infraestrutura(
            apenas_dtb_tdi=argumentos.dtb_tdi, fonte_projetos=argumentos.fonte_projetos
        )
        if pth.PROCESSED_DIR.is_dir():
            for arquivo in pth.PROCESSED_DIR.iterdir():
                conferir_caminho(arquivo)
    except ValueError as erro:
        parser.error(str(erro))

    print("\n========================================")
    print("PIPELINE DE INGESTÃO E PROCESSAMENTO")
    print("========================================\n")

    executar_pipeline(
        apenas_dtb_tdi=argumentos.dtb_tdi, fonte_projetos=argumentos.fonte_projetos
    )

    print("\n========================================")
    print("PIPELINE FINALIZADA COM SUCESSO")
    print("========================================")
    print("\nOs arquivos Parquet foram gerados em:")
    print(f"{pth.PROCESSED_DIR}")
    print("\nPróxima etapa: executar os modelos dbt.")
