from argparse import ArgumentParser
from codecs import BOM_UTF16_BE, BOM_UTF16_LE
from hashlib import file_digest
from hashlib import sha256 as hash_codigo_fonte
from json import dumps
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
from pandas import MultiIndex
from pandas.testing import assert_frame_equal

from config.ambientes import conferir_caminho, pertence_ao_ambiente
from config.paths import (
    ANOS_EXTRATO_PUBLICO,
    ANOS_TDI,
    ARQUIVOS_TDI,
    EDICAO_DTB,
    FILE_DTB,
    FILE_PROJETOS_PUBLICOS,
    PROJECT_ROOT,
)
from projetos_ia import ler_presenca_publica


CHAVE_FATOS = ["sk_localidade", "sk_calendario"]
CAMPOS = {
    "dim_localidade": [
        "sk_localidade",
        "id_municipio",
        "nome_municipio",
        "sigla_uf",
        "nome_uf",
    ],
    "dim_calendario": ["sk_calendario", "ano_referencia"],
    "fato_taxa_distorcao_municipio": [*CHAVE_FATOS, "etapa_ensino", "taxa_distorcao"],
    "fato_projetos_ia": [*CHAVE_FATOS, "ano", "fonte_url"],
}
CHAVES = {
    "dim_localidade": ["sk_localidade"],
    "dim_calendario": ["sk_calendario"],
    "fato_taxa_distorcao_municipio": [*CHAVE_FATOS, "etapa_ensino"],
    "fato_projetos_ia": CHAVE_FATOS,
}


def sha256(arquivo: Path) -> str:
    with arquivo.open("rb") as entrada:
        return file_digest(entrada, "sha256").hexdigest()


def hashes_do_codigo() -> dict[str, str]:
    dbt = PROJECT_ROOT / "dbt_transformations"
    arquivos = [
        PROJECT_ROOT / "requirements.txt",
        dbt / "dbt_project.yml",
        dbt / "profiles.yml.example",
    ]
    for pasta in ("scripts", "models", "macros", "tests", "analyses"):
        arquivos.extend(
            arquivo
            for arquivo in (dbt / pasta).rglob("*")
            if arquivo.is_file() and arquivo.suffix in {".py", ".sql", ".yml"}
        )
    hashes = {}
    for arquivo in sorted(arquivos):
        bruto = arquivo.read_bytes()
        codificacao = (
            "utf-16" if bruto.startswith((BOM_UTF16_LE, BOM_UTF16_BE)) else "utf-8-sig"
        )
        texto = bruto.decode(codificacao).replace("\r\n", "\n")
        hashes[arquivo.relative_to(PROJECT_ROOT).as_posix()] = hash_codigo_fonte(
            texto.encode("utf-8")
        ).hexdigest()
    return hashes


def ler_core(arquivo: Path):
    tabelas, tipos = {}, {}
    with duckdb.connect(str(arquivo), read_only=True) as banco:
        banco.execute("SET schema = 'core'")
        for nome, campos in CAMPOS.items():
            relacao = banco.table(nome).project(", ".join(campos))
            tabelas[nome] = relacao.df()
            tipos[nome] = list(map(str, relacao.types))
    calendario = tabelas["dim_calendario"]
    tabelas["dim_calendario"] = calendario[calendario.ano_referencia.isin(ANOS_TDI)]
    return tabelas, tipos


