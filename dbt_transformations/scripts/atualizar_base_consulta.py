import sys
from argparse import ArgumentParser
from json import dumps, loads
from os import environ
from pathlib import Path
from re import fullmatch
from shutil import copyfile
from subprocess import run
from tempfile import TemporaryDirectory, mkdtemp

from pandas import read_parquet

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from config.ambientes import AMBIENTES, conferir_caminho, configurar
from config.paths import (
    ARQUIVOS_TDI,
    DATA_DIR,
    DEFAULT_PROCESSED_DIR,
    DEFAULT_RAW_DIR,
    FILE_DTB,
    FILE_PLANILHA_IA,
    FILE_PROJETOS_REAIS,
    FILE_PROJETOS_SINTETICOS,
    PROJECT_ROOT,
)
from perfil_cobertura import gravar_perfil
from preparar_base_consulta import (
    conferir_base,
    gravar_base,
    hashes_do_codigo,
    ler_core,
    preparar_base,
    sha256,
)


from projetos_municipais import ler_projetos_reais


PROJETO_DBT = PROJECT_ROOT / "dbt_transformations"
MODELOS_PUBLICOS = (
    "+fato_projetos",
    "+fato_taxa_distorcao_municipio",
    "+fato_taxa_distorcao_rede_categoria",
)
FONTES = (FILE_DTB.name, *(arquivo.name for arquivo in ARQUIVOS_TDI))


def executar_dbt(execucao: Path, nome_projetos: str, variaveis: dict[str, str]) -> None:
    perfil, temporarios = execucao / "profile", execucao / "tmp"
    for pasta in (perfil, temporarios):
        pasta.mkdir()
    copyfile(PROJETO_DBT / "profiles.yml.example", perfil / "profiles.yml")
    variaveis = dict(variaveis)
    variaveis.update(
        DBT_PROJETOS_ARQUIVO=nome_projetos,
        DBT_PROCESSED_DIR=(execucao / "processed").as_posix(),
        DBT_DB_DEV_PATH=(execucao / "dev.duckdb").as_posix(),
        DBT_DB_PROD_PATH=(execucao / "core.duckdb").as_posix(),
        DBT_TARGET_PATH=(execucao / "target").as_posix(),
        DBT_LOG_PATH=(execucao / "logs").as_posix(),
        DBT_SEND_ANONYMOUS_USAGE_STATS="false",
        TMP=str(temporarios),
        TEMP=str(temporarios),
        TMPDIR=str(temporarios),
    )
    run(
        [
            sys.executable,
            "-B",
            "-c",
            "from dbt.cli.main import cli; cli()",
            "build",
            "--project-dir",
            str(PROJETO_DBT),
            "--profiles-dir",
            str(perfil),
            "--target",
            "dev",
            "--no-partial-parse",
            "--indirect-selection",
            "cautious",
            "--select",
            *MODELOS_PUBLICOS,
        ],
        cwd=PROJECT_ROOT,
        env=variaveis,
        check=True,
    )
    resultados = loads(
        (execucao / "target/run_results.json").read_text(encoding="utf-8")
    )
    testes = [
        item for item in resultados["results"] if item["unique_id"].startswith("test.")
    ]
    if not testes or any(teste["status"] != "pass" for teste in testes):
        raise ValueError(
            "O build precisa concluir todos os testes selecionados com aprovação."
        )


def variaveis_base() -> dict[str, str]:
    return {
        chave: valor
        for chave, valor in environ.items()
        if not chave.upper().startswith("DBT_")
    }


def executar_build(planilhas: Path, execucao: Path) -> None:
    raw, processed = execucao / "raw", execucao / "processed"
    for pasta in (raw, processed):
        pasta.mkdir()
    for nome in FONTES:
        copyfile(planilhas / nome, raw / nome)
    variaveis = variaveis_base()
    variaveis.update(
        DBT_AMBIENTE="publico",
        DBT_RAW_DIR=raw.as_posix(),
        DBT_PROCESSED_DIR=processed.as_posix(),
    )
    run(
        [sys.executable, "-B", str(PROJECT_ROOT / "src/main.py"), "--dtb-tdi"],
        cwd=PROJECT_ROOT,
        env=variaveis,
        check=True,
    )
    executar_dbt(execucao, FILE_PROJETOS_SINTETICOS.name, variaveis)


