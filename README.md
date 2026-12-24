# Impacto Educacional Instituto Alpargatas

O objetivo do projeto é investigar como a distorção idade-série (TDI) evoluiu nos municípios onde o Instituto Alpargatas tem atuação documentada. A análise acompanha os anos anteriores à atuação, os anos com registro e os anos seguintes, conforme a cobertura dos dados. Essa comparação descreve a trajetória dos municípios e serve de ponto de partida para investigar o possível impacto dos projetos. O estudo é acadêmico e independente, desenvolvido a partir da disciplina de Análise de Dados da UFPB.

**Estado atual:** O projeto atualmente esta em fase de estruturação da arquitetura, com foco no pipeline de dados e na API de consulta. O app atualmente público é uma demo de teste. O desenvolvimento do dashboard será a próxima etapa.

[● VISUALIZAR DEMO](https://alpargatas-impacto-educacional.vercel.app/)

## Dashboard --demo

- **Trajetória da TDI.** Selecione um município e veja a taxa dos anos iniciais ou finais do Ensino Fundamental, com a mediana da UF e a diferença em pontos percentuais.
- **Presença documentada.** Consulte onde e quando há registro público de atuação do Instituto. Cada registro tem um link para a fonte.

![Trajetória da TDI em Campina Grande](docs/imagens/trajetoria.jpg)

[Ver a tela de presença documentada](docs/imagens/presenca.jpg)

## Dados e Metodologia

| Fonte | Cobertura | Uso | Arquivos |
| --- | --- | --- | --- |
| [IBGE — DTB complementar](https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/divisao_territorial/2024/) | Edição de 2024 | Detalhamento territorial da mesma edição da DTB. | [Pacote oficial de 2024](https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/divisao_territorial/2024/DTB_2024.zip) |
| [INEP — IDEB dos anos iniciais](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados) | 2005 a 2023 | Contexto educacional usado no estudo original. | [Planilha da edição de 2023](data/raw/IDEB_anos_iniciais_2023.xlsx) |
| [IBGE — PIB dos Municípios](https://www.ibge.gov.br/estatisticas/economicas/contas-nacionais/9088-produto-interno-bruto-dos-municipios.html?t=resultados) | 2010–2023 | Contexto econômico municipal. | [Base 2010–2023](data/raw/PIB_municipios_2010-2023.xlsx) |
| [Geodata BR — malha municipal](https://github.com/tbrugz/geodata-br) | Brasil | Contornos usados no mapa da versão original. | [GeoJSON na fonte](https://github.com/tbrugz/geodata-br/blob/master/geojson/geojs-100-mun.json) · [Licença CC0](https://github.com/tbrugz/geodata-br/blob/master/LICENSE.md) |
| Instituto Alpargatas — registros institucionais | 2020 a 2025 | Registros de projetos e alcance usados no estudo acadêmico. | Acesso restrito |

As planilhas oficiais da [DTB municipal](data/raw/DTB_relatorio_br_municipios_2024.xls), da TDI, do IDEB e do PIB ficam em [`data/raw/`](data/raw/). Os quatro Parquets correspondentes ficam em [`data/processed/`](data/processed/). As pastas também podem conter a base institucional de projetos e seus derivados no ambiente local. O Git versiona somente os arquivos autorizados no manifesto. A demo usa o [CSV de presença pública com as referências](aplicacao/web/fontes-presenca.csv) diretamente da pasta da aplicação. [Manifesto de fontes e hashes](aplicacao/fontes_publicas.json)

## Arquitetura e Stack's

| Etapa | Tecnologias e Função |
| --- | --- |
| Preparação | ![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white) ![PyArrow](https://img.shields.io/badge/PyArrow-245781?logo=apachearrow&logoColor=white) ![openpyxl](https://img.shields.io/badge/openpyxl-217346) ![xlrd](https://img.shields.io/badge/xlrd-217346) ![Apache Parquet](https://img.shields.io/badge/Apache%20Parquet-245781?logo=apacheparquet&logoColor=white)<br>As planilhas e o CSV passam pela conferência de chaves municipais e são preparados em Parquet. |
| Transformação | ![SQL](https://img.shields.io/badge/SQL-376791) ![dbt Core](https://img.shields.io/badge/dbt-Core-E15B3D) ![dbt-duckdb](https://img.shields.io/badge/dbt--duckdb-E15B3D) ![DuckDB](https://img.shields.io/badge/DuckDB-4D4800?logo=duckdb&logoColor=FFE800)<br>O dbt usa views no staging e materializa fatos e dimensões no DuckDB. |
| Consulta | ![FastAPI](https://img.shields.io/badge/FastAPI-00796B?logo=fastapi&logoColor=white) ![Uvicorn](https://img.shields.io/badge/Uvicorn-00796B)<br>A API lê o DuckDB em modo somente leitura. O pacote público tem dois fatos, TDI e presença, e duas dimensões, município e ano. |
| Interface | ![HTML](https://img.shields.io/badge/HTML-C54426?logo=html5&logoColor=white) ![CSS](https://img.shields.io/badge/CSS-663399?logo=css&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-494000?logo=javascript&logoColor=F7DF1E) ![TailAdmin](https://img.shields.io/badge/TailAdmin-465FFF)<br>A interface exibe os resultados da API e usa componentes adaptados do TailAdmin HTML. |
| Ambiente local | ![Git](https://img.shields.io/badge/Git-B63C23?logo=git&logoColor=white) ![uv](https://img.shields.io/badge/uv-6C3FB5?logo=uv&logoColor=white) ![Git Bash](https://img.shields.io/badge/Git%20Bash-235C99)<br>O Git obtém o código, o uv prepara o ambiente Python e o Git Bash executa os comandos do guia. |
| Validação | ![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-1864AB?logo=githubactions&logoColor=white)<br>O workflow valida os arquivos versionados e os contratos com dados sintéticos em cada PR. |
| Hospedagem | ![Vercel](https://img.shields.io/badge/Vercel-000000?logo=vercel&logoColor=white)<br>A Vercel hospeda a demo de teste. |


## Estrutura do Projeto

```text
.
├── .github/
│   ├── scripts/                  # Verificação dos arquivos versionados
│   └── workflows/                # Validação dos pull requests
├── aplicacao/
│   ├── app.py                     # API FastAPI
│   ├── consultas/                 # SQL das visões do dashboard
│   ├── fontes_publicas.json       # Origem e hashes dos dados públicos
│   ├── pacote_publico.py           # Validação e empacotamento da base
│   └── web/                       # HTML, CSS e JavaScript
├── data/
│   ├── raw/                       # Fontes brutas
│   └── processed/                 # Parquets preparados
├── dbt_transformations/
│   ├── scripts/                   # Ingestão, preparação e geração da base
│   ├── models/
│   │   ├── staging/               # Views por fonte
│   │   └── core/                  # Fatos e dimensões no DuckDB
│   └── tests/                     # Testes dbt e dados sintéticos
├── docs/
│   ├── evidencias/                # Registros de validação
│   └── imagens/                   # Capturas do dashboard
├── requirements.txt               # Dependências do pipeline
└── README.md
```

## Pré-requisitos

- Git para Windows, com Git Bash
- `uv` para criar o ambiente com Python 3.12

## Configuração

### 1. Clonar o repositório

Abra o Git Bash e use a mesma sessão para seguir o guia.

```bash
git clone --single-branch https://github.com/LeticiaBrazBonfim/alpargatas-impacto-educacional.git
cd alpargatas-impacto-educacional
```

### 2. Criar o ambiente e instalar as dependências

```bash
python=.venv/Scripts/python.exe
uv venv .venv --python 3.12 &&
  uv pip install --python "$python" -r requirements.txt -r aplicacao/requirements.txt
```

O comando de geração da base copia a DTB municipal e as sete planilhas de TDI para uma pasta de trabalho separada. O atualizador lê o CSV de presença direto do checkout.

## Execução

### Gerar a base pública

```bash
mkdir -p data/work &&
  raiz=$(mktemp -d data/work/demo-XXXXXXXX) &&
  entradas="$raiz/publico/entradas" &&
  mkdir -p "$entradas" &&
  cp data/raw/DTB_relatorio_br_municipios_2024.xls data/raw/TDI_MUNICIPIOS_{2019..2025}.xlsx "$entradas/" &&
  "$python" -B dbt_transformations/scripts/atualizar_base_consulta.py --raiz "$raiz" --ambiente publico &&
  ALPARGATAS_DUCKDB=$("$python" - "$raiz/publico/base" <<'PY'
import json
import sys
from pathlib import Path

base = Path(sys.argv[1])
ativa = json.loads((base / "atual.json").read_text(encoding="utf-8"))
print((base / ativa["banco"]).resolve().as_posix())
PY
  ) &&
  export ALPARGATAS_DUCKDB
```

O atualizador cria uma pasta por execução, prepara os dados, roda os testes dbt e reconcilia chaves e valores da fonte ao core. As versões aprovadas ficam em `publico/base/versoes/`. Uma falha de validação preserva a versão indicada em `atual.json`.

### Executar a aplicação

```bash
"$python" -m uvicorn app:app --app-dir aplicacao --host 127.0.0.1 --port 8000
```

Abra [http://127.0.0.1:8000](http://127.0.0.1:8000). Para voltar ao terminal e rodar as validações, encerre o servidor com `Ctrl+C`. Para consultar outra versão, defina `ALPARGATAS_DUCKDB` com o caminho do banco e mantenha o manifesto correspondente na mesma pasta. A API confere o hash antes de abrir a base.

### Gerar os Parquets públicos

```bash
"$python" -B dbt_transformations/scripts/gerar_parquets_publicos.py
```

O script lê as planilhas oficiais em `data/raw/` e recria os Parquets da DTB municipal, do IDEB, do PIB e da TDI em `data/processed/`. As sete planilhas anuais de TDI são consolidadas em um Parquet.

## Validação e operação

Com o ambiente Python preparado, rode a fixture sintética para conferir chaves, relações, cobertura e casos de TDI e presença. Para verificar a API, use uma base pública aprovada em `ALPARGATAS_DUCKDB` e rode a suíte HTTP em uma cópia de trabalho se quiser preservar o relatório de referência.

```bash
"$python" -B dbt_transformations/tests/fixtures/validar.py
"$python" -B aplicacao/validar.py
```

A base pública de referência tem **77.982 linhas de TDI e 13 presenças**. A [validação de PR](.github/workflows/validar-pr.yml) confere os arquivos versionados e roda a fixture. Na API, confira as duas visões, as URLs do extrato e os estados de zero, ausência e indisponibilidade.

O pacote de publicação contém `consulta.duckdb` e `manifesto.json`. Use o empacotador com a versão aprovada e a execução que a gerou para conferir conteúdo, origem e hashes. Se a aplicação falhar, confirme o caminho, o manifesto e a permissão de leitura do DuckDB. Para voltar a uma versão anterior, use o banco e o manifesto da mesma pasta versionada ou restaure o deployment validado na Vercel. [Empacotador e validador do pacote](aplicacao/pacote_publico.py).
