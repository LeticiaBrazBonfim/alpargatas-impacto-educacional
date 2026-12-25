"""Executa o build dimensional e as consultas da aplicação com Parquets sintéticos."""

from importlib import import_module
from json import dumps, loads
from os import environ
from pathlib import Path
from shutil import copyfile
from subprocess import run
from sys import executable, path
from tempfile import mkdtemp
from unittest.mock import patch

import duckdb
import pandas as pd
from fastapi import Response


FIXTURES = Path(__file__).resolve().parent
DBT = FIXTURES.parents[1]
PROJETO = DBT.parent
MODELOS = (
    "+fato_projetos",
    "+fato_taxa_distorcao_municipio",
    "+fato_taxa_distorcao_rede_categoria",
)


def build(execucao: Path) -> int:
    processed = execucao / "processed"
    processed.mkdir()
    for fonte in ("dtb_municipios", "taxa_distorcao", "projetos_sinteticos"):
        dados = pd.read_csv(FIXTURES / f"{fonte}.csv")
        dados.to_parquet(processed / f"{fonte}.parquet", index=False)

    copyfile(DBT / "profiles.yml.example", execucao / "profiles.yml")
    ambiente = {k: v for k, v in environ.items() if not k.upper().startswith("DBT_")}
    ambiente.update(
        DBT_AMBIENTE="publico",
        DBT_PROCESSED_DIR=processed.as_posix(),
        DBT_DB_DEV_PATH=(execucao / "dev.duckdb").as_posix(),
        DBT_DB_PROD_PATH=(execucao / "core.duckdb").as_posix(),
        DBT_TARGET_PATH=(execucao / "target").as_posix(),
        DBT_LOG_PATH=(execucao / "logs").as_posix(),
        DBT_SEND_ANONYMOUS_USAGE_STATS="false",
    )
    run(
        [
            executable,
            "-B",
            "-c",
            "from dbt.cli.main import cli; cli()",
            "build",
            "--project-dir",
            str(DBT),
            "--profiles-dir",
            str(execucao),
            "--target",
            "dev",
            "--no-partial-parse",
            "--indirect-selection",
            "cautious",
            "--select",
            *MODELOS,
        ],
        cwd=execucao,
        env=ambiente,
        check=True,
    )
    resultados = loads(
        (execucao / "target/run_results.json").read_text(encoding="utf-8")
    )
    testes = [r for r in resultados["results"] if r["unique_id"].startswith("test.")]
    assert testes and all(r["status"] == "pass" for r in testes), testes
    return len(testes)


