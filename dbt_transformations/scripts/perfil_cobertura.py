import sys
from argparse import ArgumentParser
from pathlib import Path

import duckdb
import pandas as pd
from openpyxl import load_workbook
from pyarrow.parquet import ParquetFile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from config.paths import (
    ANOS_PROJETOS_SINTETICOS,
    ANOS_TDI,
    ARQUIVOS_TDI,
    EDICAO_DTB,
    FILE_DTB,
    FILE_PROJETOS_SINTETICOS,
)
from data_ingestion import ler_dtb
from data_processing import limpar_colunas_texto_alvo, tratar_texto
from gerar_projetos_sinteticos import selecionar_cenarios
from projetos_municipais import METRICAS


ANO = "ano"
ID = "id_municipio"
UF = "sigla_uf"
ETAPA = "etapa_ensino"
CATEGORIA = "categoria_localidade"
REDE = "dependencia_administrativa"
TAXA = "taxa_distorcao"
CHAVE_PROJETOS = [ID, ANO]
CHAVE_TDI = [ID, ANO, CATEGORIA, REDE, ETAPA]
ETAPAS = {"FUN_AI_CAT_0": "ANOS_INICIAIS", "FUN_AF_CAT_0": "ANOS_FINAIS"}
CATEGORIAS = ["TOTAL", "URBANA", "RURAL"]
# Na DTB 2024, Boa Esperança do Norte integra o universo da TDI a partir de 2025.
ENTRADAS_POSTERIORES_NA_TDI = {5101837: 2025}
COLUNAS_INEP = {
    "CO_MUNICIPIO": ID,
    "NU_ANO_CENSO": ANO,
    "SG_UF": UF,
    "NO_MUNICIPIO": "nome_municipio",
    "NO_CATEGORIA": CATEGORIA,
    "NO_DEPENDENCIA": REDE,
}
COLUNAS_DTB = {
    "CODIGO_MUNICIPIO_COMPLETO": ID,
    "SIGLA_UF": UF,
    "NOME_MUNICIPIO": "nome_municipio",
    "UF": "id_uf",
    "NOME_UF": "nome_uf",
    "REGIAO_GEOGRAFICA_IMEDIATA": "id_regiao_geografica_imediata",
    "NOME_REGIAO_GEOGRAFICA_IMEDIATA": "nome_regiao_geografica_imediata",
}


def ler_tdi_original(arquivo: Path, ano: int) -> tuple[pd.DataFrame, int]:
    """Preserva os marcadores antes de converter os valores numéricos."""
    colunas = [*COLUNAS_INEP, *ETAPAS]
    livro = load_workbook(arquivo, read_only=True, data_only=True)
    try:
        linhas = livro.worksheets[0].iter_rows(min_row=9, values_only=True)
        cabecalho = next(linhas)
        indices = [cabecalho.index(coluna) for coluna in colunas]
        dados = pd.DataFrame.from_records(
            (tuple(linha[i] for i in indices) for linha in linhas),
            columns=colunas,
            coerce_float=False,
        ).dropna(how="all")
    finally:
        livro.close()

    anos = pd.to_numeric(dados["NU_ANO_CENSO"], errors="coerce")
    codigos = pd.to_numeric(dados["CO_MUNICIPIO"], errors="coerce")
    campos_de_detalhe = [
        "NO_MUNICIPIO",
        "SG_UF",
        "NO_CATEGORIA",
        "NO_DEPENDENCIA",
        *ETAPAS,
    ]
    registros = (
        anos.notna() | codigos.notna() | dados[campos_de_detalhe].notna().any(axis=1)
    )
    chave_valida = (
        anos.eq(ano) & codigos.between(1000000, 9999999) & codigos.mod(1).eq(0)
    )
    if not chave_valida[registros].all():
        raise ValueError(
            f"A edição {ano} tem linhas de dados com ano ou código IBGE inválido."
        )
    return dados.loc[registros].copy(), int((~registros).sum())


