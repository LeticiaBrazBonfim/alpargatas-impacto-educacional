"""Reprova caminhos e tipos incompatíveis com a árvore pública de um PR."""

from hashlib import sha256
from json import dumps, loads
from pathlib import PurePosixPath
from subprocess import check_output


PASTAS_LOCAIS = {
    ".venv",
    "venv",
    "dbt-env",
    ".runtime",
    "__pycache__",
    "dbt_packages",
    "target",
    "logs",
    "compiled",
    ".vercel",
    "privado",
}
EXTENSOES_RESTRITAS = {
    ".xls",
    ".xlsx",
    ".xlsm",
    ".xlsb",
    ".ods",
    ".parquet",
    ".duckdb",
    ".wal",
    ".db",
    ".sqlite",
    ".sqlite3",
    ".ipynb",
    ".pdf",
    ".zip",
    ".7z",
    ".rar",
    ".tar",
    ".gz",
    ".pem",
    ".key",
    ".p12",
    ".pfx",
    ".pyc",
}


def regra(caminho: str, modo: str, arquivos_publicos: dict[str, str]) -> str | None:
    if modo not in {"100644", "100755"}:
        return "Somente arquivos regulares podem ser versionados."
    arquivo = PurePosixPath(caminho.casefold())
    if arquivo.name in {
        "projetos-ia_2020-2025.xlsx",
        "projetos_ia_2020-2025.xlsx",
        "projetos_reais.parquet",
    }:
        return "Fonte institucional ou extrato real de uso local."
    if arquivo.parts[0] == "data":
        if caminho in arquivos_publicos:
            return None
        return (
            "A pasta data admite somente os arquivos públicos declarados no manifesto."
        )
    if set(arquivo.parts[:-1]) & PASTAS_LOCAIS or arquivo.parts[:2] == (
        "aplicacao",
        "pacote",
    ):
        return "Artefato local ou de publicação."
    nome = arquivo.name
    if nome in {"fontes-presenca.csv", "projetos_ia_presenca.csv"}:
        return "Extrato de presença real removido da demonstração."
    if nome in {"profiles.yml", ".git-credentials", ".netrc", ".pypirc"} or (
        caminho != ".env.example"
        and (nome == ".env" or nome.endswith(".env") or nome.startswith(".env."))
    ):
        return "Configuração local ou arquivo de credenciais."
    if arquivo.suffix in EXTENSOES_RESTRITAS or nome.endswith(
        (".db-wal", ".sqlite-wal", ".duckdb-wal")
    ):
        return "Tipo de arquivo fora da árvore pública revisada."
    return None


def main() -> int:
    indice = check_output(["git", "ls-files", "--stage", "-z"])
    entradas = indice.split(b"\0")[:-1]
    if not entradas:
        print("A verificação exige um índice Git com arquivos.")
        return 1

    manifesto = loads(check_output(["git", "show", ":aplicacao/fontes_publicas.json"]))
    arquivos_publicos = {
        f"data/raw/{nome}": hash_esperado
        for grupo in ("fontes", "fontes_complementares")
        for fonte in manifesto[grupo]
        for nome, hash_esperado in fonte["sha256"].items()
        if PurePosixPath(nome).name == nome and nome.endswith((".xls", ".xlsx"))
    }
    arquivos_publicos.update(
        {
            f"data/processed/{nome}": hash_esperado
            for nome, hash_esperado in manifesto["sha256_processados"].items()
            if PurePosixPath(nome).name == nome and nome.endswith(".parquet")
        }
    )

    falhas = 0
    ausentes = set(arquivos_publicos)
    for entrada in entradas:
        metadados, bruto = entrada.split(b"\t", 1)
        modo, objeto, _ = metadados.decode("ascii").split()
        caminho = bruto.decode("utf-8", errors="surrogateescape")
        ausentes.discard(caminho)
        motivo = regra(caminho, modo, arquivos_publicos)
        if motivo is None and caminho in arquivos_publicos:
            conteudo = check_output(["git", "cat-file", "blob", objeto])
            if sha256(conteudo).hexdigest() != arquivos_publicos[caminho]:
                motivo = "O arquivo público diverge do SHA-256 no manifesto de fontes."
        if motivo:
            # Mantém nomes com quebras de linha em uma única mensagem.
            print(f"{motivo} {dumps(caminho)}")
            falhas += 1
    for caminho in sorted(ausentes):
        print(f"Arquivo público declarado no manifesto está ausente. {dumps(caminho)}")
    if falhas or ausentes:
        return 1
    print(f"Arquivos versionados aprovados: {len(entradas)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
