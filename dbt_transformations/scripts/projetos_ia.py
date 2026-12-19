from pathlib import Path
from unicodedata import normalize

import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

from config.paths import ANOS_EXTRATO_PUBLICO


# Campos de projetos dos blocos municipais, na ordem da planilha.
# Em 2022, AA é um contador separado que não integra o total AC.
COLUNAS_PROJETOS = {
    2020: ("C H L P", "S"),
    2021: ("C H L P S W", "Z"),
    2022: ("C H L P S W", "AC"),
    2023: ("C I N R U X AB", "AI"),
    2024: ("C I N R U X AA AD", "AK"),
    2025: ("C I N R U X AA AD", "AK"),
}
CHAVE = ["id_municipio", "ano"]
COLUNAS_PUBLICAS = ["municipio", "sigla_uf", "ano", "fonte_url", "evidencia"]


def normalizar_rotulo(valor: str) -> str:
    texto = normalize("NFKD", valor.upper()).encode("ascii", "ignore").decode()
    return " ".join(texto.split())


def indexar_dtb(dtb: pd.DataFrame) -> dict[tuple[str, str], int]:
    colunas = ["Nome_Município", "sigla_uf", "Código Município Completo"]
    municipios = list(dtb[colunas].itertuples(index=False, name=None))
    indice = {
        (normalizar_rotulo(nome), uf): int(codigo) for nome, uf, codigo in municipios
    }
    if len(indice) != len(municipios):
        raise ValueError(
            "A DTB tem mais de um município para o mesmo nome normalizado e UF."
        )
    return indice


def ler_presenca_publica(arquivo: Path, dtb: pd.DataFrame) -> pd.DataFrame:
    """Lê a curadoria de fontes abertas, com uma evidência por município e ano."""
    extrato = pd.read_csv(arquivo, dtype=str, keep_default_na=False)
    if (
        list(extrato.columns) != COLUNAS_PUBLICAS
        or not isinstance(extrato.index, pd.RangeIndex)
        or extrato.empty
    ):
        raise ValueError(
            "O CSV público deve ter os campos previstos e ao menos uma evidência."
        )
    extrato = extrato.apply(lambda coluna: coluna.str.strip())
    if (
        extrato.eq("").any().any()
        or not extrato["sigla_uf"].str.fullmatch(r"[A-Z]{2}").all()
        or not extrato["ano"].isin(str(ano) for ano in ANOS_EXTRATO_PUBLICO).all()
        or not extrato["fonte_url"].str.fullmatch(r"https://[^/\s]+/\S+").all()
    ):
        raise ValueError("O CSV público tem campos vazios, UF, ano ou URL inválidos.")

    indice = indexar_dtb(dtb)
    codigos = []
    for linha in extrato.itertuples():
        chave = (normalizar_rotulo(linha.municipio), linha.sigla_uf)
        if chave not in indice:
            raise ValueError(
                f"Município e UF do CSV público sem correspondência na DTB: {chave}."
            )
        codigos.append(indice[chave])
    extrato["id_municipio"] = codigos
    extrato["ano"] = extrato["ano"].astype("int32")
    if extrato.duplicated(CHAVE).any():
        raise ValueError("O CSV público tem município e ano repetidos.")
    return extrato[[*CHAVE, "fonte_url"]].sort_values(CHAVE, ignore_index=True)