def caminho_versao_ativa(controle: Path) -> Path | None:
    if not controle.exists():
        return None
    versao = loads(controle.read_text(encoding="utf-8"))["versao"]
    if not fullmatch(r"consulta-site-[a-z0-9_-]+", versao):
        raise ValueError("O controle local tem um identificador de versão inválido.")

    ativa = controle.parent / "versoes" / versao
    for caminho in (ativa, ativa / "manifesto.json", ativa / "consulta.duckdb"):
        conferir_caminho(caminho)
    return ativa


def versao_equivalente(ativa: Path | None, candidata: Path) -> str | None:
    if ativa is None:
        return None
    versao = ativa.name
    manifesto_ativo = loads((ativa / "manifesto.json").read_text(encoding="utf-8"))
    manifesto_novo = loads((candidata / "manifesto.json").read_text(encoding="utf-8"))
    banco_ativo = ativa / "consulta.duckdb"
    if (
        manifesto_ativo["versao"] != versao
        or sha256(banco_ativo) != manifesto_ativo["sha256"]
    ):
        raise ValueError("O manifesto ou o hash da versão ativa diverge do controle.")
    campos = ("fontes", "tabelas_core", "sha256_codigo")
    if any(manifesto_ativo.get(campo) != manifesto_novo[campo] for campo in campos):
        return None

    entradas_ativas, entradas_novas = (
        {
            nome: hash_
            for nome, hash_ in dados["sha256_entradas"].items()
            if nome != "core.duckdb"
        }
        for dados in (manifesto_ativo, manifesto_novo)
    )
    if entradas_ativas != entradas_novas:
        return None

    tabelas, tipos = ler_core(candidata / "consulta.duckdb")
    try:
        conferir_base(banco_ativo, tabelas, tipos)
    except AssertionError:
        return None
    return versao


