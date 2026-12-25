"""Prepara o alcance institucional a partir dos totais municipais da fonte."""

from pathlib import Path
from unicodedata import normalize

import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils.cell import column_index_from_string


CHAVE = ["id_municipio", "ano"]
METRICAS = ["nr_projetos", "nr_instituicoes", "nr_beneficiados"]
CAMPOS = [*CHAVE, *METRICAS]
COLUNA_TOTAL = {2020: "S", 2021: "Z", 2022: "AC", 2023: "AI", 2024: "AK", 2025: "AK"}
ANOS_PROJETOS_REAIS = tuple(COLUNA_TOTAL)


def normalizar(valor: str) -> str:
    texto = normalize("NFKD", str(valor).upper()).encode("ascii", "ignore").decode()
    return " ".join(texto.split())


def ler_projetos_reais(arquivo: Path, dtb: pd.DataFrame) -> pd.DataFrame:
    """Preserva os três totais informados e exclui subtotais e unidades operacionais."""
    municipios = dtb[["NOME_MUNICIPIO", "SIGLA_UF", "CODIGO_MUNICIPIO_COMPLETO"]]
    indice = {
        (normalizar(nome), normalizar(uf)): codigo
        for nome, uf, codigo in municipios.itertuples(index=False, name=None)
    }
    if len(indice) != len(municipios):
        raise ValueError("Município e UF duplicados na referência territorial.")

    registros = []
    livro = load_workbook(arquivo, read_only=True, data_only=True)
    try:
        for ano, coluna in COLUNA_TOTAL.items():
            linhas = livro[str(ano)].values
            inicio = column_index_from_string(coluna) - 1
            cabecalho = next(linhas)
            titulos = [normalizar(x) for x in cabecalho[inicio : inicio + 3]]
            if not all(
                palavra in titulo
                for palavra, titulo in zip(
                    ("PROJETOS", "INSTITUICOES", "BENEFICIADOS"), titulos, strict=True
                )
            ):
                raise ValueError(f"Totais municipais inesperados na aba {ano}.")
            for numero, linha in enumerate(linhas, start=2):
                municipio, uf = map(normalizar, linha[:2])
                if municipio == f"TOTAL {ano}":
                    break
                if "MIXING CENTER" in municipio:
                    continue
                codigo = indice.get((municipio.rstrip(" *"), uf))
                if codigo is None:
                    raise ValueError(
                        f"Linha sem código IBGE na aba {ano}, linha {numero}."
                    )
                valores = linha[inicio : inicio + 3]
                if any(type(v) not in (int, float) or v < 0 or v % 1 for v in valores):
                    raise ValueError(f"Total inválido na aba {ano}, linha {numero}.")
                registros.append((codigo, ano, *map(int, valores)))
            else:
                raise ValueError(f"Subtotal não identificado na aba {ano}.")
    finally:
        livro.close()

    dados = pd.DataFrame(registros, columns=CAMPOS).astype("int32")
    if dados.duplicated(CHAVE).any() or set(dados.ano) != set(ANOS_PROJETOS_REAIS):
        raise ValueError("O extrato institucional tem chaves ou anos inconsistentes.")
    return dados.sort_values(CHAVE, ignore_index=True)
