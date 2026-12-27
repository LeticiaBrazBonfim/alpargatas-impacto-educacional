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

# Impacto Educacional Instituto Alpargatas

O objetivo do projeto é investigar como a **taxa de distorção idade-série (TDI)** evoluiu nos municípios onde o Instituto Alpargatas tem atuação documentada. A análise acompanha os anos anteriores à atuação, os anos com registro e os anos seguintes, conforme a cobertura dos dados. Essa comparação descreve a trajetória dos municípios e serve de ponto de partida para investigar o possível impacto dos projetos.

O estudo é **acadêmico e independente**, desenvolvido a partir da disciplina de Análise de Dados da **UFPB**.

O Instituto Alpargatas é o braço social da Alpargatas. Criado em 2003, desenvolve iniciativas voltadas à educação nas comunidades próximas às operações da empresa. Entre suas frentes de atuação estão a educação pelo esporte e pela cultura, em parceria com prefeituras, secretarias municipais de Educação e organizações da sociedade civil. [Relatório Anual 2023 da Alpargatas, seção Instituto Alpargatas](https://s3.amazonaws.com/alpa.custom.assets/2025/07/04184410/alpargatas-alpargatas-relatorio-completo-2023.pdf#page=81).

| Modo | Acesso | Fontes de projetos | Cobertura | Campos |
| --- | --- | --- | --- | --- |
| **Demonstração sintética** | Pública e reproduzível em [Execução Local](#execução-local) | Projetos fictícios + DTB e TDI oficiais | **2019–2025** (482 registros em 434 municípios e 26 UFs) | `id_municipio`, `ano`, `nr_projetos`, `nr_instituicoes`, `nr_beneficiados` |
| **Demonstração real** | Execução local para pessoas autorizadas | Planilha institucional privada + DTB e TDI oficiais | **2020–2025** (97 registros de projetos). Em 2019, há apenas TDI. | `id_municipio`, `ano`, `nr_projetos`, `nr_instituicoes`, `nr_beneficiados` |

Os projetos fictícios são **anomalias implantadas deliberadamente** para ilustrar associações com quedas atípicas da TDI. A geração usa somente dados públicos e preserva os valores oficiais da TDI. A planilha institucional e seus derivados são mantidos localmente.

## Dashboard — Demo

<p align="center">
  <img src="docs/imagens/painel-demo-sintetica.svg" alt="Prévia do painel Território e Educação com dados sintéticos" width="100%" />
</p>

O painel **Território e Educação** oferece duas visões interativas, alimentadas por consultas SQL em modo somente leitura no DuckDB.

**[Abrir o painel público](https://alpargatas-impacto-educacional.vercel.app/)**

- **Trajetória educacional** compara a série do município até o ano selecionado com a mediana das taxas municipais disponíveis na UF, incluindo zeros, para cada edição e etapa. A linha vertical tracejada marca os anos com projetos.
- **Projetos e alcance** mostra por município as contagens de projetos, instituições e beneficiados no ano selecionado. O filtro de etapa muda a TDI exibida. As contagens têm grão municipal e anual.
- O painel distingue **zero observado**, **TDI indisponível**, **ausência de registro de projetos** e **ano fora do período de projetos**.

## Dados e Uso

| Fonte | Cobertura | Origem / Natureza | Uso no projeto | Arquivo no repositório |
| --- | --- | --- | --- | --- |
| [**IBGE — DTB**](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/divisao-regional/23701-divisao-territorial-brasileira.html) | 2024 (5.571 localidades de nível municipal · 27 UFs) | Pública oficial | Dimensão territorial e chaves IBGE | [`data/raw/DTB_relatorio_br_municipios_2024.xls`](data/raw/DTB_relatorio_br_municipios_2024.xls) |
| [**INEP — IDEB**](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados) | Edição 2023 (anos iniciais) | Pública oficial | Acervo complementar, fora das consultas do painel | [`data/raw/IDEB_anos_iniciais_2023.xlsx`](data/raw/IDEB_anos_iniciais_2023.xlsx) |
| [**IBGE — PIB dos Municípios**](https://www.ibge.gov.br/estatisticas/economicas/contas-nacionais/9088-produto-interno-bruto-dos-municipios.html?t=resultados) | 2010–2023 | Pública oficial | Acervo complementar, fora das consultas do painel | [`data/raw/PIB_municipios_2010-2023.xlsx`](data/raw/PIB_municipios_2010-2023.xlsx) |
| [**INEP — TDI Municipal**](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/taxas-de-distorcao-idade-serie) | 2019–2025 (77.982 obs. Total/Total) | Pública oficial | Indicador principal do painel e insumo da geração sintética | [`data/raw/TDI_MUNICIPIOS_*.xlsx`](data/raw/) |
| **Instituto Alpargatas (Real)** | 2020–2025 (97 registros) | **Privada / restrita** | Demonstração local autorizada (`nr_projetos`, `nr_instituicoes`, `nr_beneficiados`) | *Ignorado pelo Git* (`data/raw/` e `data/processed/`) |
| **Projetos fictícios** | 2019–2025 (482 registros) | **Sintética pública** | Registros gerados pelo projeto acadêmico a partir da TDI oficial | [`data/processed/projetos_sinteticos.parquet`](data/processed/projetos_sinteticos.parquet) |

> A lista oficial de arquivos públicos e seus hashes **SHA-256** está registrada em [`aplicacao/fontes_publicas.json`](aplicacao/fontes_publicas.json).

[Dicionário de métricas e contratos](docs/dicionario-metricas-e-contratos.md) · [Regras de negócio](docs/regras-negocio.md)

## Metodologia

### Como os dados sintéticos são gerados

O [gerador](src/gerar_projetos_sinteticos.py) usa exclusivamente as taxas oficiais de **TDI Total/Total** dos anos iniciais e finais, considerando valores entre 0% e 100%. Ele seleciona retrospectivamente quedas atípicas para associar a atuações fictícias.

- A queda municipal entre duas edições consecutivas deve ser de pelo menos **3 p.p.** e superar em pelo menos **3 p.p.** a mediana da variação calculada para a mesma UF, transição e etapa.
- Quando a edição anterior à transição está na série, a queda deve superar a da transição anterior em pelo menos **2 p.p.**. Quando a edição seguinte está na série, a taxa pode subir no máximo **1 p.p.**. Nesses casos, a taxa municipal da edição adicional é necessária para cumprir o critério.
- De **2019 a 2024**, o projeto é atribuído ao primeiro ano da transição. A seleção de **2025** usa novamente a queda de 2024 para 2025, com atribuição contemporânea e exclusão dos municípios já selecionados para 2024.
- A seleção mantém uma etapa por município e ano e escolhe até **três municípios por UF e ano**. A ordem prioriza o excedente sobre a mediana e depois a maior queda. Os empates restantes usam código IBGE e etapa em ordem crescente.
- As contagens são calculadas de forma reproduzível a partir da queda, do código IBGE e do ano, no mesmo grão de município e ano da base real.

<p align="center">
  <img src="docs/imagens/metodologia-sintetica.svg" alt="Exemplo de projeto fictício em Remígio (PB) com taxas oficiais de TDI" width="100%" />
</p>

> **Aviso de interpretação:** como os cenários são selecionados olhando quedas já ocorridas, a associação exibida na demo sintética existe **por construção**. Mesmo na base real, a série descritiva **não prova causalidade** — uma avaliação de impacto exige grupo de comparação e desenho causal adequado (ex.: diferenças em diferenças).

### Referências metodológicas

- **INEP — Indicadores Educacionais (TDI):** definição oficial da Taxa de Distorção Idade-Série (matrículas com defasagem ≥ 2 anos em relação à idade ideal). [Taxas de Distorção Idade-Série — INEP](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/taxas-de-distorcao-idade-serie).
- **Rubin, D. B. (1993):** *Statistical Disclosure Limitation* (*Journal of Official Statistics*, 9(2), 461–468) — base estatística clássica do uso de **dados sintéticos** para preservar confidencialidade.
- **Brasil — LGPD (Lei nº 13.709/2018):** fundamentos de minimização, anonimização e proteção de dados pessoais (arts. 5º, 6º, 12 e 46).
- **Kimball, R. & Ross, M. (2013):** *The Data Warehouse Toolkit* (3ª ed., Wiley) — modelagem dimensional em **esquema estrela** (fatos e dimensões conformadas).
- **Angrist, J. D. e Pischke, J.-S. (2009).** *Mostly Harmless Econometrics* (Princeton University Press) discute os limites de comparações antes e depois em avaliações de impacto.
- **Gertler, P. J. et al. (2016):** *Impact Evaluation in Practice* (2ª ed., [World Bank](https://hdl.handle.net/10986/25030) / IDB) — distinção entre monitoramento descritivo e avaliação causal de programas.

## Arquitetura e Fluxo

<p align="center">
  <img src="docs/imagens/arquitetura-fluxo.svg" alt="Arquitetura e fluxo de dados do projeto" width="100%" />
</p>

O projeto adota um **pipeline único com dois ambientes isolados**, mantendo as transformações separadas da interface:

1. **Ingestão e fontes (`data/raw/`):** planilhas oficiais imutáveis do IBGE e INEP; a base institucional privada fica ignorada pelo Git.
2. **Preparação (`src/` → `data/processed/`):** scripts Python convertem as fontes em **Parquet** e geram os projetos sintéticos (`projetos_sinteticos.parquet`) com o mesmo esquema da base real.
3. **Modelagem dimensional (`dbt_transformations/`)**. O dbt expõe o staging como views e materializa fatos e dimensões no core. A base de consulta do painel contém `dim_localidade`, `dim_calendario`, `fato_taxa_distorcao_municipio` e `fato_projetos`.
4. **Base de consulta e API**. O atualizador do dbt reconcilia as camadas e ativa a versão validada de `consulta.duckdb` e `manifesto.json`. O [empacotador](aplicacao/pacote_publico.py) prepara a versão sintética para hospedagem. A [API FastAPI](aplicacao/app.py) confere o SHA-256 e abre o DuckDB em modo somente leitura.
5. **Interface e qualidade (`aplicacao/web/` + `.github/`):** o dashboard envia os filtros à API, enquanto o **GitHub Actions** valida em cada PR a lista de arquivos permitidos e roda a fixture sintética.

## Tecnologias

| Etapa | Tecnologias e Função |
| --- | --- |
| Preparação | ![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white) ![PyArrow](https://img.shields.io/badge/PyArrow-245781?logo=apachearrow&logoColor=white) ![openpyxl](https://img.shields.io/badge/openpyxl-217346) ![xlrd](https://img.shields.io/badge/xlrd-217346) ![Apache Parquet](https://img.shields.io/badge/Apache%20Parquet-245781?logo=apacheparquet&logoColor=white)<br>As planilhas oficiais são preparadas em Parquet e a TDI alimenta o gerador de projetos fictícios. |
| Transformação | ![SQL](https://img.shields.io/badge/SQL-376791) ![dbt Core](https://img.shields.io/badge/dbt-Core-E15B3D) ![dbt-duckdb](https://img.shields.io/badge/dbt--duckdb-E15B3D) ![DuckDB](https://img.shields.io/badge/DuckDB-4D4800?logo=duckdb&logoColor=FFE800)<br>O dbt usa views no staging e materializa fatos e dimensões no DuckDB. |
| Consulta | ![FastAPI](https://img.shields.io/badge/FastAPI-00796B?logo=fastapi&logoColor=white) ![Uvicorn](https://img.shields.io/badge/Uvicorn-00796B)<br>A API lê o DuckDB em modo somente leitura. O pacote público tem dois fatos, TDI oficial e projetos municipais, e duas dimensões, município e ano. |
| Interface | ![HTML](https://img.shields.io/badge/HTML-C54426?logo=html5&logoColor=white) ![CSS](https://img.shields.io/badge/CSS-663399?logo=css&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-494000?logo=javascript&logoColor=F7DF1E) ![TailAdmin](https://img.shields.io/badge/TailAdmin-465FFF)<br>A interface exibe os resultados da API e usa componentes adaptados do TailAdmin HTML. |
| Ambiente local | ![Git](https://img.shields.io/badge/Git-B63C23?logo=git&logoColor=white) ![uv](https://img.shields.io/badge/uv-6C3FB5?logo=uv&logoColor=white) ![Git Bash](https://img.shields.io/badge/Git%20Bash-235C99)<br>O Git obtém o código, o uv prepara o ambiente Python e o Git Bash executa os comandos do guia. |
| Validação | ![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-1864AB?logo=githubactions&logoColor=white)<br>O workflow valida os arquivos versionados e os contratos com dados sintéticos em cada PR. |
| Hospedagem | ![Vercel](https://img.shields.io/badge/Vercel-000000?logo=vercel&logoColor=white)<br>Configuração de hospedagem da aplicação pública em [`aplicacao/vercel.json`](aplicacao/vercel.json). |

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

## Execução Local

No Windows, use o **Git Bash** com o [`uv` instalado](https://docs.astral.sh/uv/getting-started/installation/).

```bash
git clone https://github.com/LeticiaBrazBonfim/alpargatas-impacto-educacional.git
cd alpargatas-impacto-educacional
bash demo-local.sh
```

Na primeira execução, o comando prepara o ambiente com Python 3.12 e gera a base sintética em `data/work/demo-local/`. Essa etapa pode levar alguns minutos. As próximas aberturas reaproveitam a base. Quando o servidor iniciar, abra [127.0.0.1:8000](http://127.0.0.1:8000/). Para encerrar, pressione **Ctrl+C**.

<details>
<summary>Regeneração, validação e demonstração real</summary>

### Gerar a base pública

Use `bash demo-local.sh --regerar` após atualizar as fontes ou o pipeline. O comando refaz o build e abre o painel.

Para diagnóstico manual, [`src/config/paths.py`](src/config/paths.py) centraliza os caminhos a partir da raiz do projeto. `DBT_RAW_DIR` e `DBT_PROCESSED_DIR` permitem isolar as fontes públicas. Regenere a base antes de empacotá-la após mudanças no pipeline, pois o empacotador confere os hashes do código.

### Validação e operação

Use `bash demo-local.sh --validar` para executar a suíte HTTP. Ela inicia seu próprio servidor e grava o resultado em `data/work/validacao-api-sintetica.json`. Combine com `--regerar` para validar um novo build.

Para validar os contratos dbt com a fixture ou regenerar os cinco Parquets públicos do acervo, execute o comando correspondente na raiz do repositório.

```bash
uv run --no-project --python 3.12 \
  --with-requirements requirements.txt --with-requirements aplicacao/requirements.txt \
  python -B dbt_transformations/tests/fixtures/validar.py

uv run --no-project --python 3.12 --with-requirements requirements.txt \
  python -B src/gerar_parquets_publicos.py
```

### Demonstração real em ambiente local

Com autorização de uso, coloque `projetos-IA_2020-2025.xlsx` em `data/raw/`. Encerre a demo sintética antes de abrir a real na mesma porta.

```bash
bash demo-local.sh --real
```

O comando reutiliza a base indicada em `data/work/demo-real-atual.json` ou gera uma nova com os Parquets oficiais de DTB e TDI. Use `--real --regerar` após atualizar os dados. O extrato institucional fica em `data/processed/`, e o banco e o acesso ao painel são locais.

</details>

<p align="center">
  <sub>Projeto acadêmico independente · UFPB · Feito com dados abertos do INEP e IBGE</sub>
</p>