def validar_recorte(tabelas):
    for nome, chave in CHAVES.items():
        dados = tabelas[nome]
        if (
            dados.empty
            or dados[chave].isna().any().any()
            or dados.duplicated(chave).any()
        ):
            raise ValueError(f"Chave nula, duplicada ou tabela vazia no core: {nome}.")

    localidade = tabelas["dim_localidade"]
    calendario = tabelas["dim_calendario"]
    if localidade.isna().any().any() or not localidade.id_municipio.is_unique:
        raise ValueError(
            "A dimensão de localidade tem campos vazios ou código IBGE repetido."
        )
    if tuple(sorted(calendario.ano_referencia.tolist())) != ANOS_TDI:
        raise ValueError("O calendário deve conter uma linha por edição de TDI.")

    tdi = tabelas["fato_taxa_distorcao_municipio"]
    projetos = tabelas["fato_projetos_ia"]
    for fato, nome in [(tdi, "TDI"), (projetos, "projetos")]:
        if not (
            fato.sk_localidade.isin(localidade.sk_localidade).all()
            and fato.sk_calendario.isin(calendario.sk_calendario).all()
        ):
            raise ValueError(
                f"O fato de {nome} tem chaves fora das dimensões selecionadas."
            )

    if (
        set(tdi.etapa_ensino) != {"ANOS_INICIAIS", "ANOS_FINAIS"}
        or not tdi.groupby(CHAVE_FATOS).size().eq(2).all()
        or not tdi.taxa_distorcao.dropna().between(0, 100).all()
    ):
        raise ValueError(
            "A TDI deve ter duas etapas por chave e taxas observadas entre 0 e 100."
        )

    anos = calendario.set_index("sk_calendario").ano_referencia
    tdi_com_ano = tdi.assign(ano=tdi.sk_calendario.map(anos))
    universo = MultiIndex.from_frame(tdi[CHAVE_FATOS].drop_duplicates())
    if (
        tuple(sorted(tdi_com_ano.ano.unique())) != ANOS_TDI
        or not projetos.sk_calendario.map(anos).eq(projetos.ano).all()
        or not MultiIndex.from_frame(projetos[CHAVE_FATOS]).isin(universo).all()
    ):
        raise ValueError(
            "As edições de TDI ou os anos de presença divergem do universo municipal."
        )

    # O core público tem a correspondência DTB já reconciliada no build.
    dtb = localidade.rename(
        columns={
            "nome_municipio": "Nome_Município",
            "id_municipio": "Código Município Completo",
        }
    )
    autorizados = ler_presenca_publica(FILE_PROJETOS_PUBLICOS, dtb)
    projetos_com_id = projetos.assign(
        id_municipio=projetos.sk_localidade.map(
            localidade.set_index("sk_localidade").id_municipio
        )
    )
    observados = projetos_com_id[autorizados.columns].sort_values(
        ["id_municipio", "ano"], ignore_index=True
    )
    if (
        observados.to_records(index=False).tolist()
        != autorizados.to_records(index=False).tolist()
    ):
        raise ValueError(
            "As chaves e URLs de atuação do core divergem do extrato público."
        )

    cobertura_tdi = (
        tdi_com_ano.groupby(["ano", "etapa_ensino"])["taxa_distorcao"]
        .agg(municipios_edicao="size", municipios_com_tdi="count")
        .reset_index()
    )
    cobertura_projetos = (
        tdi_com_ano.drop_duplicates(CHAVE_FATOS)
        .groupby("ano")
        .size()
        .reindex(ANOS_EXTRATO_PUBLICO)
        .rename("municipios_edicao")
        .to_frame()
    )
    cobertura_projetos["presencas_documentadas"] = (
        projetos.groupby("ano").size().reindex(ANOS_EXTRATO_PUBLICO, fill_value=0)
    )
    return {
        "IBGE/DTB": {
            "edicao": EDICAO_DTB,
            "arquivo": FILE_DTB.name,
            "municipios": len(localidade),
            "ufs": localidade.sigla_uf.nunique(),
        },
        "INEP/TDI municipal": {
            "edicoes": ANOS_TDI,
            "arquivos": [arquivo.name for arquivo in ARQUIVOS_TDI],
            "unidade": "percentual de matrículas (0 a 100)",
            "categoria": "TOTAL",
            "dependencia_administrativa": "TOTAL",
            "cobertura": cobertura_tdi.to_dict(orient="records"),
        },
        "Fontes abertas/Instituto Alpargatas": {
            "extrato": FILE_PROJETOS_PUBLICOS.name,
            "edicoes": ANOS_EXTRATO_PUBLICO,
            "unidade": "presença documentada por município e ano",
            "municipios_com_presenca": projetos_com_id.id_municipio.nunique(),
            "cobertura": cobertura_projetos.reset_index().to_dict(orient="records"),
        },
    }