def abrir_etapas(dados: pd.DataFrame, *, marcar_fonte: bool = False) -> pd.DataFrame:
    tdi = dados.rename(columns=COLUNAS_INEP)
    tdi[ID] = tdi[ID].astype("int32")
    tdi[ANO] = tdi[ANO].astype("int32")
    for campo in ("nome_municipio", REDE):
        tdi[campo] = tratar_texto(tdi[campo])
    tdi[CATEGORIA] = tdi[CATEGORIA].str.strip().str.upper()
    tdi = tdi.melt(
        id_vars=list(COLUNAS_INEP.values()),
        value_vars=list(ETAPAS),
        var_name=ETAPA,
        value_name="valor_original",
    )
    tdi[ETAPA] = tdi[ETAPA].map(ETAPAS)
    valores = tdi.pop("valor_original")
    tdi[TAXA] = pd.to_numeric(valores, errors="coerce").astype("float64")
    if marcar_fonte:
        texto = valores.astype("string").str.strip()
        marcadores = {
            "marcador_duplo": texto.eq("--").fillna(False),
            "marcador_simples": texto.eq("-").fillna(False),
            "celulas_vazias": texto.fillna("").eq(""),
        }
        conhecido = pd.DataFrame(marcadores).any(axis=1)
        for nome, mascara in marcadores.items():
            tdi[nome] = mascara
        tdi["falhas_conversao"] = tdi[TAXA].isna() & ~conhecido
        tdi["taxas_texto_convertidas"] = tdi[TAXA].notna() & valores.map(
            lambda valor: isinstance(valor, str)
        )
        tdi["taxas_fora_faixa"] = tdi[TAXA].notna() & ~tdi[TAXA].between(0, 100)
    return tdi


def reconciliar(
    entrada: pd.DataFrame,
    saida: pd.DataFrame,
    chave: list[str],
    fonte: str,
    transicao: str,
) -> pd.DataFrame:
    campos = [campo for campo in entrada.columns if campo not in chave]
    diferencas = entrada.merge(
        saida[[*chave, *campos]],
        on=chave,
        how="outer",
        indicator=True,
        suffixes=("_entrada", "_saida"),
        validate="one_to_one",
    )
    ambas = diferencas["_merge"].eq("both")
    alteradas = pd.Series(False, index=diferencas.index)
    for campo in campos:
        antes, depois = diferencas[f"{campo}_entrada"], diferencas[f"{campo}_saida"]
        iguais = antes.eq(depois).fillna(False) | (antes.isna() & depois.isna())
        alteradas |= ambas & ~iguais

    dimensoes = [coluna for coluna in (ANO, ETAPA) if coluna in diferencas]
    contagem = diferencas[dimensoes].assign(
        linhas_entrada=~diferencas["_merge"].eq("right_only"),
        linhas_saida=~diferencas["_merge"].eq("left_only"),
        chaves_perdidas=diferencas["_merge"].eq("left_only"),
        chaves_extras=diferencas["_merge"].eq("right_only"),
        linhas_alteradas=alteradas,
    )
    return (
        contagem.groupby(dimensoes, dropna=False, as_index=False)
        .sum()
        .assign(fonte=fonte, transicao=transicao)
    )


def perfilar_tdi(
    tdi: pd.DataFrame, universo: pd.DataFrame, redes: list[str]
) -> pd.DataFrame:
    grupos = [UF, CATEGORIA, REDE, ETAPA]
    contagens = tdi.assign(
        linhas_fonte=1,
        taxas_observadas=tdi[TAXA].notna(),
        taxas_indisponiveis=tdi[TAXA].isna(),
        zeros=tdi[TAXA].eq(0),
    )
    campos = [
        "linhas_fonte",
        "taxas_observadas",
        "taxas_indisponiveis",
        "zeros",
        "marcador_duplo",
        "marcador_simples",
        "celulas_vazias",
        "falhas_conversao",
        "taxas_texto_convertidas",
        "taxas_fora_faixa",
    ]
    por_uf = contagens.groupby(grupos)[campos].sum()
    nacional = (
        por_uf.groupby(grupos[1:]).sum().assign(**{UF: "BR"}).set_index(UF, append=True)
    )
    nacional = nacional.reorder_levels(grupos)
    denominadores = universo.groupby(UF).size()
    denominadores.loc["BR"] = len(universo)
    grade = pd.MultiIndex.from_product(
        [denominadores.index, CATEGORIAS, redes, ETAPAS.values()], names=grupos
    )
    perfil = pd.concat([por_uf, nacional]).reindex(grade, fill_value=0).reset_index()
    perfil["municipios_edicao"] = perfil[UF].map(denominadores)
    perfil["municipios_sem_linha"] = (
        perfil["municipios_edicao"] - perfil["linhas_fonte"]
    )
    perfil["pct_observadas_das_linhas"] = (
        100
        * perfil["taxas_observadas"]
        / perfil["linhas_fonte"].where(perfil["linhas_fonte"].gt(0))
    )
    perfil["pct_observadas_dos_municipios"] = (
        100 * perfil["taxas_observadas"] / perfil["municipios_edicao"]
    )
    return perfil.assign(ano=int(universo[ANO].iloc[0]))


