from argparse import ArgumentParser
from json import dumps, loads
from os import environ
from pathlib import Path
from re import fullmatch
from shutil import copyfile
from subprocess import run
from sys import executable
from tempfile import mkdtemp

from config.ambientes import AMBIENTES, conferir_caminho, configurar
from config.paths import (
    ARQUIVOS_TDI,
    FILE_DTB,
    FILE_PROJETOS_IA,
    FILE_PROJETOS_PUBLICOS,
    PROJECT_ROOT,
)
from perfil_cobertura import gravar_perfil
from preparar_base_consulta import (
    conferir_base,
    hashes_do_codigo,
    ler_core,
    preparar_base,
    sha256,
)


PROJETO_DBT = PROJECT_ROOT / "dbt_transformations"
MODELOS_PUBLICOS = (
    "+fato_projetos_ia",
    "+fato_taxa_distorcao_municipio",
    "+fato_taxa_distorcao_rede_categoria",
)
FONTES = {
    "publico": (FILE_DTB.name, *(arquivo.name for arquivo in ARQUIVOS_TDI)),
    "privado": (FILE_DTB.name, FILE_PROJETOS_IA.name),
}


def executar_build(planilhas: Path, execucao: Path, ambiente: str) -> None:
    raw = execucao / "raw"
    processed = execucao / "processed"
    perfil = execucao / "profile"
    temporarios = execucao / "tmp"
    for pasta in (raw, processed, perfil, temporarios):
        pasta.mkdir()
    for nome in FONTES[ambiente]:
        copyfile(planilhas / nome, raw / nome)
    copyfile(PROJETO_DBT / "profiles.yml.example", perfil / "profiles.yml")
    variaveis = {
        chave: valor
        for chave, valor in environ.items()
        if not chave.upper().startswith("DBT_")
    }
    variaveis.update(
        DBT_AMBIENTE=ambiente,
        DBT_RAW_DIR=raw.as_posix(),
        DBT_PROCESSED_DIR=processed.as_posix(),
        DBT_DB_DEV_PATH=(execucao / "dev.duckdb").as_posix(),
        DBT_DB_PROD_PATH=(execucao / "core.duckdb").as_posix(),
        DBT_TARGET_PATH=(execucao / "target").as_posix(),
        DBT_LOG_PATH=(execucao / "logs").as_posix(),
        DBT_SEND_ANONYMOUS_USAGE_STATS="false",
        TMP=str(temporarios),
        TEMP=str(temporarios),
        TMPDIR=str(temporarios),
    )
    modos, modelos = (
        (("--dtb-tdi", "--projetos-publicos"), MODELOS_PUBLICOS)
        if ambiente == "publico"
        else (("--projetos-academicos",), ("+fato_projetos_ia_academico",))
    )
    for modo in modos:
        run(
            [executable, "-B", str(PROJETO_DBT / "scripts/main.py"), modo],
            cwd=PROJECT_ROOT,
            env=variaveis,
            check=True,
        )
    run(
        [
            executable,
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
            *modelos,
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


def atualizar(raiz: Path, ambiente: str) -> None:
    planilhas, destino = configurar(raiz, ambiente, FONTES[ambiente])
    execucoes, versoes = destino / "execucoes", destino / "versoes"
    controle = destino / "atual.json"
    if ambiente == "publico":
        for caminho in (versoes, controle, FILE_PROJETOS_PUBLICOS):
            conferir_caminho(caminho)
        ativa = caminho_versao_ativa(controle)
        hash_extrato = sha256(FILE_PROJETOS_PUBLICOS)
        codigo = hashes_do_codigo()
        versoes.mkdir(parents=True, exist_ok=True)
    execucoes.mkdir(parents=True, exist_ok=True)
    execucao = Path(mkdtemp(prefix="build-", dir=execucoes))
    print(f"Pasta da execução: {execucao}", flush=True)
    executar_build(planilhas, execucao, ambiente)
    if ambiente == "privado":
        consulta = execucao / "consulta-academica.duckdb"
        provisoria = execucao / "tmp" / consulta.name
        copyfile(execucao / "core.duckdb", provisoria)
        provisoria.replace(consulta)
        print(f"Base acadêmica local para consulta em modo somente leitura: {consulta}")
        return
    gravar_perfil(execucao, execucao / "qualidade")

    versao = f"consulta-site-{execucao.name.removeprefix('build-')}"
    candidata = execucao / versao
    preparar_base(execucao, candidata)
    manifesto = loads((candidata / "manifesto.json").read_text(encoding="utf-8"))
    if manifesto["sha256_codigo"] != codigo:
        raise ValueError("O código mudou durante a atualização da base de consulta.")
    if manifesto["sha256_entradas"][FILE_PROJETOS_PUBLICOS.name] != hash_extrato:
        raise ValueError(
            "O extrato público mudou entre a preparação e a geração da base."
        )

    equivalente = versao_equivalente(ativa, candidata)
    if equivalente is not None:
        print(f"Versão ativa reaproveitada: {equivalente}")
        return

    candidata.rename(versoes / versao)
    novo_controle = execucao / "atual.json"
    novo_controle.write_text(
        dumps(
            {
                "versao": versao,
                "banco": f"versoes/{versao}/consulta.duckdb",
                "manifesto": f"versoes/{versao}/manifesto.json",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    novo_controle.replace(controle)
    print(f"Versão ativa atualizada: {versao}")


if __name__ == "__main__":
    parser = ArgumentParser(
        description="Gera a base DuckDB no ambiente público ou acadêmico privado."
    )
    parser.add_argument(
        "--ambiente",
        choices=AMBIENTES,
        required=True,
        help="Recorte de fontes e destinos.",
    )
    parser.add_argument(
        "--raiz", type=Path, required=True, help="Pasta que contém publico/ e privado/."
    )
    args = parser.parse_args()
    try:
        atualizar(args.raiz, args.ambiente)
    except ValueError as erro:
        parser.error(str(erro))
