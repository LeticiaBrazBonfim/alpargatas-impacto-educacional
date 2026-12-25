"""Implanta atuações fictícias antes de quedas atípicas na TDI oficial."""

import pandas as pd

from config.paths import ANOS_PROJETOS_SINTETICOS, ANOS_TDI
from projetos_municipais import CAMPOS, CHAVE


VERSAO_CENARIO = "quedas-atipicas-2019-2025-v2"
LIMITE_POR_UF_ANO = 3
TAXAS = {"FUN_AI_CAT_0": "ANOS_INICIAIS", "FUN_AF_CAT_0": "ANOS_FINAIS"}


def selecionar_cenarios(tdi: pd.DataFrame) -> pd.DataFrame:
    """Retorna os casos selecionados e os valores usados para justificá-los."""
    totais = tdi["NO_CATEGORIA"].str.strip().str.upper().eq("TOTAL") & (
        tdi["NO_DEPENDENCIA"].str.strip().str.upper().eq("TOTAL")
    )
    dados = tdi.loc[totais, ["CO_MUNICIPIO", "SG_UF", "NU_ANO_CENSO", *TAXAS]].rename(
        columns={
            "CO_MUNICIPIO": "id_municipio",
            "SG_UF": "sigla_uf",
            "NU_ANO_CENSO": "ano",
        }
    )
    dados = dados.melt(
        id_vars=[*CHAVE, "sigla_uf"],
        value_vars=list(TAXAS),
        var_name="etapa",
        value_name="taxa",
    )
    dados["etapa"] = dados["etapa"].map(TAXAS)
    dados["taxa"] = pd.to_numeric(dados["taxa"], errors="coerce")
    dados["taxa"] = dados["taxa"].where(dados["taxa"].between(0, 100))
    series = dados.pivot(
        index=["sigla_uf", "etapa", "id_municipio"], columns="ano", values="taxa"
    ).reindex(columns=ANOS_TDI)

    candidatos = []
    for ano in ANOS_PROJETOS_SINTETICOS:
        inicio = min(ano, ANOS_TDI[-2])
        fim = inicio + 1
        antes, depois = series[inicio], series[fim]
        queda = (antes - depois).round(6)
        referencia = queda.groupby(level=["sigla_uf", "etapa"]).transform("median")
        excedente = (queda - referencia).round(6)
        elegivel = queda.ge(3) & excedente.ge(3)
        # Nos extremos, só se comparam taxas de edições que existem.
        anterior = series.get(inicio - 1, pd.Series(float("nan"), index=series.index))
        seguinte = series.get(fim + 1, pd.Series(float("nan"), index=series.index))
        aceleracao = (queda - (anterior - antes)).round(6)
        if inicio > ANOS_TDI[0]:
            elegivel &= aceleracao.ge(2)
        if fim < ANOS_TDI[-1]:
            elegivel &= (seguinte - depois).round(6).le(1)
        candidatos.append(
            pd.DataFrame(
                {
                    "ano": ano,
                    "ano_inicio_queda": inicio,
                    "ano_fim_queda": fim,
                    "tdi_inicio": antes,
                    "tdi_fim": depois,
                    "tdi_anterior": anterior,
                    "tdi_seguinte": seguinte,
                    "queda_pp": queda,
                    "queda_mediana_uf_pp": referencia,
                    "excedente_pp": excedente,
                    "aceleracao_pp": aceleracao,
                }
            )
            .loc[elegivel]
            .reset_index()
        )

    ordenados = (
        pd.concat(candidatos, ignore_index=True)
        .sort_values(
            ["excedente_pp", "queda_pp", "id_municipio", "etapa"],
            ascending=[False, False, True, True],
        )
        .drop_duplicates(CHAVE)
    )
    # A queda de 2024 a 2025 serve para os dois anos. Cada caso aparece só uma vez nessa transição.
    ultimos = ordenados["ano"].eq(ANOS_TDI[-1])
    selecionados = (
        ordenados.loc[~ultimos]
        .groupby(["sigla_uf", "ano"], sort=False)
        .head(LIMITE_POR_UF_ANO)
    )
    codigos_2024 = selecionados.loc[selecionados.ano.eq(ANOS_TDI[-2]), "id_municipio"]
    contemporaneos = ordenados.loc[ultimos & ~ordenados.id_municipio.isin(codigos_2024)]
    cenarios = pd.concat(
        [
            selecionados,
            contemporaneos.groupby("sigla_uf", sort=False).head(LIMITE_POR_UF_ANO),
        ]
    ).sort_values(CHAVE, ignore_index=True)

    # Gera magnitudes determinísticas a partir do cenário, com insumos exclusivamente públicos.
    codigo, ano = cenarios["id_municipio"], cenarios["ano"]
    projetos = (
        1
        + (cenarios["queda_pp"].clip(upper=24) // 4).astype("int32")
        + (codigo + ano) % 3
    )
    instituicoes = projetos + (codigo // 7 + ano) % (2 * projetos + 1)
    return cenarios.assign(
        nr_projetos=projetos,
        nr_instituicoes=instituicoes,
        nr_beneficiados=instituicoes * (25 + (codigo + 17 * ano) % 76),
    )


def gerar_projetos_sinteticos(tdi: pd.DataFrame) -> pd.DataFrame:
    """Gera os mesmos campos e grão do extrato institucional municipal."""
    return selecionar_cenarios(tdi)[CAMPOS].astype("int32")