def cruzar_estados(total: pd.DataFrame, projetos: pd.DataFrame) -> pd.DataFrame:
    estados = total[[ID, ANO, UF, ETAPA, TAXA]].merge(
        projetos, on=CHAVE_PROJETOS, how="left", validate="many_to_one"
    )
    estados["estado_tdi"] = "TAXA_OBSERVADA"
    estados.loc[estados[TAXA].isna(), "estado_tdi"] = "TAXA_INDISPONIVEL"
    estados.loc[estados[TAXA].eq(0), "estado_tdi"] = "ZERO_OBSERVADO"
    estados["estado_projetos"] = "SEM_SIMULACAO"
    estados.loc[~estados[ANO].isin(ANOS_PROJETOS_SINTETICOS), "estado_projetos"] = (
        "FORA_JANELA_SIMULADA"
    )
    estados.loc[estados["nr_projetos"].notna(), "estado_projetos"] = "ATUACAO_SIMULADA"
    return estados


def perfilar_projetos(estados: pd.DataFrame, projetos: pd.DataFrame) -> pd.DataFrame:
    municipios = estados.drop_duplicates(CHAVE_PROJETOS)
    municipios = municipios.assign(
        municipios_edicao=1,
        atuacoes_simuladas=municipios.estado_projetos.eq("ATUACAO_SIMULADA"),
        sem_simulacao=municipios.estado_projetos.eq("SEM_SIMULACAO"),
        fora_janela_simulada=municipios.estado_projetos.eq("FORA_JANELA_SIMULADA"),
    )
    campos = [
        "municipios_edicao",
        "atuacoes_simuladas",
        "sem_simulacao",
        "fora_janela_simulada",
    ]
    grupos = municipios.groupby([ANO, UF], as_index=False)[campos].sum()
    nacional = (
        municipios.groupby(ANO, as_index=False)[campos].sum().assign(**{UF: "BR"})
    )
    perfil = pd.concat([nacional, grupos], ignore_index=True)
    if perfil.loc[perfil[UF].eq("BR"), "atuacoes_simuladas"].sum() != len(projetos):
        raise ValueError("Há cenários sem município e ano no universo oficial da TDI.")
    denominador = perfil["municipios_edicao"] - perfil["fora_janela_simulada"]
    perfil["pct_municipios_com_simulacao"] = (
        100 * perfil["atuacoes_simuladas"] / denominador.where(denominador.gt(0))
    )
    return perfil.sort_values([ANO, UF])


def ler_core_tdi(core, nome, ano, calendario, localidade, redes) -> pd.DataFrame:
    sk_ano = calendario.loc[calendario[ANO].eq(ano), "sk_calendario"].item()
    # A chave vem da dimensão validada. O filtro limita a leitura à edição.
    fato = core.table(nome).filter(f"sk_calendario = '{sk_ano}'").df()
    fato = fato.merge(
        localidade[["sk_localidade", ID]],
        on="sk_localidade",
        how="left",
        validate="many_to_one",
    )
    if "sk_rede" in fato:
        fato = fato.merge(
            redes[["sk_rede", REDE]], on="sk_rede", how="left", validate="many_to_one"
        )
    else:
        fato = fato.assign(**{CATEGORIA: "TOTAL", REDE: "TOTAL"})
    return fato.assign(ano=ano)[[*CHAVE_TDI, TAXA]]


