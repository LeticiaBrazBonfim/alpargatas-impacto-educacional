import sys
from os import environ
from pathlib import Path

from config.ambientes import conferir_caminho


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# RAIZ DO PROJETO
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

# Este arquivo está em:
#
# alpargatas-impacto-educacional/
# └── dbt_transformations/
#     └── scripts/
#         └── config/
#             └── paths.py
#
# parents[0] -> config
# parents[1] -> scripts
# parents[2] -> dbt_transformations
# parents[3] -> alpargatas-impacto-educacional

PROJECT_ROOT = Path(__file__).resolve().parents[3]


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# DIRETÓRIOS
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = Path(environ.get("DBT_RAW_DIR", DATA_DIR / "raw"))
PROCESSED_DIR = Path(environ.get("DBT_PROCESSED_DIR", DATA_DIR / "processed"))


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# ARQUIVOS RAW
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

EDICAO_DTB = 2024
FILE_DTB = RAW_DIR / f"DTB_relatorio_br_municipios_{EDICAO_DTB}.xls"

FILE_IDEB = RAW_DIR / "IDEB_anos_iniciais_2023.xlsx"

FILE_PROJETOS_IA = RAW_DIR / "projetos_IA_2020-2025.xlsx"

FILE_PROJETOS_PUBLICOS = PROJECT_ROOT / "aplicacao" / "web" / "fontes-presenca.csv"
ANOS_EXTRATO_PUBLICO = tuple(range(2020, 2026))

FILE_PIB = RAW_DIR / "PIB_municipios_2010-2023.xlsx"


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# ARQUIVOS TDI
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

ANOS_TDI = tuple(range(2019, 2026))
ARQUIVOS_TDI = [RAW_DIR / f"TDI_MUNICIPIOS_{ano}.xlsx" for ano in ANOS_TDI]


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# ARQUIVOS PROCESSADOS
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

FILE_DTB_PROCESSED = PROCESSED_DIR / "dtb_municipios.parquet"

FILE_IDEB_PROCESSED = PROCESSED_DIR / "ideb_municipios.parquet"

FILE_PROJETOS_ACADEMICOS = PROCESSED_DIR / "projetos_ia_academico.parquet"

FILE_RECONCILIACAO_PROJETOS = PROCESSED_DIR / "reconciliacao_projetos_ia.json"

FILE_PROJETOS_PUBLICOS_PROCESSED = PROCESSED_DIR / "projetos_ia_publicos.parquet"

FILE_PIB_PROCESSED = PROCESSED_DIR / "pib_municipios.parquet"

FILE_TDI_PROCESSED = PROCESSED_DIR / "taxa_distorcao.parquet"


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# VALIDAÇÃO DA INFRAESTRUTURA
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def validar_infraestrutura(
    *, apenas_dtb_tdi: bool = False, fonte_projetos: Path | None = None
) -> None:
    """
    Verifica a existência dos diretórios e arquivos necessários
    antes da execução da pipeline.
    """

    pastas_obrigatorias = [
        RAW_DIR,
        PROCESSED_DIR,
    ]

    arquivos_obrigatorios = [FILE_DTB]
    if fonte_projetos is not None:
        arquivos_obrigatorios.append(fonte_projetos)
    else:
        arquivos_obrigatorios.extend(ARQUIVOS_TDI)
        if not apenas_dtb_tdi:
            arquivos_obrigatorios.extend([FILE_IDEB, FILE_PROJETOS_IA, FILE_PIB])

    erros = []

    # --------------------------------------------------------
    # Diretórios
    # --------------------------------------------------------

    for pasta in pastas_obrigatorias:
        if not pasta.exists():
            erros.append(f"Diretório ausente: {pasta}")

    # --------------------------------------------------------
    # Arquivos
    # --------------------------------------------------------

    for arquivo in arquivos_obrigatorios:
        conferir_caminho(arquivo)
        if not arquivo.exists():
            erros.append(f"Arquivo ausente: {arquivo}")

    # --------------------------------------------------------
    # Fail-fast
    # --------------------------------------------------------

    if erros:
        print("\n[ERRO CRÍTICO] Infraestrutura incompleta.\n")

        for erro in erros:
            print(f"  - {erro}")

        print("\nVerifique DBT_RAW_DIR e DBT_PROCESSED_DIR.")

        sys.exit(1)
