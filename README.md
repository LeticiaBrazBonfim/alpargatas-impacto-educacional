# Impacto Educacional Instituto Alpargatas

A demonstração acadêmica explora a evolução da distorção idade-série (TDI) nos municípios brasileiros e oferece uma demonstração sintética e uma demonstração local com os registros do Instituto Alpargatas. O projeto é independente e surgiu na disciplina de Análise de Dados da UFPB.

**Demonstração sintética.** Os quantitativos de projetos, instituições e beneficiados são fictícios e cobrem **2019 a 2025**. As anomalias foram implantadas propositalmente para criar associações favoráveis com quedas da TDI. A TDI do INEP e a referência territorial do IBGE são oficiais.

**Demonstração real local.** Usa os totais informados na planilha institucional de **2020 a 2025**. Em 2019, somente a TDI está disponível. A planilha fica em `data/raw/`, seu Parquet em `data/processed/` e o banco local em `data/work/`.

## Painel de demonstração

- **Trajetória da TDI.** Consulte os anos iniciais ou finais do Ensino Fundamental, a mediana dos municípios da UF e a diferença em pontos percentuais. A linha tracejada marca o ano com projetos.
- **Projetos e alcance.** Veja o número de projetos, instituições e beneficiados por município e ano ao lado da TDI oficial. A interface identifica se os quantitativos são simulados ou informados pela fonte.

## Dados e Metodologia

