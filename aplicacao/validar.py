"""Valida a API local com a base de consulta e registra a evidência da S05-T01."""

import csv
import json
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BASE = "http://127.0.0.1:8765"


def obter(caminho):
    inicio = time.perf_counter()
    try:
        with urllib.request.urlopen(BASE + caminho, timeout=15) as resposta:
            return (
                resposta.status,
                resposta.read(),
                round((time.perf_counter() - inicio) * 1000, 2),
            )
    except urllib.error.HTTPError as erro:
        return erro.code, erro.read(), round((time.perf_counter() - inicio) * 1000, 2)


def consultar(caminho):
    status, corpo, tempo = obter(caminho)
    if status != 200:
        raise RuntimeError(f"Falha HTTP {status} em {caminho}")
    return json.loads(corpo), tempo


def normalizar(texto):
    return "".join(
        letra
        for letra in unicodedata.normalize("NFD", texto.upper())
        if unicodedata.category(letra) != "Mn"
    )


def validar():
    ufs, _ = consultar("/api/territorios")
    assert len(ufs["ufs"]) == 27
    pb, _ = consultar("/api/territorios?uf=PB")
    assert len(pb["municipios"]) == 223
    caso, tempo = consultar(
        "/api/analise?uf=PB&municipio=2504009&ano=2025&etapa=ANOS_FINAIS"
    )
    linha = caso["trajetoria"][-1]
    assert linha["ano"] == 2025
    assert abs(linha["taxa_distorcao"] - 24.7) < 1e-8
    assert abs(linha["mediana_uf"] - 20.6) < 1e-8
    assert abs(linha["diferenca_pp"] - 4.1) < 1e-8
    assert linha["municipios_com_tdi"] == 223
    assert caso["presenca"][0]["estado_presenca"] == "documentada"
    assert caso["presenca"][0]["fonte_url"].startswith("https://")
    assert len(caso["trajetoria"]) == 7

    al, _ = consultar("/api/territorios?uf=AL")
    jacare = next(
        item["id_municipio"]
        for item in al["municipios"]
        if normalizar(item["nome_municipio"]) == "JACARE DOS HOMENS"
    )
    zero, _ = consultar(
        f"/api/analise?uf=AL&municipio={jacare}&ano=2025&etapa=ANOS_FINAIS"
    )
    assert zero["presenca"][0]["estado_tdi"] == "zero_observado"
    assert zero["trajetoria"][-1]["taxa_distorcao"] == 0
    fora, _ = consultar(
        "/api/analise?uf=PB&municipio=2504009&ano=2019&etapa=ANOS_FINAIS"
    )
    assert fora["presenca"][0]["estado_presenca"] == "fora_periodo"
    sem, _ = consultar(
        "/api/analise?uf=PB&municipio=2500106&ano=2025&etapa=ANOS_FINAIS"
    )
    assert sem["presenca"][0]["estado_presenca"] == "sem_registro"
    todos, _ = consultar("/api/analise?uf=PB&ano=2025&etapa=ANOS_INICIAIS")
    with (RAIZ / "data/public/projetos_ia_presenca.csv").open(
        encoding="utf-8-sig", newline=""
    ) as entrada:
        fontes = list(csv.DictReader(entrada))
    esperadas = [
        item for item in fontes if item["sigla_uf"] == "PB" and item["ano"] == "2025"
    ]
    assert sum(
        item["estado_presenca"] == "documentada" for item in todos["presenca"]
    ) == len(esperadas)

    verificacoes = {}
    for caminho, esperado in [
        ("/api/analise?uf=PB&ano=2026&etapa=ANOS_FINAIS", 422),
        ("/api/analise?uf=PB&municipio=2703305&ano=2025&etapa=ANOS_FINAIS", 404),
        ("/api/analise?uf=PB&ano=2025&etapa=INVALIDA", 422),
        ("/assets/consulta.duckdb", 404),
        ("/assets/manifesto.json", 404),
    ]:
        status, _, _ = obter(caminho)
        assert status == esperado, (caminho, status, esperado)
        verificacoes[caminho] = status
    return {
        "status": "aprovado",
        "versao": caso["versao"],
        "ufs": len(ufs["ufs"]),
        "municipios_pb": len(pb["municipios"]),
        "campina_grande_2025_anos_finais": linha,
        "serie_anos": len(caso["trajetoria"]),
        "consulta_http_ms": tempo,
        "zero_jacare_dos_homens": {"ano": 2025, "etapa": "ANOS_FINAIS", "taxa": 0},
        "presenca_sem_registro_e_fora_periodo": "aprovado",
        "validacoes_http": verificacoes,
    }


def main():
    processo = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app:app",
            "--app-dir",
            "aplicacao",
            "--host",
            "127.0.0.1",
            "--port",
            "8765",
        ],
        cwd=RAIZ,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    try:
        for _ in range(100):
            if processo.poll() is not None:
                raise RuntimeError(processo.stderr.read().decode(errors="replace"))
            try:
                obter("/")
                break
            except (OSError, urllib.error.URLError):
                time.sleep(0.1)
        else:
            raise RuntimeError("Servidor não iniciou.")
        resultado = validar()
        destino = RAIZ / "docs/evidencias/s05-t01-api.json"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(
            json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Validação aprovada. Evidência em {destino.relative_to(RAIZ)}")
    finally:
        processo.terminate()
        processo.wait(timeout=10)


if __name__ == "__main__":
    main()
