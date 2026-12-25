<p align="center">
  <img src="docs/imagens/banner.svg" alt="Impacto Educacional Instituto Alpargatas" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/UFPB-An%C3%A1lise%20de%20Dados-3641d6?style=flat-square" alt="UFPB · Análise de Dados" />
  <img src="https://img.shields.io/badge/Dados%20Oficiais-INEP%20%C2%B7%20IBGE-087f8c?style=flat-square" alt="Dados Oficiais INEP e IBGE" />
  <img src="https://img.shields.io/badge/Demo%20P%C3%BAblica-Sint%C3%A9tica%202019--2025-9a5116?style=flat-square" alt="Demo Sintética 2019-2025" />
  <img src="https://img.shields.io/badge/Pipeline-Python%20%C2%B7%20dbt%20%C2%B7%20DuckDB-182230?style=flat-square" alt="Python · dbt · DuckDB" />
</p>

<p align="center">
  <a href="#dashboard--demo">Dashboard</a> ·
  <a href="#dados-e-uso">Dados e Uso</a> ·
  <a href="#metodologia">Metodologia</a> ·
  <a href="#arquitetura-e-fluxo">Arquitetura e Fluxo</a> ·
  <a href="#execução-local">Execução Local</a>
</p>

---

# Impacto Educacional Instituto Alpargatas

O objetivo do projeto é investigar como a **taxa de distorção idade-série (TDI)** evoluiu nos municípios onde o Instituto Alpargatas tem atuação documentada. A análise acompanha os anos anteriores à atuação, os anos com registro e os anos seguintes, conforme a cobertura dos dados. Essa comparação descreve a trajetória dos municípios e serve de ponto de partida para investigar o possível impacto dos projetos.

O estudo é **acadêmico e independente**, desenvolvido a partir da disciplina de Análise de Dados da **UFPB**.