def publicar_controle(provisorio: Path, controle: Path, versao: Path) -> None:
    caminho = versao.relative_to(controle.parent)
    provisorio.write_text(
        dumps(
            {
                "versao": versao.name,
                "banco": (caminho / "consulta.duckdb").as_posix(),
                "manifesto": (caminho / "manifesto.json").as_posix(),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    provisorio.replace(controle)


def atualizar_real(raiz: Path) -> None:
    if raiz.resolve() != DATA_DIR.resolve():
        raise ValueError("Use --raiz data para a demonstração real local.")
    work = DATA_DIR / "work"
    controle = work / "demo-real-atual.json"
    for caminho in (work, controle, FILE_PROJETOS_REAIS, FILE_PLANILHA_IA):
        conferir_caminho(caminho)
    if not FILE_PLANILHA_IA.is_file():
        raise ValueError(
            f"A geração da demo real requer data/raw/{FILE_PLANILHA_IA.name}."
        )
    aprovados = loads(
        (PROJECT_ROOT / "aplicacao/fontes_publicas.json").read_text(encoding="utf-8")
    )["sha256_processados"]
    nomes_oficiais = ("dtb_municipios.parquet", "taxa_distorcao.parquet")
    work.mkdir(exist_ok=True)
    hash_planilha = sha256(FILE_PLANILHA_IA)
    codigo = hashes_do_codigo()
    with TemporaryDirectory(prefix="build-real-", dir=work) as pasta:
        execucao = Path(pasta)
        processed = execucao / "processed"
        processed.mkdir()
        for nome in nomes_oficiais:
            origem = DEFAULT_PROCESSED_DIR / nome
            conferir_caminho(origem)
            copyfile(origem, processed / nome)
            if sha256(processed / nome) != aprovados[nome]:
                raise ValueError(
                    f"Parquet divergente do manifesto: {nome}. Regenere o acervo público."
                )
        projetos = processed / FILE_PROJETOS_REAIS.name
        dtb = read_parquet(processed / nomes_oficiais[0])
        ler_projetos_reais(FILE_PLANILHA_IA, dtb).to_parquet(projetos, index=False)
        executar_dbt(execucao, projetos.name, variaveis_base())
        versao = work / execucao.name.replace("build-real-", "consulta-real-", 1)
        candidata = execucao / versao.name
        gravar_base(
            execucao / "core.duckdb",
            candidata,
            projetos,
            [FILE_PLANILHA_IA, *(processed / nome for nome in nomes_oficiais)],
            privado=True,
        )
        if sha256(FILE_PLANILHA_IA) != hash_planilha or hashes_do_codigo() != codigo:
            raise ValueError(
                "A planilha ou o código mudou durante a atualização da demo real."
            )
        # A base usa seu próprio snapshot. O controle só avança quando ambos os arquivos estão prontos.
        candidata.rename(versao)
        projetos.replace(FILE_PROJETOS_REAIS)
        publicar_controle(execucao / "atual.json", controle, versao)
    print(f"Demonstração real atualizada: {versao.name}")


def atualizar(
    raiz: Path, ambiente: str, *, fontes_do_repositorio: bool = False
) -> None:
    if fontes_do_repositorio and ambiente != "publico":
        raise ValueError("Use --fontes-do-repositorio somente com --ambiente publico.")
    if ambiente == "privado":
        atualizar_real(raiz)
        return
    planilhas, destino = configurar(
        raiz,
        ambiente,
        FONTES,
        fontes_publicas=DEFAULT_RAW_DIR if fontes_do_repositorio else None,
    )
    execucoes, versoes = destino / "execucoes", destino / "versoes"
    controle = destino / "atual.json"
    for caminho in (versoes, controle):
        conferir_caminho(caminho)
    ativa = caminho_versao_ativa(controle)
    codigo = hashes_do_codigo()
    versoes.mkdir(parents=True, exist_ok=True)
    execucoes.mkdir(parents=True, exist_ok=True)
    execucao = Path(mkdtemp(prefix="build-", dir=execucoes))
    print(f"Pasta da execução: {execucao}", flush=True)
    executar_build(planilhas, execucao)
    nome_projetos = FILE_PROJETOS_SINTETICOS.name
    hash_cenarios = sha256(execucao / "processed" / nome_projetos)
    gravar_perfil(execucao, execucao / "qualidade")

    versao = f"consulta-site-{execucao.name.removeprefix('build-')}"
    candidata = execucao / versao
    preparar_base(execucao, candidata)
    manifesto = loads((candidata / "manifesto.json").read_text(encoding="utf-8"))
    if manifesto["sha256_codigo"] != codigo:
        raise ValueError("O código mudou durante a atualização da base de consulta.")
    if manifesto["sha256_entradas"][nome_projetos] != hash_cenarios:
        raise ValueError(
            "O extrato de projetos mudou entre a preparação e a geração da base."
        )

    equivalente = versao_equivalente(ativa, candidata)
    if equivalente is not None:
        print(f"Versão ativa reaproveitada: {equivalente}")
        return

    publicada = candidata.rename(versoes / versao)
    publicar_controle(execucao / "atual.json", controle, publicada)
    print(f"Versão ativa atualizada: {versao}")


if __name__ == "__main__":
    parser = ArgumentParser(
        description="Gera a demonstração sintética ou a demonstração real local."
    )
    parser.add_argument(
        "--ambiente",
        choices=AMBIENTES,
        required=True,
        help="Recorte de fontes e destinos.",
    )
    parser.add_argument(
        "--raiz",
        type=Path,
        required=True,
        help="Pasta que contém publico/. Para a base real, use data.",
    )
    parser.add_argument(
        "--fontes-do-repositorio",
        action="store_true",
        help="Lê as planilhas públicas esperadas diretamente de data/raw/.",
    )
    args = parser.parse_args()
    try:
        atualizar(
            args.raiz,
            args.ambiente,
            fontes_do_repositorio=args.fontes_do_repositorio,
        )
    except ValueError as erro:
        parser.error(str(erro))