def validar_core(execucao: Path) -> dict:
    from preparar_base_consulta import CHAVES, conferir_base, ler_core, sha256

    tabelas, tipos = ler_core(execucao / "core.duckdb")
    assert tipos == {
        "dim_localidade": ["VARCHAR", "INTEGER", "VARCHAR", "VARCHAR", "VARCHAR"],
        "dim_calendario": ["VARCHAR", "INTEGER"],
        "fato_taxa_distorcao_municipio": ["VARCHAR", "VARCHAR", "VARCHAR", "DOUBLE"],
        "fato_projetos": [
            "VARCHAR",
            "VARCHAR",
            "INTEGER",
            "INTEGER",
            "INTEGER",
            "INTEGER",
        ],
    }, tipos
    for nome, chaves in CHAVES.items():
        assert not tabelas[nome][chaves].isna().any().any(), nome
        assert not tabelas[nome].duplicated(chaves).any(), nome
    local = tabelas["dim_localidade"]
    assert set(zip(local.id_municipio, local.sigla_uf, strict=True)) == {
        (2599001, "PB"),
        (2599002, "PB"),
        (2599003, "PB"),
        (2599004, "PB"),
        (3199001, "MG"),
    }
    assert local.id_municipio.is_unique
    calendario = tabelas["dim_calendario"]
    assert sorted(calendario.ano_referencia) == list(range(2019, 2026))

    tdi = (
        tabelas["fato_taxa_distorcao_municipio"]
        .merge(
            local[["sk_localidade", "id_municipio"]],
            on="sk_localidade",
            validate="many_to_one",
        )
        .merge(calendario, on="sk_calendario", validate="many_to_one")
    )
    assert len(tdi) == len(tabelas["fato_taxa_distorcao_municipio"]) == 14
    taxas = tdi.pivot(
        index=["id_municipio", "ano_referencia"],
        columns="etapa_ensino",
        values="taxa_distorcao",
    )
    pares = {
        chave: tuple(None if pd.isna(v) else v for v in linha)
        for chave, linha in taxas.iterrows()
    }
    assert pares == {
        (2599001, 2019): (40.0, 20.0),
        (2599002, 2019): (60.0, 40.0),
        (2599001, 2020): (30.0, 0.0),
        (2599002, 2020): (50.0, 10.0),
        (2599003, 2020): (70.0, 30.0),
        (2599004, 2020): (None, None),
        (3199001, 2020): (95.0, 99.0),
    }, pares
    projetos = (
        tabelas["fato_projetos"]
        .merge(
            local[["sk_localidade", "id_municipio"]],
            on="sk_localidade",
            validate="many_to_one",
        )
        .merge(calendario, on="sk_calendario", validate="many_to_one")
    )
    assert len(projetos) == len(tabelas["fato_projetos"]) == 2
    assert projetos.ano.eq(projetos.ano_referencia).all()
    medidas = [
        "id_municipio",
        "ano",
        "nr_projetos",
        "nr_instituicoes",
        "nr_beneficiados",
    ]
    assert set(projetos[medidas].itertuples(index=False, name=None)) == {
        (2599001, 2020, 3, 7, 210),
        (3199001, 2020, 2, 4, 180),
    }
    with duckdb.connect(str(execucao / "core.duckdb"), read_only=True) as banco:
        banco.execute("SET schema = 'core'")
        detalhe = banco.table("fato_taxa_distorcao_rede_categoria")
        assert set(
            detalhe.project(
                "categoria_localidade, etapa_ensino, taxa_distorcao"
            ).fetchall()
        ) == {
            ("URBANA", "ANOS_INICIAIS", 80.0),
            ("URBANA", "ANOS_FINAIS", 90.0),
        }
        assert detalhe.count("*").fetchone() == (2,)

    consulta = execucao / "consulta-sintetica.duckdb"
    with duckdb.connect(str(consulta)) as banco:
        banco.execute("CREATE SCHEMA core")
        banco.execute("SET schema = 'core'")
        for nome, dados in tabelas.items():
            banco.from_df(dados).create(nome)
    conferir_base(consulta, tabelas, tipos)
    (execucao / "manifesto.json").write_text(
        dumps(
            {
                "versao": "fixture-s07-t02",
                "sha256": sha256(consulta),
                "fontes": {
                    "Projetos municipais": {"natureza": "sintetica", "edicoes": [2020]}
                },
            }
        )
        + "\n",
        encoding="utf-8",
    )
    return {nome: len(dados) for nome, dados in tabelas.items()}


