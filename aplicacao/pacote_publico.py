"""Prepara o pacote de publicação a partir de uma versão pública reconciliada."""

from argparse import ArgumentParser
from importlib import import_module
from json import dumps, loads
from pathlib import Path
from shutil import copyfile
from sys import path
from tempfile import TemporaryDirectory

import duckdb
from pandas import read_parquet


PROJETO = Path(__file__).resolve().parent.parent
LISTA = Path(__file__).with_name("fontes_publicas.json")
path.insert(0, str(PROJETO / "dbt_transformations/scripts"))
base = import_module("preparar_base_consulta")
ambientes = import_module("config.ambientes")


def conferir_pasta(pasta: Path, nomes: set[str]) -> None:
    ambientes.conferir_caminho(pasta)
    if ambientes.pertence_ao_ambiente(pasta, "privado"):
        raise ValueError("O pacote deve ficar fora do ambiente privado.")
    if not pasta.is_dir() or {arquivo.name for arquivo in pasta.iterdir()} != nomes:
        raise ValueError("A pasta deve conter exatamente os arquivos permitidos.")
    for nome in nomes:
        arquivo = pasta / nome
        ambientes.conferir_caminho(arquivo)
        if not arquivo.is_file():
            raise ValueError(f"O pacote exige um arquivo regular: {nome}.")


def validar_referencia(referencia: Path, execucao: Path, lista: dict) -> dict:
    conferir_pasta(referencia, set(lista["arquivos_pacote"]))
    manifesto = loads((referencia / "manifesto.json").read_text(encoding="utf-8"))
    if (
        manifesto.get("fontes", {}).get("Projetos municipais", {}).get("natureza")
        != "sintetica"
    ):
        raise ValueError("O pacote público aceita apenas projetos sintéticos.")
    if manifesto.get("versao") != referencia.name:
        raise ValueError("O identificador da referência diverge do manifesto.")

    aprovadas = {
        nome: hash_
        for fonte in lista["fontes"]
        for nome, hash_ in fonte["sha256"].items()
    }
    cenarios = execucao / "processed" / base.FILE_PROJETOS_SINTETICOS.name
    aprovadas[cenarios.name] = lista["sha256_processados"][cenarios.name]
    planilhas = (base.FILE_DTB, *base.ARQUIVOS_TDI)
    entradas = manifesto.get("sha256_entradas", {})
    if (
        set(entradas) != {*aprovadas, "core.duckdb"}
        or {nome: entradas[nome] for nome in aprovadas} != aprovadas
    ):
        raise ValueError("O manifesto não identifica as fontes públicas aprovadas.")

    raw = execucao / "raw"
    conferir_pasta(raw, {arquivo.name for arquivo in planilhas})
    core = execucao / "core.duckdb"
    for arquivo in (cenarios, core):
        ambientes.conferir_caminho(arquivo)
    observadas = {
        arquivo.name: base.sha256(arquivo)
        for arquivo in (cenarios, *(raw / arquivo.name for arquivo in planilhas))
    }
    if observadas != aprovadas or base.sha256(core) != entradas["core.duckdb"]:
        raise ValueError("As entradas locais divergem da procedência registrada.")
    if manifesto.get("sha256_codigo") != base.hashes_do_codigo():
        raise ValueError("O código local diverge do código de geração da base.")

    banco = referencia / "consulta.duckdb"
    if (
        manifesto.get("arquivo") != banco.name
        or manifesto.get("bytes") != banco.stat().st_size
        or manifesto.get("sha256") != base.sha256(banco)
    ):
        raise ValueError("O DuckDB diverge do manifesto de referência.")
    tabelas, tipos = base.ler_core(core)
    fontes = base.validar_recorte(tabelas, read_parquet(cenarios))
    inventario = {
        nome: {
            "linhas": len(dados),
            "chave": base.CHAVES[nome],
            "campos": dict(zip(base.CAMPOS[nome], tipos[nome], strict=True)),
        }
        for nome, dados in tabelas.items()
    }
    if (
        manifesto.get("fontes") != loads(dumps(fontes))
        or manifesto.get("tabelas_core") != inventario
    ):
        raise ValueError("O manifesto diverge da cobertura ou do esquema observado.")
    base.conferir_base(banco, tabelas, tipos)
    return manifesto


def conferir_copia(pacote: Path, referencia: Path, nomes: set[str]) -> None:
    conferir_pasta(pacote, nomes)
    for nome in nomes:
        if base.sha256(pacote / nome) != base.sha256(referencia / nome):
            raise ValueError(
                f"O arquivo {nome} diverge da referência pública validada."
            )


def origem_ativa(controle: Path) -> tuple[Path, Path]:
    ambientes.conferir_caminho(controle)
    atualizador = import_module("atualizar_base_consulta")
    referencia = atualizador.caminho_versao_ativa(controle)
    if referencia is None:
        raise ValueError("Gere a base pública com make build antes de empacotar.")
    nome_execucao = referencia.name.replace("consulta-site-", "build-", 1)
    return referencia, controle.parent / "execucoes" / nome_execucao


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("acao", choices=("gerar", "validar"))
    origem = parser.add_mutually_exclusive_group(required=True)
    origem.add_argument(
        "--controle", type=Path, help="Apontador da base pública ativa."
    )
    origem.add_argument("--referencia", type=Path)
    parser.add_argument("--execucao", type=Path)
    parser.add_argument("--pacote", type=Path, required=True)
    args = parser.parse_args()
    if (args.referencia is None) != (args.execucao is None):
        parser.error("Use --controle ou informe --referencia e --execucao juntos.")
    try:
        referencia, execucao = (
            origem_ativa(args.controle)
            if args.controle is not None
            else (args.referencia, args.execucao)
        )
        lista = loads(LISTA.read_text(encoding="utf-8"))
        nomes = set(lista["arquivos_pacote"])
        pacote = args.pacote
        manifesto = validar_referencia(referencia, execucao, lista)
        if args.acao == "gerar":
            ambientes.conferir_caminho(pacote)
            if ambientes.pertence_ao_ambiente(pacote, "privado") or pacote.exists():
                raise ValueError("Use uma pasta nova fora do ambiente privado.")
            with TemporaryDirectory(prefix=".pacote-", dir=pacote.parent) as pasta:
                provisoria = Path(pasta)
                for nome in nomes:
                    copyfile(referencia / nome, provisoria / nome)
                conferir_copia(provisoria, referencia, nomes)
                provisoria.rename(pacote)
        else:
            if pacote.resolve() == referencia.resolve():
                raise ValueError("Use um pacote separado da versão de referência.")
            conferir_copia(pacote, referencia, nomes)
    except (AssertionError, duckdb.Error, OSError, ValueError) as erro:
        parser.exit(1, f"Pacote reprovado: {erro}\n")
    print(f"Pacote público aprovado: {manifesto['versao']} ({manifesto['sha256']}).")


if __name__ == "__main__":
    main()
