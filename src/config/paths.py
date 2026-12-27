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
# └── src/
#     └── config/
#         └── paths.py
#
# parents[0] -> config
# parents[1] -> src
# parents[2] -> alpargatas-impacto-educacional

PROJECT_ROOT = Path(__file__).resolve().parents[2]


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# DIRETÓRIOS
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

DATA_DIR = PROJECT_ROOT / "data"
DEFAULT_RAW_DIR = DATA_DIR / "raw"
DEFAULT_PROCESSED_DIR = DATA_DIR / "processed"

# Os diretórios configuráveis são usados nas execuções públicas isoladas.
RAW_DIR = Path(environ.get("DBT_RAW_DIR", DEFAULT_RAW_DIR))
PROCESSED_DIR = Path(environ.get("DBT_PROCESSED_DIR", DEFAULT_PROCESSED_DIR))


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# ARQUIVOS RAW
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

EDICAO_DTB = 2024
FILE_DTB = RAW_DIR / f"DTB_relatorio_br_municipios_{EDICAO_DTB}.xls"

FILE_IDEB = RAW_DIR / "IDEB_anos_iniciais_2023.xlsx"

FILE_PIB = RAW_DIR / "PIB_municipios_2010-2023.xlsx"


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# ARQUIVOS TDI
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

ANOS_TDI = tuple(range(2019, 2026))
ANOS_PROJETOS_SINTETICOS = ANOS_TDI
ARQUIVOS_TDI = [RAW_DIR / f"TDI_MUNICIPIOS_{ano}.xlsx" for ano in ANOS_TDI]


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# ARQUIVOS PROCESSADOS
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.

FILE_DTB_PROCESSED = PROCESSED_DIR / "dtb_municipios.parquet"

FILE_IDEB_PROCESSED = PROCESSED_DIR / "ideb_municipios.parquet"

FILE_PROJETOS_SINTETICOS = PROCESSED_DIR / "projetos_sinteticos.parquet"
FILE_PROJETOS_REAIS = DEFAULT_PROCESSED_DIR / "projetos_reais.parquet"
FILE_PLANILHA_IA = DEFAULT_RAW_DIR / "projetos-IA_2020-2025.xlsx"

FILE_PIB_PROCESSED = PROCESSED_DIR / "pib_municipios.parquet"

FILE_TDI_PROCESSED = PROCESSED_DIR / "taxa_distorcao.parquet"


# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.
# VALIDAÇÃO DA INFRAESTRUTURA
# :.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.:.


def validar_infraestrutura(*, apenas_dtb_tdi: bool = False) -> None:
    """
    Verifica a existência dos diretórios e arquivos necessários
    antes da execução da pipeline.
    """

    pastas_obrigatorias = [
        RAW_DIR,
        PROCESSED_DIR,
    ]

    arquivos_obrigatorios = [FILE_DTB, *ARQUIVOS_TDI]
    if not apenas_dtb_tdi:
        arquivos_obrigatorios.extend([FILE_IDEB, FILE_PIB])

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