def apurar(execucao: Path) -> dict[str, pd.DataFrame]:
    raw, processed = execucao / "raw", execucao / "processed"
    dtb = ler_dtb(raw / FILE_DTB.name)
    normalizado = limpar_colunas_texto_alvo(
        dtb, ["NOME_UF", "NOME_MUNICIPIO", "NOME_REGIAO_GEOGRAFICA_IMEDIATA"]
    )
    arquivo_parquet = processed / "taxa_distorcao.parquet"
    cenarios = selecionar_cenarios(
        pd.read_parquet(arquivo_parquet, columns=[*COLUNAS_INEP, *ETAPAS])
    )
    projetos = cenarios[[*CHAVE_PROJETOS, *METRICAS]]
    projetos_parquet = pd.read_parquet(processed / FILE_PROJETOS_SINTETICOS.name)
    modelos_tdi = {
        "TOTAL/TOTAL": "fato_taxa_distorcao_municipio",
        "rede_categoria": "fato_taxa_distorcao_rede_categoria",
    }
    reconciliacoes, perfis, estados, leituras = [], [], [], []
    with (
        duckdb.connect(str(execucao / "dev.duckdb"), read_only=True) as staging,
        duckdb.connect(str(execucao / "core.duckdb"), read_only=True) as core,
    ):
        staging.execute("USE dev.stg")
        core.execute("USE core.core")
        localidade = core.table("dim_localidade").df()
        calendario = (
            core.table("dim_calendario").df().rename(columns={"ano_referencia": ANO})
        )
        redes = core.table("dim_rede").df().rename(columns={"nome_rede": REDE})
        quadros_dtb = [
            normalizado[list(COLUNAS_DTB)].rename(columns=COLUNAS_DTB),
            pd.read_parquet(
                processed / "dtb_municipios.parquet", columns=list(COLUNAS_DTB)
            ).rename(columns=COLUNAS_DTB),
            staging.table("dtb_municipios").df(),
            localidade,
        ]
        fato_projetos = (
            core.table("fato_projetos")
            .df()
            .merge(
                localidade[["sk_localidade", ID]],
                on="sk_localidade",
                how="left",
                validate="many_to_one",
            )
            .merge(
                calendario.rename(columns={ANO: "ano_calendario"}),
                on="sk_calendario",
                how="left",
                validate="many_to_one",
            )
        )
        if not fato_projetos[ANO].eq(fato_projetos["ano_calendario"]).all():
            raise ValueError(
                "O ano no fato de projetos diverge da dimensão calendário."
            )
        projetos_core = fato_projetos[[*CHAVE_PROJETOS, *METRICAS]]
        quadros_projetos = [
            projetos,
            projetos_parquet,
            staging.table("projetos_municipais")
            .df()
            .rename(columns={"ano_competencia": ANO}),
            fato_projetos,
        ]
        transicoes = ["entrada → Parquet", "Parquet → staging", "staging → core"]
        for i, transicao in enumerate(transicoes):
            campos_dtb = list(COLUNAS_DTB.values())
            entrada, saida = (
                quadro[campos_dtb].assign(ano=EDICAO_DTB)
                for quadro in quadros_dtb[i : i + 2]
            )
            reconciliacoes.append(
                reconciliar(entrada, saida, [ID, ANO], "DTB", transicao)
            )
            entrada, saida = quadros_projetos[i : i + 2]
            reconciliacoes.append(
                reconciliar(
                    entrada[[*CHAVE_PROJETOS, *METRICAS]],
                    saida,
                    CHAVE_PROJETOS,
                    "Projetos sintéticos",
                    "geração → Parquet" if i == 0 else transicao,
                )
            )

        comparacao_tdi = [*CHAVE_TDI, UF, "nome_municipio", TAXA]
        estagio_tdi = staging.table("taxa_distorcao")
        rede_perfil = sorted(set(redes[REDE]) - {"DESCONHECIDO"})
        linhas_core = dict.fromkeys(modelos_tdi, 0)
        for ano, arquivo in zip(ANOS_TDI, ARQUIVOS_TDI, strict=True):
            original, notas = ler_tdi_original(raw / arquivo.name, ano)
            tdi = abrir_etapas(original, marcar_fonte=True)
            parquet = abrir_etapas(
                pd.read_parquet(
                    arquivo_parquet,
                    filters=[("NU_ANO_CENSO", "=", ano)],
                )
            )
            stg = (
                estagio_tdi.filter(f"ano_competencia = {ano}")
                .df()
                .rename(columns={"ano_competencia": ANO})
            )
            for (entrada, saida), transicao in zip(
                [(tdi, parquet), (parquet, stg)], transicoes
            ):
                reconciliacoes.append(
                    reconciliar(
                        entrada[comparacao_tdi], saida, CHAVE_TDI, "TDI", transicao
                    )
                )

            totais = tdi[CATEGORIA].eq("TOTAL") & tdi[REDE].eq("TOTAL")
            universo = tdi.loc[totais, [ID, ANO, UF]].drop_duplicates()
            if not (
                tdi[CATEGORIA].isin(CATEGORIAS) & tdi[REDE].isin(rede_perfil)
            ).all():
                raise ValueError(
                    f"A TDI de {ano} tem rede ou categoria fora do domínio do perfil."
                )
            pares_dtb = pd.MultiIndex.from_frame(localidade[[ID, UF]])
            pares_tdi = pd.MultiIndex.from_frame(tdi[[ID, UF]].drop_duplicates())
            if (
                not pares_tdi.isin(pares_dtb).all()
                or not tdi[ID].isin(universo[ID]).all()
            ):
                raise ValueError(
                    f"A TDI de {ano} tem municípios ou UFs sem correspondência com a DTB ou o total anual."
                )
            sem_linha_na_edicao = sorted(set(localidade[ID]) - set(universo[ID]))
            ausencias_esperadas = sorted(
                codigo
                for codigo, estreia in ENTRADAS_POSTERIORES_NA_TDI.items()
                if ano < estreia
            )
            if sem_linha_na_edicao != ausencias_esperadas:
                raise ValueError(
                    f"O universo municipal da TDI {ano} diverge da cobertura territorial "
                    f"esperada. Sem linha: {sem_linha_na_edicao}. "
                    f"Ausências esperadas: {ausencias_esperadas}."
                )
            leituras.append(
                {
                    ANO: ano,
                    "linhas_municipais_originais": len(original),
                    "notas_na_planilha": notas,
                    "municipios_da_dtb_fora_do_universo": len(sem_linha_na_edicao),
                    "codigos_dtb_fora_do_universo": ", ".join(
                        map(str, sem_linha_na_edicao)
                    ),
                }
            )
            perfis.append(perfilar_tdi(tdi, universo, rede_perfil))

            total_stg = stg[CATEGORIA].eq("TOTAL") & stg[REDE].eq("TOTAL")
            for recorte, quadro in [
                ("TOTAL/TOTAL", stg.loc[total_stg]),
                ("rede_categoria", stg.loc[~total_stg]),
            ]:
                fato = ler_core_tdi(
                    core, modelos_tdi[recorte], ano, calendario, localidade, redes
                )
                if recorte == "TOTAL/TOTAL":
                    fato_municipal = fato.merge(
                        universo, on=[ID, ANO], how="left", validate="many_to_one"
                    )
                    estados.append(cruzar_estados(fato_municipal, projetos_core))
                linhas_core[recorte] += len(fato)
                reconciliacoes.append(
                    reconciliar(
                        quadro[[*CHAVE_TDI, TAXA]],
                        fato,
                        CHAVE_TDI,
                        f"TDI {recorte}",
                        transicoes[2],
                    )
                )
        total_fonte = sum(
            leitura["linhas_municipais_originais"] for leitura in leituras
        )
        if (
            total_fonte != ParquetFile(arquivo_parquet).metadata.num_rows
            or total_fonte * 2 != estagio_tdi.shape[0]
        ):
            raise ValueError(
                "A contagem geral da TDI diverge entre a fonte, o Parquet e o staging."
            )
        for recorte, nome in modelos_tdi.items():
            if linhas_core[recorte] != core.table(nome).shape[0]:
                raise ValueError(
                    f"O fato {nome} tem chaves de calendário fora das edições conferidas."
                )

    estados_municipais = pd.concat(estados, ignore_index=True)
    return {
        "reconciliacao": pd.concat(reconciliacoes, ignore_index=True),
        "leituras_tdi": pd.DataFrame(leituras),
        "cobertura_tdi": pd.concat(perfis, ignore_index=True),
        "cenarios_sinteticos": cenarios,
        "cobertura_projetos": perfilar_projetos(estados_municipais, projetos),
        "estados_municipais": estados_municipais.sort_values([ANO, UF, ID, ETAPA]),
    }


