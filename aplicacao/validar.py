"""Valida a API local com a base de consulta e registra a evidência da demonstração."""

import json
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from os import environ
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
    modo = environ.get("ALPARGATAS_MODO", "sintetica")
    anos = list(range(2019 if modo == "sintetica" else 2020, 2026))
    assert caso["cenario_projetos"] == {"natureza": modo, "anos": anos}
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
    assert (fora["presenca"][0]["estado_presenca"] == "fora_periodo") == (
        modo == "real"
    )
    campos = ("nr_projetos", "nr_instituicoes", "nr_beneficiados")
    estado = "registrada" if modo == "real" else "simulada"
    contagem = {}
    for ano in anos:
        iniciais, _ = consultar(f"/api/analise?uf=PB&ano={ano}&etapa=ANOS_INICIAIS")
        finais, _ = consultar(f"/api/analise?uf=PB&ano={ano}&etapa=ANOS_FINAIS")
        assert len(iniciais["presenca"]) == len(finais["presenca"]) == 223
        linhas = 0
        for primeiro, segundo in zip(
            iniciais["presenca"], finais["presenca"], strict=True
        ):
            assert primeiro["id_municipio"] == segundo["id_municipio"]
            numeros = [primeiro[c] for c in campos]
            assert numeros == [segundo[c] for c in campos]
            assert primeiro["estado_presenca"] == segundo["estado_presenca"]
            if primeiro["estado_presenca"] == estado:
                assert all(type(v) is int and v >= 0 for v in numeros)
                linhas += 1
            else:
                assert numeros == [None, None, None]
        assert linhas > 0
        contagem[ano] = linhas

    status, html, _ = obter("/")
    assert status == 200
    assert "Projetos".encode() in html
    assert "Beneficiados".encode() in html
    status, js, _ = obter("/assets/app.js")
    assert status == 200 and "anomalias implantadas".encode() in js
    assert "Demonstração real local".encode() in js

    verificacoes = {}
    for caminho, esperado in [
        ("/api/analise?uf=PB&ano=2026&etapa=ANOS_FINAIS", 422),
        ("/api/analise?uf=PB&municipio=2703305&ano=2025&etapa=ANOS_FINAIS", 404),
        ("/api/analise?uf=PB&ano=2025&etapa=INVALIDA", 422),
        ("/assets/consulta.duckdb", 404),
        ("/assets/manifesto.json", 404),
        ("/assets/fontes-presenca.csv", 404),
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
        "modo": modo,
        "edicoes_verificadas": list(contagem),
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
        pasta = RAIZ / "data/work"
        destino = pasta / f"validacao-api-{resultado['modo']}.json"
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
