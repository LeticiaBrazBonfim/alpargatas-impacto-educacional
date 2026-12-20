from pathlib import Path


AMBIENTES = ("publico", "privado")


def conferir_caminho(caminho: Path) -> None:
    """Rejeita redirecionamentos antes de ler entradas ou criar saídas."""
    if caminho.resolve() != caminho.absolute() or caminho.is_symlink():
        raise ValueError("Use caminhos diretos, sem links, junções ou '..'.")
    if caminho.is_file() and caminho.stat().st_nlink > 1:
        raise ValueError("Use arquivos próprios do ambiente, sem hard links.")


def pertence_ao_ambiente(caminho: Path, ambiente: str) -> bool:
    return any(parte.casefold() == ambiente for parte in caminho.absolute().parts)


def configurar(raiz: Path, ambiente: str, nomes: tuple[str, ...]) -> tuple[Path, Path]:
    raiz = raiz.absolute()
    conferir_caminho(raiz)
    if any(pertence_ao_ambiente(raiz, modo) for modo in AMBIENTES):
        raise ValueError("A raiz deve conter os ambientes publico e privado.")

    pasta = raiz / ambiente
    entradas, destino = pasta / "entradas", pasta / "base"
    for caminho in (pasta, entradas, destino, destino / "execucoes"):
        conferir_caminho(caminho)
    if not entradas.is_dir() or {item.name for item in entradas.iterdir()} != set(
        nomes
    ):
        raise ValueError(
            f"A pasta de entradas de {ambiente} deve conter somente: "
            + ", ".join(nomes)
        )
    for nome in nomes:
        arquivo = entradas / nome
        conferir_caminho(arquivo)
        if not arquivo.is_file():
            raise ValueError(f"A entrada esperada deve ser um arquivo: {nome}.")
    return entradas, destino


def validar_preparacao(
    raw: Path, processed: Path, ambiente: str, usa_projetos_academicos: bool
) -> None:
    for pasta in (raw, processed):
        conferir_caminho(pasta)
    if ambiente == "privado" or usa_projetos_academicos:
        execucao = raw.absolute().parent
        if (
            ambiente != "privado"
            or raw.name != "raw"
            or processed.absolute() != execucao / "processed"
            or tuple(parte.casefold() for parte in execucao.parts[-4:-1])
            != ("privado", "base", "execucoes")
            or pertence_ao_ambiente(execucao, "publico")
        ):
            raise ValueError(
                "A preparação acadêmica exige uma execução em privado/base/execucoes."
            )
    elif any(pertence_ao_ambiente(pasta, "privado") for pasta in (raw, processed)):
        raise ValueError(
            "A preparação pública exige entradas e saídas fora do ambiente privado."
        )