def validar_consultas(execucao: Path) -> dict:
    with patch.dict(
        environ,
        ALPARGATAS_DUCKDB=str(execucao / "consulta-sintetica.duckdb"),
        ALPARGATAS_MODO="sintetica",
    ):
        api = import_module("aplicacao.app")

    resultados = {}
    for etapa, esperados in (
        ("ANOS_INICIAIS", [(20.0, 30.0, 2, 2), (0.0, 10.0, 3, 4)]),
        ("ANOS_FINAIS", [(40.0, 50.0, 2, 2), (30.0, 50.0, 3, 4)]),
    ):
        municipio = api.analisar(Response(), "PB", 2020, etapa, 2599001)
        serie = municipio["trajetoria"]
        assert [r["ano"] for r in serie] == [2019, 2020]
        assert [r["tem_projeto"] for r in serie] == [False, True]
        assert municipio["cenario_projetos"] == {
            "natureza": "sintetica",
            "anos": [2020],
        }
        assert [
            (
                r["taxa_distorcao"],
                r["mediana_uf"],
                r["municipios_com_tdi"],
                r["municipios_edicao"],
            )
            for r in serie
        ] == esperados
        assert [r["diferenca_pp"] for r in serie] == [
            taxa - mediana for taxa, mediana, _, _ in esperados
        ]
        presenca = api.analisar(Response(), "PB", 2020, etapa)["presenca"]
        assert len(presenca) == 4
        caso = next(linha for linha in presenca if linha["id_municipio"] == 2599001)
        assert [
            caso[c] for c in ("nr_projetos", "nr_instituicoes", "nr_beneficiados")
        ] == [3, 7, 210]
        assert {
            linha["id_municipio"]: (linha["estado_presenca"], linha["estado_tdi"])
            for linha in presenca
        } == {
            2599001: (
                "simulada",
                "zero_observado" if etapa == "ANOS_INICIAIS" else "observada",
            ),
            2599002: ("sem_registro", "observada"),
            2599003: ("sem_registro", "observada"),
            2599004: ("sem_registro", "indisponivel"),
        }
        antes = api.analisar(Response(), "PB", 2019, etapa)["presenca"]
        assert len(antes) == 4
        assert all(linha["estado_presenca"] == "fora_periodo" for linha in antes)
        assert {
            linha["id_municipio"] for linha in antes if not linha["tem_linha_tdi"]
        } == {2599003, 2599004}
        assert not next(linha for linha in antes if linha["id_municipio"] == 2599004)[
            "tem_linha_tdi"
        ]
        assert next(linha for linha in presenca if linha["id_municipio"] == 2599004)[
            "tem_linha_tdi"
        ]
        resultados[etapa] = serie
    return resultados


def validar_selecao() -> None:
    from gerar_projetos_sinteticos import gerar_projetos_sinteticos

    series = {
        2599001: [32, 31, 20, 20.5],
        2599002: [32, 31, 20, 30],
        2599003: [32, 31, 20, None],
        2599004: [32, 31, 28, 27],
        2599005: [32, 31, 28, 27],
        2599006: [32, 31, 28, 27],
        2599007: [32, 31, 28, 27],
    }
    tdi = pd.DataFrame(
        {
            "CO_MUNICIPIO": codigo,
            "SG_UF": "PB",
            "NU_ANO_CENSO": ano,
            "NO_CATEGORIA": "Total",
            "NO_DEPENDENCIA": "TOTAL",
            "FUN_AI_CAT_0": taxa,
            "FUN_AF_CAT_0": taxa,
        }
        for codigo, taxas in series.items()
        for ano, taxa in enumerate(taxas, 2019)
    )
    gerados = gerar_projetos_sinteticos(tdi)
    assert list(
        gerados[["id_municipio", "ano"]].itertuples(index=False, name=None)
    ) == [(2599001, 2020)]
    assert (gerados["nr_beneficiados"] >= gerados["nr_instituicoes"]).all()
    assert (gerados["nr_instituicoes"] >= gerados["nr_projetos"]).all()
    embaralhado = tdi.sample(frac=1, random_state=42)
    assert gerar_projetos_sinteticos(tdi).equals(gerar_projetos_sinteticos(embaralhado))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Execute a validação com as asserções habilitadas.")
    path[:0] = [str(PROJETO), str(PROJETO / "src"), str(DBT / "scripts")]
    pasta = PROJETO / "data" / "work"
    pasta.mkdir(parents=True, exist_ok=True)
    execucao = Path(mkdtemp(prefix="s07-t02-", dir=pasta))
    print(f"Execução sintética em {execucao}", flush=True)
    validar_selecao()
    evidencia = {
        "selecao_sintetica_verificada": True,
        "testes_dbt_aprovados": build(execucao),
        "linhas_por_tabela": validar_core(execucao),
        "trajetoria_vila_alfa": validar_consultas(execucao),
        "estados_presenca_e_tdi_verificados": True,
    }
    (execucao / "validacao.json").write_text(
        dumps(evidencia, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Contratos sintéticos aprovados. Evidência em {execucao / 'validacao.json'}")