| Fonte | Cobertura | Uso | Arquivos |
| --- | --- | --- | --- |
| [IBGE — DTB complementar](https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/divisao_territorial/2024/) | Edição de 2024 | Detalhamento territorial da mesma edição da DTB. | [Pacote oficial de 2024](https://geoftp.ibge.gov.br/organizacao_do_territorio/estrutura_territorial/divisao_territorial/2024/DTB_2024.zip) |
| [INEP — TDI municipal](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/taxas-de-distorcao-idade-serie) | 2019 a 2025 | Taxas oficiais do Ensino Fundamental exibidas no painel e usadas na seleção dos cenários. | [Planilhas anuais](data/raw/) |
| [INEP — IDEB dos anos iniciais](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados) | 2005 a 2023 | Contexto educacional usado no estudo original. | [Planilha da edição de 2023](data/raw/IDEB_anos_iniciais_2023.xlsx) |
| [IBGE — PIB dos Municípios](https://www.ibge.gov.br/estatisticas/economicas/contas-nacionais/9088-produto-interno-bruto-dos-municipios.html?t=resultados) | 2010–2023 | Contexto econômico municipal. | [Base 2010–2023](data/raw/PIB_municipios_2010-2023.xlsx) |
| [Geodata BR — malha municipal](https://github.com/tbrugz/geodata-br) | Brasil | Contornos usados no mapa da versão original. | [GeoJSON na fonte](https://github.com/tbrugz/geodata-br/blob/master/geojson/geojs-100-mun.json) · [Licença CC0](https://github.com/tbrugz/geodata-br/blob/master/LICENSE.md) |
| Projetos sintéticos | 2019 a 2025 | Quantitativos fictícios de projetos, instituições e beneficiados, com cenários construídos a partir da TDI. | [Parquet sintético](data/processed/projetos_sinteticos.parquet) |

As planilhas oficiais ficam em [data/raw/](data/raw/). Os Parquets de DTB, TDI, IDEB, PIB e projetos sintéticos ficam em [data/processed/](data/processed/). [Manifesto de fontes e hashes](aplicacao/fontes_publicas.json)

### Como os projetos fictícios foram gerados

O [gerador](src/gerar_projetos_sinteticos.py) usa os agregados oficiais dos anos iniciais e finais em Total/Total. Uma queda elegível tem pelo menos 3 p.p. e supera em pelo menos 3 p.p. a mediana das quedas da mesma UF, na mesma etapa e no mesmo par de anos. Havendo um ano anterior, a queda precisa superar em 2 p.p. a queda anterior. Havendo um ano após a queda, a taxa pode voltar a subir no máximo 1 p.p.

O ano fictício antecede a queda quando há uma edição seguinte. Em 2019, o critério usa a primeira transição disponível. Em 2024, o recorte usa a última transição disponível, sem observação posterior. Em 2025, o registro simulado é contemporâneo à queda de 2024 para 2025. Os municípios selecionados em 2024 são excluídos da seleção de 2025 para evitar reutilizar a mesma queda. São selecionados os três maiores excedentes por UF e ano, quando há casos suficientes.

As contagens são geradas de forma determinística a partir da queda, do código municipal e do ano. O número de instituições cresce com o número de projetos, e o de beneficiados cresce com o de instituições. Em Remígio (PB), por exemplo, a simulação atribui **5 projetos, 8 instituições e 320 beneficiados** a 2022. A TDI oficial dos anos finais caiu de **38,1% em 2022** para **23,0% em 2023** e **21,1% em 2024**.

Os dois extratos têm o mesmo grão e as mesmas colunas. Cada linha contém `id_municipio`, `ano`, `nr_projetos`, `nr_instituicoes` e `nr_beneficiados`. Na demonstração real, as contagens vêm das três colunas de total municipal de cada aba, até o subtotal anual, com identificação por município e UF na DTB. Os números representam o alcance informado, sem comprovação de pessoas ou instituições únicas entre ações. O build sintético registra o critério de cada seleção em `qualidade/cenarios_sinteticos.csv`. Uma avaliação de impacto exigiria um desenho causal.

## Arquitetura e Stack's

| Etapa | Tecnologias e Função |
| --- | --- |
| Preparação | ![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white) ![PyArrow](https://img.shields.io/badge/PyArrow-245781?logo=apachearrow&logoColor=white) ![openpyxl](https://img.shields.io/badge/openpyxl-217346) ![xlrd](https://img.shields.io/badge/xlrd-217346) ![Apache Parquet](https://img.shields.io/badge/Apache%20Parquet-245781?logo=apacheparquet&logoColor=white)<br>As planilhas oficiais são preparadas em Parquet e a TDI alimenta o gerador de projetos fictícios. |
| Transformação | ![SQL](https://img.shields.io/badge/SQL-376791) ![dbt Core](https://img.shields.io/badge/dbt-Core-E15B3D) ![dbt-duckdb](https://img.shields.io/badge/dbt--duckdb-E15B3D) ![DuckDB](https://img.shields.io/badge/DuckDB-4D4800?logo=duckdb&logoColor=FFE800)<br>O dbt usa views no staging e materializa fatos e dimensões no DuckDB. |
| Consulta | ![FastAPI](https://img.shields.io/badge/FastAPI-00796B?logo=fastapi&logoColor=white) ![Uvicorn](https://img.shields.io/badge/Uvicorn-00796B)<br>A API lê o DuckDB em modo somente leitura. O pacote público tem dois fatos, TDI oficial e projetos municipais, e duas dimensões, município e ano. |
| Interface | ![HTML](https://img.shields.io/badge/HTML-C54426?logo=html5&logoColor=white) ![CSS](https://img.shields.io/badge/CSS-663399?logo=css&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-494000?logo=javascript&logoColor=F7DF1E) ![TailAdmin](https://img.shields.io/badge/TailAdmin-465FFF)<br>A interface exibe os resultados da API e usa componentes adaptados do TailAdmin HTML. |
| Ambiente local | ![Git](https://img.shields.io/badge/Git-B63C23?logo=git&logoColor=white) ![uv](https://img.shields.io/badge/uv-6C3FB5?logo=uv&logoColor=white) ![Git Bash](https://img.shields.io/badge/Git%20Bash-235C99)<br>O Git obtém o código, o uv prepara o ambiente Python e o Git Bash executa os comandos do guia. |
| Validação | ![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-1864AB?logo=githubactions&logoColor=white)<br>O workflow valida os arquivos versionados e os contratos com dados sintéticos em cada PR. |
| Hospedagem | ![Vercel](https://img.shields.io/badge/Vercel-000000?logo=vercel&logoColor=white)<br>A Vercel é a hospedagem prevista para a demonstração. |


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
│   ├── processed/                 # Parquets preparados
│   └── work/                      # Bancos e resultados de execução locais
├── dbt_transformations/
│   ├── scripts/                   # Build dbt, reconciliação e base de consulta
│   ├── models/
│   │   ├── staging/               # Views por fonte
│   │   └── core/                  # Fatos e dimensões no DuckDB
│   └── tests/                     # Testes dbt e dados sintéticos
├── src/                           # Leitura e tratamento dos dados brutos em Parquet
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

O comando de geração da base copia a DTB municipal e as sete planilhas de TDI para uma pasta de trabalho separada. O atualizador gera os projetos sintéticos com as mesmas taxas carregadas na base de consulta.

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

### Executar a demonstração real local

Coloque a planilha em `data/raw/projetos-IA_2020-2025.xlsx`. A geração reaproveita os Parquets oficiais de DTB e TDI, atualiza `data/processed/projetos_reais.parquet` e grava o DuckDB em `data/work/`. Se os Parquets oficiais precisarem ser atualizados, execute a geração do acervo descrita abaixo.

O Git ignora explicitamente os dois arquivos institucionais e a pasta `data/work/`. Nos pull requests, o CI confere a lista de dados autorizados e rejeita os nomes conhecidos da planilha e do extrato real.

```bash
"$python" -B dbt_transformations/scripts/atualizar_base_consulta.py --raiz data --ambiente privado &&
  env -u ALPARGATAS_DUCKDB ALPARGATAS_MODO=real "$python" -m uvicorn app:app --app-dir aplicacao --host 127.0.0.1 --port 8001 --no-proxy-headers
```

Abra [http://127.0.0.1:8001](http://127.0.0.1:8001). O modo real usa a versão indicada em `data/work/demo-real-atual.json` e restringe o acesso ao computador local. O empacotador da demonstração pública aceita somente a base sintética.

### Gerar os Parquets públicos

```bash
"$python" -B src/gerar_parquets_publicos.py
```

O script lê as planilhas oficiais em `data/raw/` e recria os Parquets da DTB municipal, do IDEB, do PIB, da TDI e dos projetos sintéticos em `data/processed/`. As sete planilhas anuais de TDI são consolidadas em um Parquet.

## Validação e operação

Com o ambiente Python preparado, rode a fixture sintética para conferir a regra de seleção de cenários, as chaves do modelo e os contratos de consulta de TDI e projetos. Para verificar a API, use a base gerada em `ALPARGATAS_DUCKDB`. A suíte HTTP grava a evidência em `data/work/`.

```bash
"$python" -B dbt_transformations/tests/fixtures/validar.py
"$python" -B aplicacao/validar.py
```

A base sintética gerada tem **77.982 linhas de TDI oficial** e **482 registros fictícios** distribuídos de 2019 a 2025. A [validação de PR](.github/workflows/validar-pr.yml) confere os arquivos versionados e roda a fixture. A suíte HTTP verifica as duas visões, os estados dos cenários e a distinção entre TDI igual a zero e TDI indisponível.

O pacote de publicação contém `consulta.duckdb` e `manifesto.json`. Use o empacotador com a versão aprovada e a execução que a gerou para conferir conteúdo, origem e hashes. Se a aplicação falhar, confirme o caminho, o manifesto e a permissão de leitura do DuckDB. Para voltar a uma versão anterior, use o banco e o manifesto da mesma pasta versionada ou selecione um deployment com o mesmo contrato de dados sintéticos. [Empacotador e validador do pacote](aplicacao/pacote_publico.py).
