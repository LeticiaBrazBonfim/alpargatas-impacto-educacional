"""Gera os Parquets do acervo a partir das fontes públicas aprovadas."""

from hashlib import file_digest
from json import loads
from pathlib import Path
from tempfile import TemporaryDirectory

import config.paths as pth
from config.ambientes import conferir_caminho
from data_ingestion import ler_dtb, ler_ideb, ler_pib, ler_taxa_distorcao
from data_processing import limpar_colunas_texto_alvo
from gerar_projetos_sinteticos import gerar_projetos_sinteticos
from main import salvar_parquet


def main() -> None:
    raw = pth.DATA_DIR / "raw"
    destino = pth.DATA_DIR / "processed"
    for pasta in (raw, destino):
        conferir_caminho(pasta)

    manifesto = loads(
        (pth.PROJECT_ROOT / "aplicacao/fontes_publicas.json").read_text(
            encoding="utf-8"
        )
    )
    for grupo in ("fontes", "fontes_complementares"):
        for fonte in manifesto[grupo]:
            for nome, hash_esperado in fonte["sha256"].items():
                if Path(nome).name != nome:
                    raise ValueError(f"Nome de arquivo inválido: {nome}")
                arquivo = raw / nome
                conferir_caminho(arquivo)
                with arquivo.open("rb") as entrada:
                    if file_digest(entrada, "sha256").hexdigest() != hash_esperado:
                        raise ValueError(
                            f"A fonte pública diverge do manifesto: {nome}"
                        )

    destino.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=destino.parent) as temporario:
        pasta = Path(temporario)
        dtb = ler_dtb(raw / pth.FILE_DTB.name)
        salvar_parquet(
            limpar_colunas_texto_alvo(
                dtb, ["NOME_UF", "NOME_REGIAO_GEOGRAFICA_IMEDIATA", "NOME_MUNICIPIO"]
            ),
            pasta / pth.FILE_DTB_PROCESSED.name,
        )
        tdi = limpar_colunas_texto_alvo(
            ler_taxa_distorcao([raw / arquivo.name for arquivo in pth.ARQUIVOS_TDI]),
            ["NO_MUNICIPIO", "NO_DEPENDENCIA"],
        )
        salvar_parquet(tdi, pasta / pth.FILE_TDI_PROCESSED.name)
        salvar_parquet(
            gerar_projetos_sinteticos(tdi), pasta / pth.FILE_PROJETOS_SINTETICOS.name
        )
        salvar_parquet(
            limpar_colunas_texto_alvo(
                ler_ideb(raw / pth.FILE_IDEB.name), ["NO_MUNICIPIO", "REDE"]
            ),
            pasta / pth.FILE_IDEB_PROCESSED.name,
        )
        salvar_parquet(
            limpar_colunas_texto_alvo(
                ler_pib(raw / pth.FILE_PIB.name),
                [
                    "NOME_DA_GRANDE_REGIAO",
                    "NOME_DO_MUNICIPIO",
                    "SIGLA_DA_UNIDADE_DA_FEDERACAO",
                ],
            ),
            pasta / pth.FILE_PIB_PROCESSED.name,
        )
        arquivos = sorted(pasta.iterdir())
        for arquivo in arquivos:
            conferir_caminho(destino / arquivo.name)
        for arquivo in arquivos:
            arquivo.replace(destino / arquivo.name)
            print(arquivo.name)


if __name__ == "__main__":
    main()