def gravar_perfil(execucao: Path, saida: Path) -> None:
    if saida.exists():
        raise FileExistsError(
            "Use uma pasta de saída nova para preservar as evidências anteriores."
        )
    resultados = apurar(execucao)
    saida.mkdir(parents=True)
    for nome, quadro in resultados.items():
        quadro.to_csv(saida / f"{nome}.csv", index=False, encoding="utf-8-sig")

    reconciliacao = resultados["reconciliacao"]
    divergencias = (
        reconciliacao[["chaves_perdidas", "chaves_extras", "linhas_alteradas"]]
        .sum()
        .sum()
    )
    tdi = resultados["cobertura_tdi"]
    falhas = (
        tdi.loc[tdi[UF].eq("BR"), ["falhas_conversao", "taxas_fora_faixa"]].sum().sum()
    )
    print(f"Perfil gravado em {saida.resolve()}", flush=True)
    if divergencias or falhas:
        raise ValueError(
            f"Reconciliação reprovada: {divergencias} divergências entre camadas e "
            f"{falhas} falhas de conversão ou faixa. Consulte {saida.resolve()}."
        )
    print(
        "Reconciliação aprovada: zero divergências e zero falhas de conversão ou faixa.",
        flush=True,
    )


if __name__ == "__main__":
    parser = ArgumentParser(
        description="Confere o build público e mede sua cobertura em modo somente leitura."
    )
    parser.add_argument(
        "--execucao", type=Path, required=True, help="Pasta do build público isolado."
    )
    parser.add_argument(
        "--saida",
        type=Path,
        required=True,
        help="Pasta nova para os CSVs de qualidade.",
    )
    args = parser.parse_args()
    gravar_perfil(args.execucao, args.saida)
