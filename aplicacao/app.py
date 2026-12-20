"""API de leitura da aplicação acadêmica de análise municipal."""

from functools import cache
from hashlib import file_digest
from json import loads
from os import environ
from pathlib import Path
from time import perf_counter
from typing import Annotated, Literal

import duckdb
from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

RAIZ = Path(__file__).resolve().parent
BANCO_PADRAO = (
    RAIZ / "pacote/consulta.duckdb"
    if environ.get("VERCEL") == "1"
    else RAIZ.parent / "data/work/consulta-site-20261219-v1/consulta.duckdb"
)
BANCO = Path(environ.get("ALPARGATAS_DUCKDB", str(BANCO_PADRAO))).resolve()
ETAPA = Literal["ANOS_INICIAIS", "ANOS_FINAIS"]
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@cache
def versao_base() -> str:
    """Confere a integridade do pacote antes da primeira consulta."""
    manifesto = loads(BANCO.with_name("manifesto.json").read_text(encoding="utf-8"))
    with BANCO.open("rb") as entrada:
        if file_digest(entrada, "sha256").hexdigest() != manifesto["sha256"]:
            raise RuntimeError("A base de consulta diverge do manifesto.")
    return manifesto["versao"]


@cache
def consulta(nome: str) -> str:
    return (RAIZ / "consultas" / nome).read_text(encoding="utf-8")


def executar(nome: str, parametros: list) -> list[dict]:
    versao_base()
    with duckdb.connect(str(BANCO), read_only=True, config={"threads": 1}) as banco:
        resultado = banco.execute(consulta(nome), parametros)
        campos = [campo[0] for campo in resultado.description]
        return [dict(zip(campos, linha, strict=True)) for linha in resultado.fetchall()]


def validar_territorio(uf: str, municipio: int | None) -> None:
    if uf not in {linha["sigla_uf"] for linha in executar("ufs.sql", [])}:
        raise HTTPException(status_code=404, detail="UF não encontrada.")
    if municipio is not None:
        municipios = executar("municipios.sql", [uf])
        if not any(linha["id_municipio"] == municipio for linha in municipios):
            raise HTTPException(
                status_code=404, detail="Município fora da UF selecionada."
            )


UF = Annotated[str, Query(pattern=r"^[A-Z]{2}$")]
ANO = Annotated[int, Query(ge=2019, le=2025)]
Municipio = Annotated[int, Query(ge=1000000, le=9999999)]


@app.get("/api/territorios")
def territorios(uf: UF | None = None):
    if uf is None:
        return {"ufs": executar("ufs.sql", [])}
    validar_territorio(uf, None)
    return {"municipios": executar("municipios.sql", [uf])}


@app.get("/api/analise")
def analisar(
    response: Response,
    uf: UF,
    ano: ANO,
    etapa: ETAPA,
    municipio: Municipio | None = None,
):
    inicio = perf_counter()
    validar_territorio(uf, municipio)
    presenca = executar("presenca.sql", [uf, ano, etapa, municipio])
    for linha in presenca:
        linha["estado_presenca"] = (
            "fora_periodo"
            if ano < 2020
            else "documentada"
            if linha["fonte_url"]
            else "sem_registro"
        )
        linha["estado_tdi"] = estado_tdi(linha)
    trajetoria = (
        executar("trajetoria.sql", [uf, etapa, municipio, ano]) if municipio else []
    )
    for linha in trajetoria:
        linha["estado_tdi"] = estado_tdi(linha)
    tempo = (perf_counter() - inicio) * 1000
    response.headers["Cache-Control"] = "no-store"
    response.headers["Server-Timing"] = f"consulta;dur={tempo:.2f}"
    return {
        "versao": versao_base(),
        "presenca": presenca,
        "trajetoria": trajetoria,
    }


def estado_tdi(linha: dict) -> str:
    if not linha["tem_linha_tdi"] or linha["taxa_distorcao"] is None:
        return "indisponivel"
    return "zero_observado" if linha["taxa_distorcao"] == 0 else "observada"


@app.get("/")
def inicio():
    return FileResponse(RAIZ / "web/index.html")


app.mount("/assets", StaticFiles(directory=RAIZ / "web"), name="assets")
