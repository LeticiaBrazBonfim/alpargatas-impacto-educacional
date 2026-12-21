# Guia técnico e metodológico

## Fluxo de dados

Os scripts Python preparam as planilhas e o extrato de presença em Parquet. O dbt lê os Parquets em views no schema de staging e materializa fatos e dimensões no DuckDB. A API FastAPI consulta uma cópia de leitura com quatro tabelas e envia os resultados à interface em HTML, CSS e JavaScript. [Arquitetura](../ARQUITETURA.md).

## Fontes e contratos

| Fonte | Cobertura | Uso |
| --- | --- | --- |
| [DTB do IBGE](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/divisao-regional/23701-divisao-territorial-brasileira.html) | Municípios e UFs, edição de 2024 | Código IBGE e atributos territoriais. |
| [TDI do INEP](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/taxas-de-distorcao-idade-serie) | Planilhas municipais de 2019 a 2025 | Taxas oficiais dos anos iniciais e finais, na escala de 0 a 100. |
| [Extrato público de presença](../data/public/projetos_ia_presenca.csv) | 13 chaves de município e ano, de 2020 a 2025 | Fonte aberta e evidência de cada registro. |

### Matriz de barramento

| Fato | Grão | Dimensões |
| --- | --- | --- |
| `fato_taxa_distorcao_municipio` | Município × ano × etapa em `TOTAL/TOTAL` | Localidade e calendário. |
| `fato_taxa_distorcao_rede_categoria` | Município × ano × etapa × rede × categoria nos demais recortes | Localidade, calendário e rede. |
| `fato_projetos_ia` | Município × ano com evidência aberta | Localidade e calendário. |

A base do dashboard contém o fato municipal de TDI, o fato de presença e as dimensões de localidade e calendário. O staging de TDI converte `FUN_AI_CAT_0` e `FUN_AF_CAT_0` em linhas para as duas etapas. Confira os modelos e testes nos contratos de [staging](models/staging/stg_schema.yml) e [core](models/core/schema.yml).

### Contratos de projetos

O extrato público tem município, UF, ano, URL da fonte e uma descrição da evidência. A preparação confere a chave territorial com a DTB e grava código IBGE, ano e URL. O ambiente acadêmico usa entradas separadas sob acesso restrito. Sua saída de presença distingue presença registrada, zero confirmado e estado indeterminado. Só o extrato de fontes abertas alimenta a aplicação pública.

## Metodologia da aplicação

A trajetória usa a taxa oficial do total municipal. A mediana inclui as taxas disponíveis da mesma UF, edição e etapa, com peso igual por município. O cálculo usa a UF inteira antes do filtro de município. A aplicação mostra a mediana, o número de municípios de referência e a diferença em pontos percentuais.