| Modo | Acesso | Fontes de projetos | Cobertura | Campos |
| --- | --- | --- | --- | --- |
| **Demonstração Sintética (demo)** | Pública · [alpargatas-impacto-educacional.vercel.app](https://alpargatas-impacto-educacional.vercel.app/) | Dados **100% sintéticos** + dados oficiais públicos | **2019–2025** (482 registros em 434 municípios e 26 UFs) | `id_municipio`, `ano`, `nr_projetos`, `nr_instituicoes`, `nr_beneficiados` |
| **Demonstração Real** | **Restrita a autorizados** (execução estritamente local) | Planilha institucional privada + dados oficiais públicos | **2020–2025** (97 registros; 2019 possui apenas TDI) | `id_municipio`, `ano`, `nr_projetos`, `nr_instituicoes`, `nr_beneficiados` |

> **Sobre a Demonstração Sintética (LGPD):**
> - Por privacidade e conformidade com a **LGPD**, a versão pública não reproduz nenhum dado privado real do Instituto Alpargatas — todos os registros de projetos são gerados sinteticamente.
> - **Anomalias foram implantadas propositalmente** no dataset sintético para criar associações visíveis entre quedas atípicas da TDI oficial e os projetos fictícios. A versão **real** não é versionada no Git nem enviada à hospedagem pública.

---

## Dashboard — Demo

<p align="center">
  <img src="docs/imagens/painel-demo-sintetica.svg" alt="Prévia do painel Território e Educação com dados sintéticos" width="100%" />
</p>

O painel web (**Território e Educação**) oferece duas visões interativas alimentadas diretamente por consultas SQL somente leitura no DuckDB:

- **Cruze dados públicos e atuação:** combine a TDI oficial do INEP com os quantitativos de projetos, instituições e beneficiados (sintéticos na demo pública; reais apenas localmente).
- **Visualize a evolução nos gráficos:** compare a trajetória municipal com a **mediana da UF** e identifique os anos com projetos pela linha vertical tracejada.
- **Filtre por estado, município, ano e etapa:** navegue entre Anos Iniciais e Anos Finais do Ensino Fundamental em todo o Brasil.
- **Acompanhe indicadores de contexto:** consulte diferenças em pontos percentuais (p.p.), cobertura municipal da edição e distinção explícita entre zero observado e dado indisponível.

---

## Dados e Uso

| Fonte | Cobertura | Origem / Natureza | Uso no projeto | Arquivo no repositório |
| --- | --- | --- | --- | --- |
| [**IBGE — DTB**](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/divisao-regional/23701-divisao-territorial-brasileira.html) | 2024 (5.571 municípios · 27 UFs) | Pública oficial | Dimensão territorial e padronização de chaves IBGE | [`data/raw/DTB_relatorio_br_municipios_2024.xls`](data/raw/) |
| [**INEP — IDEB**](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados) | 2005–2023 (Anos iniciais) | Pública oficial | Contexto educacional do estudo (complementar) | [`data/raw/IDEB_anos_iniciais_2023.xlsx`](data/raw/IDEB_anos_iniciais_2023.xlsx) |
| [**IBGE — PIB dos Municípios**](https://www.ibge.gov.br/estatisticas/economicas/contas-nacionais/9088-produto-interno-bruto-dos-municipios.html?t=resultados) | 2010–2023 | Pública oficial | Contexto econômico municipal (complementar) | [`data/raw/PIB_municipios_2010-2023.xlsx`](data/raw/PIB_municipios_2010-2023.xlsx) |
| [**INEP — TDI Municipal**](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/taxas-de-distorcao-idade-serie) | 2019–2025 (77.982 obs. Total/Total) | Pública oficial | Indicador principal do painel e insumo da geração sintética | [`data/raw/TDI_MUNICIPIOS_*.xlsx`](data/raw/) |
| [**Geodata BR — Malha Municipal**](https://github.com/tbrugz/geodata-br) | Brasil (Licença CC0) | Pública comunitária | Contornos geográficos usados nos mapas da versão original | [GeoJSON na fonte](https://github.com/tbrugz/geodata-br/blob/master/geojson/geojs-100-mun.json) |
| **Instituto Alpargatas (Real)** | 2020–2025 (97 registros) | **Privada / restrita** | Demonstração local autorizada (`nr_projetos`, `nr_instituicoes`, `nr_beneficiados`) | *Ignorado pelo Git* (`data/raw/` e `data/processed/`) |
| **Instituto Alpargatas (Sintético)** | 2019–2025 (482 registros) | **Sintética pública** | Demonstração web com anomalias deliberadamente implantadas | [`data/processed/projetos_sinteticos.parquet`](data/processed/projetos_sinteticos.parquet) |

> A lista oficial de arquivos públicos e seus hashes **SHA-256** está registrada em [`aplicacao/fontes_publicas.json`](aplicacao/fontes_publicas.json).

---

## Metodologia

### Como os dados sintéticos são gerados

O gerador ([`src/gerar_projetos_sinteticos.py`](src/gerar_projetos_sinteticos.py)) usa exclusivamente as taxas oficiais de **TDI Total/Total** (Anos Iniciais e Finais) e **não utiliza nenhuma informação privada**. O objetivo é implantar atuações fictícias antes de quedas atípicas para ilustrar o funcionamento do painel:

- **Seleção de quedas atípicas:** uma transição municipal anual é elegível quando registra **queda ≥ 3 p.p.** e supera em pelo menos **+3 p.p.** a mediana das quedas da própria UF no mesmo ano e etapa.
- **Consistência temporal:** quando há ano anterior disponível, a queda deve acelerar em **≥ 2 p.p.**; quando há ano posterior, o rebote máximo permitido é de **+1 p.p.** (evitando picos isolados).
- **Atribuição do ano:** o projeto fictício é alocado no **ano anterior à queda** (em 2024 e 2025, respeita a última transição disponível sem reutilizar o mesmo município em ambos os anos).
- **Teto por UF e ano:** são selecionados até os **3 maiores excedentes** por UF e ano (totalizando 482 registros em 434 municípios e 26 UFs).
- **Quantitativos determinísticos:** `nr_projetos`, `nr_instituicoes` e `nr_beneficiados` são calculados de forma reproduzível a partir da queda, do código IBGE e do ano — mantendo exatamente o mesmo esquema e grão (`id_municipio × ano`) da base real.

<p align="center">
  <img src="docs/imagens/metodologia-sintetica.svg" alt="Exemplo real da regra sintética aplicada a Remígio PB" width="100%" />
</p>

> **Aviso de interpretação:** como os cenários são selecionados olhando quedas já ocorridas, a associação exibida na demo sintética existe **por construção**. Mesmo na base real, a série descritiva **não prova causalidade** — uma avaliação de impacto exige grupo de comparação e desenho causal adequado (ex.: diferenças em diferenças).

### Referências metodológicas

- **INEP — Indicadores Educacionais (TDI):** definição oficial da Taxa de Distorção Idade-Série (matrículas com defasagem ≥ 2 anos em relação à idade ideal). [Taxas de Distorção Idade-Série — INEP](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/taxas-de-distorcao-idade-serie).
- **Rubin, D. B. (1993):** *Statistical Disclosure Limitation* (*Journal of Official Statistics*, 9(2), 461–468) — base estatística clássica do uso de **dados sintéticos** para preservar confidencialidade.
- **Brasil — LGPD (Lei nº 13.709/2018):** fundamentos de minimização, anonimização e proteção de dados pessoais (arts. 5º, 6º, 12 e 46).
- **Kimball, R. & Ross, M. (2013):** *The Data Warehouse Toolkit* (3ª ed., Wiley) — modelagem dimensional em **esquema estrela** (fatos e dimensões conformadas).
- **Ashenfelter, O. (1978) & Angrist, J. D.; Pischke, J.-S. (2009):** *Mostly Harmless Econometrics* (Princeton University Press) — alertas sobre viés de seleção, reversão à média (*Ashenfelter's dip*) e limites de comparações antes/depois.
- **Gertler, P. J. et al. (2016):** *Impact Evaluation in Practice* (2ª ed., [World Bank](https://hdl.handle.net/10986/25030) / IDB) — distinção entre monitoramento descritivo e avaliação causal de programas.

---

## Arquitetura e Fluxo

<p align="center">
  <img src="docs/imagens/arquitetura-fluxo.svg" alt="Arquitetura e fluxo de dados do projeto" width="100%" />
</p>

O projeto adota um **pipeline único com dois ambientes isolados**, mantendo as transformações separadas da interface:

1. **Ingestão e fontes (`data/raw/`):** planilhas oficiais imutáveis do IBGE e INEP; a base institucional privada fica ignorada pelo Git.
2. **Preparação (`src/` → `data/processed/`):** scripts Python convertem as fontes em **Parquet** e geram os projetos sintéticos (`projetos_sinteticos.parquet`) com o mesmo esquema da base real.
3. **Modelagem dimensional (`dbt_transformations/`):** o dbt expõe `staging` como **views** e materializa no `core` o modelo estrela no DuckDB (`dim_localidade`, `dim_calendario`, `fato_taxa_distorcao_municipio` e `fato_projetos`).
4. **Empacotamento e API (`aplicacao/app.py`):** o orquestrador valida os dados, reconcilia chaves/valores e promove um pacote versionado (`consulta.duckdb` + `manifesto.json` com SHA-256). A API FastAPI abre o DuckDB em **modo somente leitura**.
5. **Interface e qualidade (`aplicacao/web/` + `.github/`):** o dashboard envia os filtros à API, enquanto o **GitHub Actions** valida em cada PR a lista de arquivos permitidos e roda a fixture sintética.

---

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

---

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

---

## Execução Local

> Os comandos abaixo executam a **demonstração com dados sintéticos** (públicos) usando **Git Bash** no Windows e **`uv` com Python 3.12**.

```bash
# 1. Clonar e configurar o ambiente
git clone --single-branch https://github.com/LeticiaBrazBonfim/alpargatas-impacto-educacional.git
cd alpargatas-impacto-educacional

python=.venv/Scripts/python.exe
uv venv .venv --python 3.12 &&
  uv pip install --python "$python" -r requirements.txt -r aplicacao/requirements.txt

# 2. Gerar a base DuckDB pública (sintética) e exportar o caminho
mkdir -p data/work
raiz=$(mktemp -d data/work/demo-XXXXXXXX)
mkdir -p "$raiz/publico/entradas"
cp data/raw/DTB_relatorio_br_municipios_2024.xls data/raw/TDI_MUNICIPIOS_{2019..2025}.xlsx "$raiz/publico/entradas/"
"$python" -B dbt_transformations/scripts/atualizar_base_consulta.py --raiz "$raiz" --ambiente publico
export ALPARGATAS_DUCKDB=$("$python" -c "import json; from pathlib import Path; b=Path('$raiz/publico/base'); print((b/json.loads((b/'atual.json').read_text())['banco']).resolve().as_posix())")

# 3. Subir a aplicação em http://127.0.0.1:8000
"$python" -m uvicorn app:app --app-dir aplicacao --host 127.0.0.1 --port 8000
```

**Comandos opcionais de verificação:**

```bash
"$python" -B dbt_transformations/tests/fixtures/validar.py   # Testes dbt e contratos (fixture)
"$python" -B aplicacao/validar.py                             # Suíte HTTP da API
"$python" -B src/gerar_parquets_publicos.py                   # Regerar Parquets em data/processed/
```

> **Modo com dados privados (restrito):** a execução com os dados reais do Instituto Alpargatas (`--ambiente privado` / `ALPARGATAS_MODO=real`) exige **autorização prévia** e a planilha institucional em `data/raw/projetos-IA_2020-2025.xlsx`. Esse modo roda exclusivamente em `127.0.0.1` e é ignorado pelo Git e bloqueado pelo empacotador público.

---

<p align="center">
  <sub>Projeto acadêmico independente · UFPB · Feito com dados abertos do INEP e IBGE</sub>
</p>
