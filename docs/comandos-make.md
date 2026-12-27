# Comandos do Makefile

Execute os comandos na raiz do repositório. [Requisitos da execução local](../README.md#execução-local).

## Gerar a base pública

**`make run`**

- Gera a base sintética se ainda não houver uma versão ativa em `data/work/demo-local/`.
- Roda a demonstração sintética em `127.0.0.1:8000`.

**`make build`**

- Prepara os dados sintéticos a partir das planilhas públicas.
- Executa `dbt build` e valida a base de consulta DuckDB.
- Registra a versão ativa em `data/work/demo-local/`.

**`make build-parquets`**

- Regenera os cinco Parquets públicos em `data/processed/`.

## Demonstração real em ambiente local

Para gerar a base, use a planilha institucional autorizada `data/raw/projetos-IA_2020-2025.xlsx`. Encerre a demo sintética antes de abrir a real, pois as duas usam a porta 8000.

**`make run-real`**

- Gera a base institucional se ainda não houver uma versão ativa.
- Roda a demonstração institucional em `127.0.0.1:8000`.

**`make build-real`**

- Prepara o extrato institucional e executa `dbt build`.
- Grava o extrato em `data/processed/` e registra a base validada em `data/work/demo-real-atual.json`.

## Validação e operação

**`make test`**

- Gera a base sintética se ainda não houver uma versão ativa.
- Testa a API sintética e grava `data/work/validacao-api-sintetica.json`.

**`make test-real`**

- Gera a base institucional se ainda não houver uma versão ativa.
- Testa a API institucional e grava `data/work/validacao-api-real.json`.

**`make test-dbt`**

- Roda os modelos e testes do dbt com dados de exemplo.
- Confere as consultas do painel e grava a evidência em `data/work/`.

**`make check-files`**

- Confere os arquivos permitidos e os hashes dos dados públicos no índice do Git.

**`make ci`**

- Roda `make check-files`.
- No GitHub Actions, instala as dependências de teste pelo alvo interno `install-ci-deps`.
- Roda `make test-dbt`.

## Pacote público

**`make package`**

- Gera a base sintética se ainda não houver uma versão ativa.
- Valida a procedência da base ativa.
- Copia o DuckDB e o manifesto para `aplicacao/pacote/`, que deve ser uma pasta nova.

**`make check-package`**

- Valida a base sintética ativa.
- Confere o conteúdo e os hashes do pacote existente.

Após mudar as fontes ou o pipeline, rode `make build` antes de empacotar. Para usar outro destino, passe o mesmo caminho aos dois comandos.

1. Gere o pacote na nova pasta.

   ```text
   make package PACOTE=data/work/novo-pacote
   ```

2. Valide o pacote na mesma pasta.

   ```text
   make check-package PACOTE=data/work/novo-pacote
   ```