Uma linha com `--` conserva a chave e fica com taxa nula. Uma chave ausente da fonte fica sem linha de TDI. Uma taxa oficial de 0% permanece zero e entra no cálculo da mediana. A cobertura de presença conta chaves únicas de município e ano no extrato sobre o universo de municípios da edição no mesmo território. Uma chave pode aparecer nas duas etapas do dashboard e conta uma vez na cobertura. Veja os [estados de cobertura](../METODOLOGIA.md#estados-de-cobertura).

## Execução local

### Preparar um ambiente isolado

Na raiz do projeto, use `uv` e Python 3.12 com as versões fixadas do [pipeline](../requirements.txt) e da [aplicação](../aplicacao/requirements.txt).

```powershell
uv venv .venv --python 3.12
if ($LASTEXITCODE -ne 0) { throw 'Falha ao criar o ambiente.' }
$python = Join-Path (Get-Location).Path '.venv/Scripts/python.exe'
uv pip install --python $python -r requirements.txt -r aplicacao/requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Falha ao instalar as dependências.' }
```

### Gerar a base por ambiente

Use uma raiz de trabalho fora dos arquivos versionados. Para o ambiente público, coloque `DTB_relatorio_br_municipios_2024.xls` e os sete arquivos `TDI_MUNICIPIOS_<ano>.xlsx` em `publico/entradas/`. A [lista de fontes](../aplicacao/fontes_publicas.json) registra os nomes e os hashes, e o extrato de presença vem do checkout.

```powershell
$raiz = Join-Path (Get-Location).Path 'data/work/ambientes'
& $python -B 'dbt_transformations/scripts/atualizar_base_consulta.py' --raiz $raiz --ambiente publico
if ($LASTEXITCODE -ne 0) { throw 'A atualização falhou. Consulte o log da execução.' }
$destino = Join-Path $raiz 'publico/base'
$ativa = Get-Content -LiteralPath (Join-Path $destino 'atual.json') -Encoding UTF8 -Raw | ConvertFrom-Json
$banco = Join-Path $destino $ativa.banco
```

Cada execução guarda cópias das fontes, Parquets, DuckDBs de staging e core e logs em `publico/base/execucoes/`. A atualização concilia chaves e valores da fonte ao core. As versões aprovadas ficam em `publico/base/versoes/`. Se a validação falhar, `atual.json` conserva a versão ativa.

Para executar o fluxo acadêmico em teste, coloque a DTB e uma planilha de projetos sintética com o nome esperado pelo [atualizador](scripts/atualizar_base_consulta.py) em `privado/entradas/` e use o mesmo comando com `--ambiente privado`. O comando grava `consulta-academica.duckdb` na respectiva execução em `privado/base/execucoes/`.

### Executar a aplicação

Use o banco apontado por `atual.json` e mantenha o manifesto correspondente ao lado. A API confere o hash e abre o DuckDB em modo somente leitura.

```powershell
$env:ALPARGATAS_DUCKDB = $banco
& $python -m uvicorn app:app --app-dir aplicacao --host 127.0.0.1 --port 8000
```

Abra [http://127.0.0.1:8000](http://127.0.0.1:8000). A visão de trajetória usa um município. A visão de presença aceita um município ou todos os municípios da UF.

## Validação e pacote

### Validar os contratos com a fixture sintética

```powershell
& $python -B 'dbt_transformations/tests/fixtures/validar.py'
```

A [fixture](tests/fixtures/) usa cinco municípios fictícios para conferir tipos, chaves, cardinalidade, TDI, presença e mediana. Cada execução grava seu resultado em `data/work/`. O [CI](../.github/workflows/validar-pr.yml) confere os arquivos versionados e executa a fixture.

### Reconciliar as duas visões públicas

Execute a suíte HTTP a partir de uma cópia de trabalho para guardar o relatório dessa execução separadamente.

```powershell
$env:ALPARGATAS_DUCKDB = $banco
& $python -B 'aplicacao/validar.py'
```

Confira a série de ambas as etapas, os registros de presença com suas URLs, zero observado, taxa indisponível, ausência de registro e filtros inválidos. O [checklist de validação](../VALIDACAO.md) traz as contagens e o caso de referência.

### Preparar e validar o pacote público

Use a pasta da versão aprovada e a execução que a gerou. Escolha um novo destino para o pacote.

```powershell
$referencia = Join-Path $destino "versoes/$($ativa.versao)"
$execucao = Join-Path $destino 'execucoes/<execucao-da-versao-aprovada>'
$pacote = Join-Path (Get-Location).Path 'data/work/pacote-publico'
$argumentos = @('--referencia', $referencia, '--execucao', $execucao, '--pacote', $pacote)
& $python -B 'aplicacao/pacote_publico.py' gerar @argumentos
if ($LASTEXITCODE -ne 0) { throw 'Falha ao gerar o pacote.' }
& $python -B 'aplicacao/pacote_publico.py' validar @argumentos
```

Substitua o marcador pelo nome da execução que gerou a versão. Se a atualização reaproveitou uma versão, use a execução original cujo core confere com o manifesto. O pacote contém apenas `consulta.duckdb` e `manifesto.json`. O validador confere fontes, código e conteúdo do banco.

### Publicação do site

A função FastAPI usa os dois arquivos em `aplicacao/pacote/`. A rota estática `/assets` serve a interface em `aplicacao/web/`. O DuckDB e o manifesto ficam fora das rotas estáticas. Para voltar a uma versão validada, consulte o [runbook](../RUNBOOK.md#voltar-à-última-versão-válida).
