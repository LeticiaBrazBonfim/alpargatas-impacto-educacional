"""Prepara a base da demonstração local e inicia o painel ou a suíte HTTP."""

import sys
from argparse import ArgumentParser
from os import environ
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

import uvicorn

from validar import main as validar_api

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "dbt_transformations/scripts")
)

from atualizar_base_consulta import FONTES, atualizar, caminho_versao_ativa
from config.ambientes import conferir_caminho
from config.paths import DATA_DIR, DEFAULT_RAW_DIR, FILE_PLANILHA_IA


def banco_sintetico(regerar: bool) -> Path:
    raiz = DATA_DIR / "work/demo-local"
    entradas = raiz / "publico/entradas"
    controle = raiz / "publico/base/atual.json"
    conferir_caminho(controle)
    ativa = caminho_versao_ativa(controle)
    if regerar or ativa is None:
        conferir_caminho(entradas)
        entradas.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix="fontes-", dir=raiz) as pasta:
            copia = Path(pasta)
            for nome in FONTES:
                origem, destino = DEFAULT_RAW_DIR / nome, entradas / nome
                conferir_caminho(origem)
                conferir_caminho(destino)
                copyfile(origem, copia / nome)
            for nome in FONTES:
                (copia / nome).replace(entradas / nome)

        atualizar(raiz, "publico")
        ativa = caminho_versao_ativa(controle)
        if ativa is None:
            raise ValueError("O build não registrou uma base de consulta ativa.")
    return ativa / "consulta.duckdb"


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--real", action="store_true", help="Executa a demo institucional local."
    )
    parser.add_argument(
        "--regerar", action="store_true", help="Gera a base a partir das fontes."
    )
    parser.add_argument(
        "--validar", action="store_true", help="Executa a suíte HTTP da API."
    )
    args = parser.parse_args()

    try:
        if args.real:
            controle = DATA_DIR / "work/demo-real-atual.json"
            conferir_caminho(controle)
            if args.regerar or not controle.is_file():
                conferir_caminho(FILE_PLANILHA_IA)
                if not FILE_PLANILHA_IA.is_file():
                    parser.error(
                        f"A geração da demo real requer data/raw/{FILE_PLANILHA_IA.name}."
                    )
                atualizar(DATA_DIR, "privado")
            environ["ALPARGATAS_MODO"] = "real"
            environ.pop("ALPARGATAS_DUCKDB", None)
        else:
            environ["ALPARGATAS_MODO"] = "sintetica"
            environ["ALPARGATAS_DUCKDB"] = str(banco_sintetico(args.regerar))
    except (FileNotFoundError, ValueError) as erro:
        parser.error(str(erro))

    if args.validar:
        validar_api()
    else:
        uvicorn.run("app:app", host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