def conferir_base(arquivo, tabelas, tipos):
    with duckdb.connect(str(arquivo), read_only=True) as banco:
        banco.execute("SET schema = 'core'")
        catalogo = banco.table_function("duckdb_tables").df()
        visoes = banco.table_function("duckdb_views").df()
        tabelas_publicadas = set(
            catalogo.loc[~catalogo.internal, ["schema_name", "table_name"]].itertuples(
                index=False, name=None
            )
        )
        if (
            tabelas_publicadas != {("core", nome) for nome in CAMPOS}
            or not visoes.internal.all()
        ):
            raise ValueError(
                "A base de consulta deve conter apenas as quatro tabelas previstas."
            )
        for nome, dados in tabelas.items():
            relacao = banco.table(nome)
            if (
                relacao.columns != CAMPOS[nome]
                or list(map(str, relacao.types)) != tipos[nome]
            ):
                raise ValueError(f"Esquema divergente na base de consulta: {nome}.")
            chave = CHAVES[nome]
            assert_frame_equal(
                dados.sort_values(chave, ignore_index=True),
                relacao.df().sort_values(chave, ignore_index=True),
                check_exact=True,
            )


def preparar_base(execucao: Path, saida: Path) -> None:
    for caminho in (execucao, saida):
        conferir_caminho(caminho)
        if pertence_ao_ambiente(caminho, "privado"):
            raise ValueError(
                "O pacote público exige origem e destino fora do ambiente privado."
            )
    if saida.exists():
        raise FileExistsError(f"Use uma pasta de destino nova: {saida}.")
    core = execucao / "core.duckdb"
    entradas = [
        core,
        FILE_PROJETOS_PUBLICOS,
        *(execucao / "raw" / arquivo.name for arquivo in (FILE_DTB, *ARQUIVOS_TDI)),
    ]
    for arquivo in entradas:
        conferir_caminho(arquivo)
    hashes = {arquivo.name: sha256(arquivo) for arquivo in entradas}
    codigo = hashes_do_codigo()
    tabelas, tipos = ler_core(core)
    fontes = validar_recorte(tabelas)

    with TemporaryDirectory(prefix=f".{saida.name}-", dir=saida.parent) as pasta:
        provisoria = Path(pasta)
        arquivo = provisoria / "consulta.duckdb"
        with duckdb.connect(str(arquivo)) as banco:
            banco.execute("CREATE SCHEMA core")
            banco.execute("SET schema = 'core'")
            for nome, dados in tabelas.items():
                banco.from_df(dados).create(nome)

        conferir_base(arquivo, tabelas, tipos)
        if {entrada.name: sha256(entrada) for entrada in entradas} != hashes:
            raise ValueError("Uma entrada mudou durante a geração da base de consulta.")

        if hashes_do_codigo() != codigo:
            raise ValueError("O código mudou durante a geração da base de consulta.")

        manifesto = {
            "versao": saida.name,
            "duckdb": duckdb.__version__,
            "arquivo": arquivo.name,
            "bytes": arquivo.stat().st_size,
            "sha256": sha256(arquivo),
            "sha256_entradas": hashes,
            "sha256_codigo": codigo,
            "fontes": fontes,
            "tabelas_core": {
                nome: {
                    "linhas": len(dados),
                    "chave": CHAVES[nome],
                    "campos": dict(zip(CAMPOS[nome], tipos[nome], strict=True)),
                }
                for nome, dados in tabelas.items()
            },
        }
        (provisoria / "manifesto.json").write_text(
            dumps(manifesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        provisoria.rename(saida)


if __name__ == "__main__":
    parser = ArgumentParser(
        description="Gera e confere a base local de consulta do site."
    )
    parser.add_argument(
        "--execucao", type=Path, required=True, help="Pasta do build público."
    )
    parser.add_argument(
        "--saida", type=Path, required=True, help="Nova pasta. O nome é a versão."
    )
    args = parser.parse_args()
    try:
        preparar_base(args.execucao, args.saida)
    except ValueError as erro:
        parser.error(str(erro))
    print(f"Base de consulta validada em {args.saida.resolve()}")