def reconciliar_aba(
    linhas: list[tuple], ano: int, indice_dtb: dict[tuple[str, str], int]
) -> tuple[list[dict], dict]:
    cabecalho, *dados = linhas
    if tuple(normalizar_rotulo(str(v)) for v in cabecalho[:2]) != ("CIDADES", "ESTADO"):
        raise ValueError(f"Cabeçalho municipal inesperado na aba {ano}.")
    campos = {
        get_column_letter(i): normalizar_rotulo(valor)
        for i, valor in enumerate(cabecalho, start=1)
        if i > 2 and isinstance(valor, str) and valor.strip()
    }
    posicoes = {get_column_letter(i): i - 1 for i in range(1, len(cabecalho) + 1)}
    componentes, total = COLUNAS_PROJETOS[ano]
    componentes = componentes.split()
    colunas_esperadas = (
        [*componentes, "AA", total] if ano == 2022 else [*componentes, total]
    )
    colunas_observadas = [
        coluna for coluna, rotulo in campos.items() if "PROJETOS" in rotulo
    ]
    if colunas_observadas != colunas_esperadas:
        raise ValueError(
            f"Os blocos de projetos da aba {ano} precisam ser novamente classificados."
        )

    totais = [
        i
        for i, linha in enumerate(dados)
        if isinstance(linha[0], str) and normalizar_rotulo(linha[0]) == f"TOTAL {ano}"
    ]
    if len(totais) != 1 or totais[0] == 0:
        raise ValueError(
            f"A aba {ano} precisa de um subtotal anual identificável após as linhas detalhadas."
        )
    fim = totais[0]
    detalhe = dados[:fim]
    resumo = dados[fim]
    registros = []
    excecoes = []
    divergencias_por_linha = []

    for numero, linha in enumerate(detalhe, start=2):
        cidade, uf = linha[:2]
        chave = (normalizar_rotulo(str(cidade)), normalizar_rotulo(str(uf)))
        if ano in (2020, 2021) and chave == ("QUEIMADAS *", "PB"):
            chave = ("QUEIMADAS", "PB")
            excecoes.append(
                {
                    "linha": numero,
                    "rotulo": cidade,
                    "decisao": "Nota de rodapé removida",
                }
            )
        elif chave not in indice_dtb:
            motivo = (
                "Unidade operacional"
                if "MIXING CENTER" in chave[0]
                else "Sem correspondência na DTB"
            )
            excecoes.append(
                {"linha": numero, "rotulo": cidade, "uf": uf, "decisao": motivo}
            )

        valores = [linha[posicoes[coluna]] for coluna in componentes]
        if any(
            v is not None and (type(v) not in (int, float) or v < 0 or v % 1 != 0)
            for v in valores
        ):
            raise ValueError(
                f"Contagem de projetos inválida na aba {ano}, linha {numero}."
            )
        observados = [int(v) for v in valores if v is not None]
        total_informado = linha[posicoes[total]]
        if total_informado != sum(observados):
            divergencias_por_linha.append(
                {
                    "linha": numero,
                    "total_informado": total_informado,
                    "soma_dos_blocos": sum(observados),
                }
            )
        if chave in indice_dtb:
            presenca = any(observados)
            if not presenca and len(observados) != len(componentes):
                presenca = None
            registros.append(
                {
                    "id_municipio": indice_dtb[chave],
                    "ano": ano,
                    "projeto_registrado": presenca,
                }
            )

    comparacao_campos = {}
    for coluna, rotulo in campos.items():
        posicao = posicoes[coluna]
        valores = [linha[posicao] for linha in detalhe]
        numericos = [v for v in valores if type(v) in (int, float)]
        subtotal = resumo[posicao]
        reconciliavel = (
            "%" not in rotulo and bool(numericos) and type(subtotal) in (int, float)
        )
        comparacao_campos[coluna] = {
            "rotulo": rotulo,
            "numericos": len(numericos),
            "zeros": numericos.count(0),
            "vazios": valores.count(None),
            "outros": len(valores) - len(numericos) - valores.count(None),
            "subtotal_informado": subtotal,
            "soma_da_coluna": sum(numericos) if reconciliavel else None,
            "confere": sum(numericos) == subtotal if reconciliavel else None,
        }

    pares = "CH DI EJ" if ano <= 2022 else "CI DJ EK FL"
    repeticoes = {
        f"{a}/{b}": sum(linha[posicoes[a]] == linha[posicoes[b]] for linha in detalhe)
        for a, b in pares.split()
    }
    return registros, {
        "linhas_detalhadas": len(detalhe),
        "linha_subtotal": fim + 2,
        "registros_mapeados": len(registros),
        "registros_com_projeto": sum(
            r["projeto_registrado"] is True for r in registros
        ),
        "excecoes": excecoes,
        "componentes_projetos": componentes,
        "coluna_total_projetos": total,
        "celulas_iguais_por_par": repeticoes,
        "comparacao_campos": comparacao_campos,
        "divergencias_total_por_linha": divergencias_por_linha,
    }


def reconciliar_planilha(arquivo: Path, dtb: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Reconcilia a cópia acadêmica e retorna a presença local e sua trilha de auditoria."""
    indice_dtb = indexar_dtb(dtb)
    workbook = load_workbook(arquivo, read_only=True, data_only=True)
    registros = []
    edicoes = {}
    try:
        for ano in COLUNAS_PROJETOS:
            linhas = list(workbook[str(ano)].values)
            registros_ano, edicoes[ano] = reconciliar_aba(linhas, ano, indice_dtb)
            registros.extend(registros_ano)
        complementares = [
            nome for nome in workbook.sheetnames if nome not in map(str, edicoes)
        ]
    finally:
        workbook.close()

    extrato = pd.DataFrame(registros, columns=[*CHAVE, "projeto_registrado"])
    if extrato.empty or extrato.duplicated(CHAVE).any():
        raise ValueError(
            "O extrato acadêmico precisa ter registros únicos por município e ano."
        )
    extrato["projeto_registrado"] = extrato["projeto_registrado"].astype("boolean")
    return extrato.sort_values(CHAVE, ignore_index=True), {
        "arquivo": arquivo.name,
        "abas_complementares": complementares,
        "edicoes": edicoes,
    }
