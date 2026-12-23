# Impacto Educacional Instituto Alpargatas

O objetivo do projeto é investigar como a distorção idade-série (TDI) evoluiu nos municípios onde o Instituto Alpargatas tem atuação documentada. A análise acompanha os anos anteriores à atuação, os anos com registro e os anos seguintes, conforme a cobertura dos dados. Essa comparação descreve a trajetória dos municípios e serve de ponto de partida para investigar o possível impacto dos projetos. O estudo é acadêmico e independente, desenvolvido a partir da disciplina de Análise de Dados da UFPB.

**Estado atual.** Estamos estruturando a arquitetura do projeto, com foco no pipeline de dados e na API de consulta. O app na Vercel é uma demo de teste. O desenvolvimento do dashboard vem na próxima etapa.

[Abrir a demo](https://alpargatas-impacto-educacional.vercel.app/)

## Visão geral

- **Trajetória da TDI.** Selecione um município e veja a taxa dos anos iniciais ou finais do Ensino Fundamental, com a mediana da UF e a diferença em pontos percentuais.
- **Presença documentada.** Consulte onde e quando há registro público de atuação do Instituto. Cada registro tem um link para a fonte.

![Trajetória da TDI em Campina Grande](docs/imagens/trajetoria.jpg)

[Ver a tela de presença documentada](docs/imagens/presenca.jpg)

## Dados e metodologia

| Fonte | Cobertura | Uso |
| --- | --- | --- |
| [INEP — Distorção idade-série](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/taxas-de-distorcao-idade-serie) | 2019 a 2025 | Taxas oficiais do total municipal para os anos iniciais e finais. |
| [IBGE — Divisão Territorial Brasileira](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/estrutura-territorial/23701-divisao-territorial-brasileira.html?edicao=43194) | Edição de 2024 | Códigos e informações de município e UF. |
| [Extrato público de presença](data/public/projetos_ia_presenca.csv) | 2020 a 2025 | Treze registros de município e ano em sete municípios da PB e de MG. |

A **TDI** é o percentual de matrículas com atraso escolar. A **mediana da UF** usa as taxas municipais disponíveis da mesma UF, ano e etapa, com o mesmo peso por município. Zero observado entra no cálculo. Taxa indisponível ou ausência de linha ficam fora da mediana. Em Campina Grande, nos anos finais de 2025, a TDI foi de **24,7%**, frente à mediana de **20,6%** da Paraíba, uma diferença de **4,1 pontos percentuais**.

Os registros de atuação são contados por município e ano. Entre 2020 e 2025, o extrato documenta 13 de 33.421 chaves de município e ano. Para as demais chaves, o dashboard mostra **sem registro no recorte público**. A edição de TDI de 2019 aparece como **fora do período do extrato** na visão de presença. A análise é descritiva e usa o município como unidade de comparação.

O repositório inclui o extrato de presença e as oito planilhas brutas usadas no build público. As planilhas são cópias das edições indicadas na tabela, com origem e SHA-256 registrados. O pipeline gera os Parquets localmente. As planilhas institucionais e as saídas acadêmicas ficam sob acesso restrito. [Planilhas brutas](data/public/raw/) · [Fontes, edições e hashes](aplicacao/fontes_publicas.json).

## Arquitetura e stack

| Etapa | Como funciona |
| --- | --- |
| Preparação | Python, pandas e PyArrow leem as planilhas e o CSV, conferem chaves municipais e gravam Parquets. |
| Transformação | O dbt Core com dbt-duckdb usa views no staging e materializa fatos e dimensões no DuckDB. |
| Consulta | FastAPI lê o DuckDB em modo somente leitura. O pacote público tem dois fatos, TDI e presença, e duas dimensões, município e ano. |
| Interface | HTML, CSS e JavaScript recebem os resultados da API. A demo é hospedada na Vercel. |

O fato de TDI municipal tem uma linha por **município, ano e etapa**. O fato de presença tem uma linha por **município e ano**. O cruzamento usa código IBGE e ano. A referência da UF é calculada antes de aplicar o filtro de município.

## Pré-requisitos e configuração

Use Git e `uv` com Python 3.12. Os comandos abaixo são para PowerShell.

```powershell
git clone --branch feature/refatoracao-dbt --single-branch https://github.com/LeticiaBrazBonfim/cdn-alpargatas-evasao-escolar.git
Set-Location 'cdn-alpargatas-evasao-escolar'
uv venv .venv --python 3.12
if ($LASTEXITCODE -ne 0) { throw 'Falha ao criar o ambiente.' }
$python = Join-Path (Get-Location).Path '.venv/Scripts/python.exe'
uv pip install --python $python -r requirements.txt -r aplicacao/requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Falha ao instalar as dependências.' }
```

O clone já traz a DTB e as sete planilhas de TDI em [`data/public/raw/`](data/public/raw/). O comando abaixo copia essas planilhas para uma pasta de trabalho separada. O atualizador lê o CSV de presença direto do checkout.

## Execução

### Gerar a base pública

Na raiz e na mesma sessão, execute:

```powershell
$raiz = Join-Path (Get-Location).Path ("data/work/demo-" + [guid]::NewGuid().ToString("N"))
$entradas = Join-Path $raiz 'publico/entradas'
New-Item -ItemType Directory -Path $entradas -ErrorAction Stop | Out-Null
Copy-Item -Path 'data/public/raw/*' -Destination $entradas -ErrorAction Stop
& $python -B 'dbt_transformations/scripts/atualizar_base_consulta.py' --raiz $raiz --ambiente publico
if ($LASTEXITCODE -ne 0) { throw 'Falha ao gerar a base. Confira o log da execução.' }
$base = Join-Path $raiz 'publico/base'
$ativa = Get-Content -LiteralPath (Join-Path $base 'atual.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$env:ALPARGATAS_DUCKDB = Join-Path $base $ativa.banco
```

O atualizador cria uma pasta por execução, prepara os dados, roda os testes dbt e reconcilia chaves e valores da fonte ao core. As versões aprovadas ficam em `publico/base/versoes/`. Uma falha de validação preserva a versão indicada em `atual.json`.

### Executar a aplicação

```powershell
& $python -m uvicorn app:app --app-dir aplicacao --host 127.0.0.1 --port 8000
```

Abra [http://127.0.0.1:8000](http://127.0.0.1:8000). Para consultar outra versão, defina `ALPARGATAS_DUCKDB` com o caminho do banco e mantenha o manifesto correspondente na mesma pasta. A API confere o hash antes de abrir a base.

## Validação e operação

Com o ambiente Python preparado, rode a fixture sintética para conferir chaves, relações, cobertura e casos de TDI e presença. Para verificar a API, use uma base pública aprovada em `ALPARGATAS_DUCKDB` e rode a suíte HTTP em uma cópia de trabalho se quiser preservar o relatório de referência.

```powershell
& $python -B 'dbt_transformations/tests/fixtures/validar.py'
& $python -B 'aplicacao/validar.py'
```

A base pública de referência tem **77.982 linhas de TDI e 13 presenças**. A [validação de PR](.github/workflows/validar-pr.yml) confere os arquivos versionados e roda a fixture. Na API, confira as duas visões, as URLs do extrato e os estados de zero, ausência e indisponibilidade.

O pacote de publicação contém `consulta.duckdb` e `manifesto.json`. Use o empacotador com a versão aprovada e a execução que a gerou para conferir conteúdo, origem e hashes. Se a aplicação falhar, confirme o caminho, o manifesto e a permissão de leitura do DuckDB. Para voltar a uma versão anterior, use o banco e o manifesto da mesma pasta versionada ou restaure o deployment validado na Vercel. [Empacotador e validador do pacote](aplicacao/pacote_publico.py).

## Estrutura do projeto

| Caminho | Conteúdo |
| --- | --- |
| [dbt_transformations/](dbt_transformations/) | Scripts de preparação, modelos dbt e testes. |
| [aplicacao/](aplicacao/) | API, consultas SQL, interface e empacotador. |
| [data/public/](data/public/) | Extrato de presença e planilhas oficiais usadas pelo pipeline. |
| [docs/](docs/) | Capturas do dashboard e evidências de validação. |
