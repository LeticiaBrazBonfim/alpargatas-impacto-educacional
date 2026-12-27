"""API de leitura da aplicação acadêmica de análise municipal."""

from functools import cache
from hashlib import file_digest
from ipaddress import ip_address
from json import loads
from os import environ
from pathlib import Path
from time import perf_counter
from typing import Annotated, Literal

import duckdb
from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

RAIZ = Path(__file__).resolve().parent
WORK = (RAIZ.parent / "data/work").resolve()
MODO = environ.get("ALPARGATAS_MODO", "sintetica")


def banco_do_controle(caminho: Path) -> Path:
    controle = loads(caminho.read_text(encoding="utf-8"))
    return (caminho.parent / controle["banco"]).resolve()


def selecionar_banco() -> Path:
    if MODO not in {"sintetica", "real"}:
        raise RuntimeError("Modo inválido. Use sintetica ou real.")
    if MODO == "real" and environ.get("VERCEL"):
        raise RuntimeError("A demonstração real é exclusiva da execução local.")
    configurado = environ.get("ALPARGATAS_DUCKDB")
    if configurado:
        banco = Path(configurado).resolve()
        if banco.suffix == ".json":
            banco = banco_do_controle(banco)
    elif MODO == "real":
        banco = banco_do_controle(WORK / "demo-real-atual.json")
    else:
        banco = (RAIZ / "pacote/consulta.duckdb").resolve()
    real_local = banco.parent.parent == WORK and banco.parent.name.startswith(
        "consulta-real-"
    )
    if MODO == "real" and (not real_local or banco.name != "consulta.duckdb"):
        raise RuntimeError(
            "A demonstração real exige a base de consulta local em data/work."
        )
    if MODO == "sintetica" and real_local:
        raise RuntimeError("A demonstração pública exige a base sintética.")
    return banco


BANCO = selecionar_banco()
ETAPA = Literal["ANOS_INICIAIS", "ANOS_FINAIS"]
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
if MODO == "real":
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


@app.middleware("http")
async def restringir_demo_real(request: Request, call_next):
    if MODO == "real":
        try:
            local = (
                request.client is not None
                and ip_address(request.client.host).is_loopback
            )
        except ValueError:
            local = False
        if not local:
            return JSONResponse(
                {"detail": "A base real só está disponível localmente."},
                status_code=403,
            )
    return await call_next(request)


@cache
def metadados_base() -> dict:
    """Confere a integridade do pacote antes da primeira consulta."""
    manifesto = loads(BANCO.with_name("manifesto.json").read_text(encoding="utf-8"))
    with BANCO.open("rb") as entrada:
        if file_digest(entrada, "sha256").hexdigest() != manifesto["sha256"]:
            raise RuntimeError("A base de consulta diverge do manifesto.")
    cenario = manifesto.get("fontes", {}).get("Projetos municipais", {})
    if cenario.get("natureza") != MODO or not cenario.get("edicoes"):
        raise RuntimeError(
            "Gere uma base de consulta que corresponda ao modo selecionado."
        )
    return {
        "versao": manifesto["versao"],
        "cenario_projetos": {
            "natureza": MODO,
            "anos": cenario["edicoes"],
        },
    }


@cache
def consulta(nome: str) -> str:
    return (RAIZ / "consultas" / nome).read_text(encoding="utf-8")


def executar(nome: str, parametros: list) -> list[dict]:
    metadados_base()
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
    metadados = metadados_base()
    anos_cobertos = metadados["cenario_projetos"]["anos"]
    presenca = executar("presenca.sql", [uf, ano, etapa, municipio])
    registro = "simulada" if MODO == "sintetica" else "registrada"
    for linha in presenca:
        linha["estado_presenca"] = (
            "fora_periodo"
            if ano not in anos_cobertos
            else registro
            if linha["tem_registro_projetos"]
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
        **metadados,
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
