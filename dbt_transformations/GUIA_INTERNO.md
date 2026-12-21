# Guia técnico e metodológico

O [README](../README.md) apresenta o problema e a experiência proposta. Este guia descreve as fontes, os contratos, o ambiente e os cuidados para reproduzir o projeto. O [plano](../PLANO_MELHORIAS.md) registra o andamento e as evidências.

## Fluxo de dados

```mermaid
flowchart LR
    A[Planilhas públicas do INEP e IBGE] --> C[Preparação em Python e Parquet]
    B[Extrato de evidências públicas] --> C
    I[Planilha do Instituto para uso acadêmico] --> J[Reconciliação local com a DTB]
    C --> D[dbt: views de staging]
    D --> E[DuckDB core: fatos e dimensões]
    E --> F[Versão validada para o site]
    G[Site público] -->|Filtros| H[Backend]
    H -->|Consulta SQL| F
    F -->|Resultados| H
    H -->|Resposta JSON| G
```

O pipeline público, a geração da base de consulta e a atualização em ambiente limpo foram validados localmente. A aplicação da Sprint 05 está descrita na seção de execução abaixo.

| Camada | Como funciona | Por que usar |
| --- | --- | --- |
| Fontes e preparação | Os scripts Python leem planilhas de formatos distintos, normalizam cabeçalhos e gravam Parquets. | Aproxima os formatos com pouco código e mantém as entradas originais disponíveis para conferência. |
| Staging | Views dbt em `stg` usam `source()` e a localização externa configurada em `models/staging/sources.yml`. | As fontes podem ser lidas diretamente de Parquet, sem uma tabela dbt adicional de dados brutos. |
| Core | Única camada com tabelas materializadas. O modelo atual tem dimensões de localidade, calendário e rede e fatos de projetos, TDI, IDEB e PIB. | Preserva a granularidade de cada fato e permite testar chaves e junções. |
| Base de consulta | A versão local do DuckDB contém os fatos e dimensões necessários ao MVP, acompanhados do manifesto da versão. | Mantém a consulta do site independente das atualizações do pipeline. |
| Aplicação | O backend montará a resposta de cada filtro consultando os modelos dimensionais. | O site recebe apenas os resultados solicitados. |

### Consulta do site ao DuckDB

Ao aplicar filtros de UF, município, ano ou etapa, o navegador envia os valores ao backend. O backend valida os filtros, executa consultas SQL parametrizadas na versão do DuckDB aberta em modo somente leitura e devolve os resultados em JSON. As consultas combinam fatos e dimensões conforme a visualização, preservando o grão de cada fato. Por exemplo, a referência da UF usa todos os municípios elegíveis no recorte, mesmo quando o usuário seleciona um único município.

O arquivo DuckDB ficará no ambiente do backend. O gerador da base seleciona explicitamente o recorte público, preserva chaves e grão e registra fontes, edições, cobertura e versão. A planilha original do Instituto fica na preparação local. [Gerar a base de consulta](#gerar-a-base-de-consulta-do-site).

Com o fluxo funcional, medir separadamente o tempo da consulta SQL e o tempo da interação no site. Usar essas medições para decidir se há necessidade de otimizar as consultas ou a entrega dos resultados.

### Aplicação da Sprint 05

A pasta [aplicacao](../aplicacao/) contém a API FastAPI, as consultas parametrizadas e a interface HTML, CSS e JavaScript. Os cartões e as tabelas adaptam componentes HTML do [TailAdmin](https://github.com/TailAdmin/tailadmin-free-tailwind-dashboard-template); a licença está em [TAILADMIN-LICENSE.txt](../aplicacao/web/TAILADMIN-LICENSE.txt). O CSS local cobre os componentes utilizados, sem etapa de compilação.

O padrão local usa `data/work/consulta-site-20261219-v1/consulta.duckdb` e o manifesto no mesmo diretório. Para outra versão, defina `ALPARGATAS_DUCKDB` com o caminho do banco e mantenha o manifesto correspondente ao lado. A API confere o SHA-256 antes da primeira consulta e abre o banco em modo somente leitura. O banco e o manifesto não são servidos como arquivos estáticos.

Para preparar o ambiente com Python 3.12.10 e as versões fixadas, execute na raiz do projeto com `uv`:

```powershell
uv venv .venv --python 3.12.10
uv pip install --python '.\.venv\Scripts\python.exe' -r requirements.txt -r aplicacao/requirements.txt
```

Para iniciar a aplicação, execute

```powershell
& '.\.venv\Scripts\python.exe' -m uvicorn app:app --app-dir aplicacao --host 127.0.0.1 --port 8000
```

Abra `http://127.0.0.1:8000`. A visão de trajetória mostra a série até o ano selecionado e a mediana da UF para cada edição e etapa. A visão de presença aceita todos os municípios da UF ou um município específico. O ano de 2019 está fora do extrato de presença; nos demais anos, ausência significa sem registro público. Uma TDI de zero continua sendo exibida como 0%.

**Evidência da S05-T01** — A [validação da API](../docs/evidencias/s05-t01-api.json) conferiu Campina Grande, a série de sete anos, a presença, o zero observado em Jacaré dos Homens, a ausência de registro e os filtros inválidos. A [inspeção da interface](../docs/evidencias/s05-t01-interface.json) e as [capturas](../docs/imagens/) documentam a versão inicial. A verificação do site publicado conferiu a ordem de foco, o acionamento dos filtros por teclado, a troca de visão e o layout em 1.366, 390 e 320 px. A checagem do runner foi concluída na [Sprint 08](../PLANO_MELHORIAS.md#s08-t03--publicar-a-versão-autorizada-e-fechar-aceite-s05).

Para reproduzir a validação da API, execute `.\.venv\Scripts\python.exe aplicacao/validar.py` na raiz. O script inicia um servidor local temporário, confere as respostas e grava a evidência JSON.

**Roteiro de validação:** selecionar PB, Campina Grande, 2025 e anos finais; conferir 24,7%, mediana de 20,6%, diferença de +4,1 p.p. e 223 municípios na referência. Conferir a presença e o link da fonte na visão correspondente. Verificar zero observado em Jacaré dos Homens, ano fora do extrato e município sem registro. Testar a navegação por Tab, os filtros em tela estreita e a tabela de valores. Na API, conferir rejeição de ano inválido e de município de outra UF e verificar que o banco não é acessível em `/assets`. Registrar os resultados e imagens reais antes de concluir a tarefa.

A prova isolada de hospedagem na Vercel Hobby está registrada em `data/work/vercel-s05-t01-NKqQPC/aceite-vercel.json`. A aplicação completa usa o mesmo pacote de dados da prova. A verificação no domínio de produção confirmou acesso sem login, dados das duas visões e uma primeira medição do tempo de resposta do filtro no navegador. [Dashboard público](https://alpargatas-impacto-educacional.vercel.app/) · [Verificação da Sprint 05](../PLANO_MELHORIAS.md#verificação-da-implementação-em-20122026-utc).

Na Vercel, a versão do Python está em [`.python-version`](../aplicacao/.python-version) e a configuração da função FastAPI em [`vercel.json`](../aplicacao/vercel.json). Para preparar um deploy por arquivos, use uma pasta isolada com esses dois arquivos, `app.py`, `requirements.txt`, `consultas/` e `web/` na raiz. Inclua o DuckDB validado em `pacote/consulta.duckdb` e um `pacote/manifesto.json` com `versao` e `sha256` da mesma versão. O banco fica disponível para a função em modo somente leitura. Após publicar, confira a página, os ativos, os filtros e a rejeição de uma tentativa de abrir o banco e o manifesto pela web.

### Arquivos de referência

| Área | Onde consultar |
| --- | --- |
| Preparação | [Entrada Python](scripts/main.py), [leitores](scripts/data_ingestion.py), [normalização](scripts/data_processing.py) e [caminhos](scripts/config/paths.py). |
| Configuração | [Projeto dbt](dbt_project.yml), [sources](models/staging/sources.yml), [perfil de exemplo](profiles.yml.example), [variáveis de exemplo](../.env.example) e [dependências atuais](../requirements.txt). |
| Modelagem e validação | [Staging](models/staging/), [core](models/core/), [descrições e testes do staging](models/staging/stg_schema.yml), [descrições e testes do core](models/core/schema.yml) e [testes SQL](tests/). |

### Inventário do checkout e destinos de escrita

Esta seção registra a inspeção inicial do checkout. Para executar a versão pública, siga o [fluxo por ambiente](#gerar-a-base-por-ambiente).

Inspeção local em 19/12/2026, na branch `feature/refatoracao-dbt`, com `HEAD` e a referência local `origin/feature/refatoracao-dbt` em `6aa264ea`. A árvore de trabalho tinha 12 arquivos rastreados modificados e cinco não rastreados. O índice coincidia com `HEAD`. `main.py`, `data_ingestion.py` e `config/paths.py` estavam entre os não rastreados. O inventário descreve a fotografia anterior às entregas dos Sprints 02 a 04. Para reproduzir a versão corrente, use os comandos e a configuração da seção de execução.

| Camada | Entradas e destinos configurados | Referências |
| --- | --- | --- |
| Preparação Python | Confere previamente `data/raw/`, `data/processed/` e as 11 planilhas esperadas, todas presentes nesta cópia. A execução grava diretamente em `data/processed/`, na ordem `dtb_municipios.parquet`, `ideb_municipios.parquet`, `projetos_ia.parquet`, `pib_municipios.parquet` e `taxa_distorcao.parquet`. Os cinco arquivos já estavam presentes. Uma falha após uma gravação pode deixar saídas de execuções diferentes no mesmo diretório. | [Caminhos](scripts/config/paths.py) e [orquestração](scripts/main.py). |
| Staging dbt | Cinco views no schema `stg` leem os Parquets via `raw_parquet`. O perfil local associa `dev` a `DBT_DB_DEV_PATH`, que no `.env` aponta para `data/banco_dev.duckdb`. Na inspeção inicial, `sources.yml` tinha um caminho pessoal como fallback de `DBT_PROCESSED_DIR`. A configuração atual exige que a variável seja definida. As variáveis estavam ausentes do ambiente do processo inspecionado. | [Projeto dbt](dbt_project.yml), [fontes externas](models/staging/sources.yml), [macro de schema](macros/generate_schema_name.sql) e [variáveis de exemplo](../.env.example). |
| Core dbt | O perfil local de `dev` anexa `DBT_DB_PROD_PATH` como `prod`. O `.env` indica `data/banco_prod.duckdb`, arquivo distinto do banco de staging. Por `+database: prod`, as oito tabelas do core, três dimensões e cinco fatos, têm como destino `prod.core` mesmo sob `--target dev`. | [Projeto dbt](dbt_project.yml), [modelos do core](models/core/) e [variáveis de exemplo](../.env.example). |
| Artefatos locais | `dbt_transformations/target/` e `dbt_transformations/logs/` contêm artefatos legados e são ignorados pelo Git. O manifesto e o `run_results.json` são de 02/09/2026, gerados com dbt 1.12.3. O arquivo de resultados contém zero resultados registrados. | [Regras de exclusão](../.gitignore) e [dependências](../requirements.txt). |

O inventário registrou dois ambientes legados, `dbt-env/` e `dbt_transformations/dbt-env/`, com a instalação de base do Python 3.12.10 indisponível. A configuração da S02-T01 define novos destinos para a execução isolada e elimina o fallback pessoal em `sources.yml`. [Execução e reprodução](#execução-e-reprodução).

Os testes genéricos verificam nulidade, unicidade, relacionamentos e domínios de valores. Os testes SQL singulares conferem a unicidade no staging de PIB, IDEB e TDI no grão de cada fonte. O teste de TDI inclui a etapa na chave. A seleção de modelos e testes executados por fonte está descrita na seção de reprodução. [YAML do staging](models/staging/stg_schema.yml) · [YAML do core](models/core/schema.yml) · [Testes singulares](tests/).

## Fontes e contratos

| Fonte | Unidade e cobertura observadas | Cuidados para uso |
| --- | --- | --- |
| Instituto Alpargatas | Planilha de trabalho acadêmico com acesso local. O extrato público tem 13 registros de município e ano com evidência em fonte aberta. | Usar a planilha em ambiente local e o extrato de presença na aplicação. [Contratos de projetos](#contratos-de-projetos) |
| DTB | Município, UF e regiões geográficas imediata e intermediária, edição de 2024. | Usar o código municipal oficial como chave. Conferir mudanças territoriais quando cruzar edições. [Divisão Territorial Brasileira](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/divisao-regional/23701-divisao-territorial-brasileira.html) |
| TDI | Planilhas municipais de 2019 a 2025, com totais por etapa e taxas por série, dependência administrativa e localização urbana/rural. | Usar o total oficial por etapa. O recorte do MVP é `TOTAL/TOTAL`, em anos iniciais e finais. A cópia local contém as planilhas municipais. Uma taxa oficial estadual exigiria os arquivos de UF do INEP. [TDI por edição](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/taxas-de-distorcao-idade-serie) |
| IDEB | Anos iniciais por município, rede e edição, de 2005 a 2023. A planilha também inclui aprovação, rendimento, notas do Saeb e metas de algumas edições. | O leitor atual seleciona IDEB observado. Se os componentes forem usados, recuperar o contrato e avaliar a disponibilidade por rede e edição. [IDEB do INEP](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb) |
| PIB | Município e ano, de 2010 a 2023. PIB total em milhares de reais e PIB per capita em reais, a preços correntes. | A planilha traz VAB setorial, com campos indisponíveis em 2022 e 2023. A aba de notas registra mudanças na referência populacional do PIB per capita nesses anos. Usar como contexto econômico, com unidade e ano explícitos. [PIB dos Municípios](https://www.ibge.gov.br/estatisticas/economicas/contas-nacionais/9088-produto-interno-bruto-dos-municipios.html) |

A modelagem de referência combina dimensões de município, calendário e rede. PIB e o fato de projetos têm grão município × ano. IDEB tem município × rede × edição. O relacionamento da TDI com projetos usa código IBGE e ano após consolidar cada fonte no grão necessário. Uma presença documentada pode aparecer como contexto nas duas etapas. A cobertura de presença é apurada no fato de atuação, no grão município e ano.

### Matriz de barramento

| Processo de negócio | Localidade | Ano | Etapa do Fundamental | Rede | Categoria territorial |
| --- | --- | --- | --- | --- | --- |
| Mensuração oficial da TDI pelo INEP | Compartilhada | Compartilhado | Domínio de duas etapas | Fixo `TOTAL` no fato municipal e dimensão no fato complementar | Fixa `TOTAL` no fato municipal e domínio `TOTAL`, `URBANA`, `RURAL` no complementar |
| Registro da atuação do Instituto em fontes abertas | Compartilhada | Compartilhado | — | — | — |

| Fato | Grão da linha | Classificação e regras |
| --- | --- | --- |
| `fato_taxa_distorcao_municipio` | Município, ano e etapa em `TOTAL/TOTAL` | Snapshot periódico anual. Percentual oficial não aditivo. A mediana pondera igualmente os municípios com taxa disponível. |
| `fato_taxa_distorcao_rede_categoria` | Município, ano, etapa, rede e categoria nos demais recortes | Snapshot periódico anual no recorte publicado. As categorias e redes contêm subtotais sobrepostos. Selecionar um recorte explícito. |
| `fato_projetos_ia` | Município e ano com evidência aberta | Fato de atividade sem medida. Cada linha documenta uma presença e guarda a URL de referência. Contagens de presença usam esse grão. |

A matriz registra o desenho atual. Localidade usa o código IBGE como chave de negócio e uma chave determinística no core. Calendário representa o ano de referência. A geografia da DTB 2024 vale para a série desta versão. Nomes e atributos territoriais seguem a edição de referência do pacote. Só haverá histórico por vigência se a análise exigir a geografia da época e existir uma fonte suficiente. As chaves determinísticas atuais atendem à reconstrução integral das tabelas. Uma futura modelagem por vigência exige uma chave independente para cada versão da localidade.

### Contrato de DTB e TDI

- **DTB** — a dimensão de localidade tem uma linha por código IBGE. A sigla é derivada do código de UF e os códigos de região geográfica imediata vêm da DTB de 2024.
- **Staging de TDI** — cada observação da planilha produz duas linhas, `ANOS_INICIAIS` de `FUN_AI_CAT_0` e `ANOS_FINAIS` de `FUN_AF_CAT_0`. O grão é município × ano × categoria × dependência administrativa × etapa. A taxa mantém a escala percentual de 0 a 100 da fonte. O valor `0` permanece zero e o marcador `--` fica nulo, com a linha preservada.
- **Core de TDI** — o fato municipal contém `TOTAL/TOTAL` no grão município × ano × etapa. O fato por rede e categoria contém os demais recortes no grão município × ano × rede × categoria × etapa. Ambos usam a dimensão de localidade e o calendário. A dimensão de rede tem chaves estáveis para o vocabulário municipal do INEP, incluindo `PUBLICA`, sem depender da planilha ou do staging de IDEB.

### Contratos de projetos

**Reconciliação acadêmica local.** O pareamento usa nome normalizado e UF da DTB, com verificação de unicidade no município e ano. O tratamento distingue presença, zero confirmado e presença indeterminada. No ambiente privado, a view lê o Parquet reconciliado e o fato `core.fato_projetos_ia_academico` relaciona o estado às dimensões de localidade e calendário. A conferência de subtotais e campos de alcance permanece no relatório local de reconciliação.

**Extrato de fontes abertas.** O [CSV público](../data/public/projetos_ia_presenca.csv) inventaria `municipio`, `sigla_uf`, `ano`, `fonte_url` e `evidencia`. Cada linha tem uma fonte aberta que situa a atividade no município e no ano. O ano descreve a atividade, que pode ter sido publicada depois. São registros pontuais de ações, formações e programas já documentados. O extrato cobre apenas os municípios e anos verificados.

| Camada | Campos de projetos disponíveis |
| --- | --- |
| Parquet público | `id_municipio`, `ano`, `fonte_url` |
| Staging público | `id_municipio`, `ano_competencia`, `fonte_url` |
| Core | `sk_localidade`, `sk_calendario`, `ano`, `fonte_url`. Cada linha confirma presença registrada. |

O fato público usa exclusivamente `projetos_ia_publicos.parquet`. A saída acadêmica usa `projetos_ia_academico.parquet` e mantém o estado booleano, com nulo para presença indeterminada. As quantidades de projetos, escolas, instituições, beneficiados e percentuais ficam fora dos fatos de presença. Para ampliar o recorte público, documentar o novo município e ano com uma evidência aberta ou a autorização aplicável ao agregado.

### Pendências conhecidas do checkout

Estas observações são da inspeção inicial. O build público de referência cobre DTB, TDI e presença documentada. Consulte o [estado da versão publicada](../PLANO_MELHORIAS.md#s08-t03--publicar-a-versão-autorizada-e-fechar-aceite-s05).

| Área | Divergência identificada por leitura do código | Referências |
| --- | --- | --- |
| Alcance de projetos | A comparação por aba identificou blocos repetidos e divergências em células de subtotal. A comparabilidade de contagens entre programas e edições, a deduplicação e o denominador de percentuais ainda exigem evidência. | [Contratos de projetos](#contratos-de-projetos) e [evidências da S02-T03](#evidência-de-execução-da-s02-t03). |
| IDEB | O leitor entrega IDEB observado, código, município e rede, enquanto o staging também exige UF, metas, notas, aprovação e rendimento. | [Leitores](scripts/data_ingestion.py) e [staging IDEB](models/staging/ideb_municipios.sql). |
| PIB | O leitor seleciona PIB total e per capita como métricas, com cabeçalhos longos normalizados. O staging tem uma CTE incompleta, ainda filtra pela grafia original do código do município e requer colunas setoriais omitidas pelo leitor. O core consome aliases `pib_*` para os campos entregues como `vab_*` e `impostos_liquidos` pelo staging. | [Leitores](scripts/data_ingestion.py), [normalização](scripts/data_processing.py), [staging PIB](models/staging/pib_municipios.sql) e [fato de PIB](models/core/fato_pib_municipios.sql). |

## Metodologia da aplicação

1. **Atuação e alcance.** Exibir presença quando houver evidência para o município e ano. Usar “sem registro no recorte público” quando faltar uma linha no extrato. Exibir contagens apenas quando forem comparáveis e tiverem divulgação autorizada ou origem pública. O percentual de escolas depende de um denominador documentado.
2. **Taxa de distorção idade-série.** Usar a TDI publicada pelo INEP para cada etapa. Exibir o total municipal e a trajetória em percentual. Uma taxa ausente aparece como indisponível e um zero observado permanece 0%.
3. **Referência territorial do MVP.** Para a mesma UF, ano, etapa, categoria e rede, calcular a mediana das taxas municipais disponíveis, com o mesmo peso para cada município. Exibir a cobertura e a diferença em pontos percentuais. Exemplo fictício: município com 21% e mediana de 14% está 7 pontos percentuais acima da referência. A taxa estadual oficial, caso acrescentada depois, será um indicador distinto com fonte identificada.
4. **Interpretação.** Mostrar os anos com projetos registrados junto à trajetória de TDI. Como a base institucional informa atuação agregada, a visualização contextualiza o cenário municipal. Estimar efeito exigiria informações sobre público atendido e desenho de avaliação. Comparações entre etapas e territórios devem manter recorte e janela explícitos.

No perfil de qualidade, registrar linhas, marcadores, zeros, falhas de leitura e perdas por junção por fonte e ano, detalhando município, UF, rede, localização ou etapa onde fizer sentido. Uma ausência permanece nula até haver dado oficial comparável. Registrar separadamente lacunas estruturais, supressões documentadas e causas ainda indeterminadas.

### Denominadores e estados de cobertura

- **Universo municipal da edição.** Usar os códigos presentes no total municipal `TOTAL/TOTAL` da planilha de TDI do ano. Conferir esses códigos e suas UFs com a DTB 2024. Para um recorte de UF, contar somente os municípios da edição naquela UF. Essa regra preserva a cobertura histórica quando a DTB de referência inclui uma chave incorporada em edição posterior.
- **Disponibilidade da TDI.** Por edição, UF, etapa, categoria e dependência, medir as taxas observadas, incluindo zeros, sobre as linhas que a planilha traz no mesmo recorte. O perfil também compara o número de taxas observadas com o universo municipal da edição. Quando um recorte tem zero linhas, o percentual sobre linhas informadas fica indisponível. Esse segundo denominador indica a extensão territorial das observações no recorte.
- **Tipos de lacuna.** Uma linha com marcador de indisponibilidade continua presente com a taxa nula. Uma combinação de município, ano, etapa, categoria e dependência ausente da planilha conta como município sem linha naquele recorte. O perfil registra separadamente marcadores, células vazias, falhas de conversão, valores fora de faixa e perdas de chaves entre camadas. A fonte analisada permite identificar o marcador observado. A causa de cada indisponibilidade fica indeterminada quando a célula traz somente o marcador.
- **Presença documentada.** Contar chaves únicas de município e ano no fato público e dividir pelo universo municipal do mesmo ano e território quando se quiser indicar a extensão do extrato. O resultado mede documentação encontrada no recorte público. O período do extrato atual é 2020 a 2025. Em 2019, o estado é `FORA_PERIODO_EXTRATO`. Dentro do período, a falta de evidência fica como `SEM_REGISTRO_NO_RECORTE_PUBLICO`.
- **Cruzamento.** A consulta resolve a presença e a trajetória separadamente em seus grãos e combina os resultados por código IBGE e ano. A mediana é calculada com o universo da UF antes de filtrar o município. Cada chave pública pode aparecer nas duas etapas. A cobertura conta cada registro uma vez em município × ano. O perfil e a versão de consulta usam a mesma janela declarada do extrato em `config/paths.py`, inclusive nas edições sem presença.

### Evidências da inspeção inicial

- **Projetos:** as seis abas têm contagens municipais preenchidas. Normalizar grafia e espaços revelou de cinco a nove cabeçalhos de contagem por aba anual. O teste exploratório de 2020, 2023 e 2025 encontrou TDI observada dos anos iniciais para todos os municípios que mapeou, com exceções de chaves e linhas repetidas ainda a tratar no conjunto de projetos.
- **TDI:** no total municipal de 2025, a taxa dos anos finais foi maior que a dos iniciais em 5.395 dos 5.571 municípios com ambas as taxas. A amostra de 2023 confirmou zeros registrados e marcadores de ausência. Isso sustenta a apresentação das duas etapas e a preservação de zeros.
- **IDEB:** em 2023, havia marcador de ausência no IDEB observado em 2.622 das 14.497 linhas da amostra de município × rede. Em 153 linhas sem IDEB observado, havia taxa de aprovação preenchida. As duas medidas têm coberturas próprias.

Esses resultados vêm das planilhas de entrada. A cobertura dos Parquets e dos fatos depende de uma execução e reconciliação do pipeline.

## Execução e reprodução

### Preparar um ambiente isolado

O ambiente de referência no Windows usa **CPython 3.12**. A validação usou Python **3.12.14** e as versões fixadas no [requirements.txt](../requirements.txt), incluindo dbt Core **1.12.3**, dbt-duckdb **1.11.0**, DuckDB **1.5.4**, pandas **2.2.3** e PyArrow **25.0.1**.

Com o `uv` disponível, execute os comandos na raiz do projeto em uma sessão PowerShell. Cada execução recebe uma pasta nova em `data/work/`, ignorada pelo Git. O perfil de exemplo é copiado para essa pasta, e `--profiles-dir` seleciona essa cópia. Os comandos exportam as variáveis descritas em [`.env.example`](../.env.example) para a sessão.

```powershell
$projeto = (Get-Location).Path
$dbtProjeto = Join-Path $projeto 'dbt_transformations'
$execucao = Join-Path $projeto ("data/work/" + [guid]::NewGuid().ToString('N'))
$perfil = Join-Path $execucao 'profile'
New-Item -ItemType Directory -Force -Path $perfil, "$execucao/raw", "$execucao/processed" | Out-Null
Copy-Item -LiteralPath "$dbtProjeto/profiles.yml.example" -Destination "$perfil/profiles.yml"

$env:DBT_RAW_DIR = "$execucao/raw".Replace('\','/')
$env:DBT_AMBIENTE = 'publico'
$env:DBT_PROCESSED_DIR = "$execucao/processed".Replace('\','/')
$env:DBT_DB_DEV_PATH = "$execucao/dev.duckdb".Replace('\','/')
$env:DBT_DB_PROD_PATH = "$execucao/core.duckdb".Replace('\','/')
$env:DBT_LOG_PATH = Join-Path $execucao 'logs'
$env:DBT_TARGET_PATH = Join-Path $execucao 'target'
$env:DBT_SEND_ANONYMOUS_USAGE_STATS = 'false'

uv venv --python 3.12 "$execucao/.venv"
$python = Join-Path $execucao '.venv/Scripts/python.exe'
$dbt = Join-Path $execucao '.venv/Scripts/dbt.exe'
uv pip install --python $python -r requirements.txt

& $dbt parse --project-dir $dbtProjeto --profiles-dir $perfil --target dev --no-partial-parse
& $dbt debug --project-dir $dbtProjeto --profiles-dir $perfil --target dev
```

O `parse` interpreta as configurações com a pasta `processed/` vazia. O `debug` abre a conexão DuckDB, criando os arquivos da execução. Confira `dev.duckdb` como catálogo principal e `core.duckdb` anexado com alias `prod`. O staging usa `dev.stg` e o core usa `prod.core` por causa de `+database: prod`, inclusive com `--target dev`.

### Preparar dados e materializar

Para preparar dados, aponte `DBT_RAW_DIR` para a pasta com as edições esperadas ou coloque as entradas na pasta `raw/` da execução. Confira nomes, abas, cobertura e condições de uso. O Python grava os Parquets em `DBT_PROCESSED_DIR`, que o dbt usa para localizar as fontes. Quando executado sem essas variáveis, o Python usa `data/raw/` e `data/processed/` da raiz do projeto.

### Executar somente DTB e TDI

Use a pasta de trabalho isolada e coloque em `raw/` o arquivo `DTB_relatorio_br_municipios_2024.xls` e as sete planilhas `TDI_MUNICIPIOS_<ano>.xlsx` de 2019 a 2025.

```powershell
& $python "$dbtProjeto/scripts/main.py" --dtb-tdi
& $dbt build --project-dir $dbtProjeto --profiles-dir $perfil --target dev --indirect-selection cautious --select '+fato_taxa_distorcao_municipio' '+fato_taxa_distorcao_rede_categoria'
```

A preparação grava `dtb_municipios.parquet` e `taxa_distorcao.parquet`. A seleção do dbt inclui os dois fatos, seus modelos ancestrais e os testes cujas dependências estão todas selecionadas. O escopo usa somente fontes públicas e pode ser executado com DTB e TDI.

### Validar os contratos com a fixture sintética

Na raiz do projeto, use um Python com as [dependências do pipeline](../requirements.txt) e [da aplicação](../aplicacao/requirements.txt) já disponíveis.

```powershell
& $python -B 'dbt_transformations/tests/fixtures/validar.py'
```

Os três CSVs em [tests/fixtures](tests/fixtures/) representam as saídas da preparação, com cinco municípios fictícios em duas UFs e dados de 2019 e 2020. As URLs usam o domínio reservado `example.invalid`. O validador gera os Parquets e executa o `dbt build` com os modelos públicos. Depois, confere tipos, chaves, cardinalidade, grão e valores e chama as funções de consulta da aplicação com uma base DuckDB sintética. Cada execução gera os bancos, o log dbt e o `validacao.json` em uma pasta nova sob `data/work/`. A leitura das planilhas originais e o empacotamento público ficam no fluxo de atualização.

| Caso sintético | Resultado esperado |
| --- | --- |
| Vila Alfa em 2019, PB | Presença fora do período. TDI de 20% e mediana de 30% nos anos iniciais. TDI de 40% e mediana de 50% nos anos finais. Duas taxas disponíveis em cada etapa. |
| Vila Alfa em 2020, PB | Presença documentada. TDI de 0% e mediana de 10% nos anos iniciais. TDI de 30% e mediana de 50% nos anos finais. Três taxas disponíveis entre quatro registros em cada etapa. |
| Vila Delta, PB | Em 2020, sem registro de presença e com linha de TDI indisponível. Em 2019, fora do período de presença e sem linha de TDI. |
| Outra UF e recorte complementar | Vila Epsilon pertence a MG. O recorte urbano municipal de Vila Alfa fica no fato detalhado. Ambos ficam fora da mediana do total municipal da PB. |

### Preparar os projetos e executar o build público

Na execução pública, coloque a DTB em `raw/` e execute o modo de projetos públicos. O leitor usa a DTB e o CSV versionável em `data/public/`. Para validar o MVP completo de dados, deixe também as sete planilhas de TDI e prepare as duas fontes antes de executar o build.

```powershell
& $python "$dbtProjeto/scripts/main.py" --projetos-publicos
& $python "$dbtProjeto/scripts/main.py" --dtb-tdi
& $dbt build --project-dir $dbtProjeto --profiles-dir $perfil --target dev --indirect-selection cautious --select '+fato_projetos_ia' '+fato_taxa_distorcao_municipio' '+fato_taxa_distorcao_rede_categoria'
```

Para construir apenas os projetos, execute o primeiro comando Python e use `--select '+fato_projetos_ia'` no build. A preparação exige somente a DTB entre as planilhas de `raw/`.

Para reproduzir a conferência acadêmica e materializar a base local, use o [comando do ambiente privado](#gerar-a-base-por-ambiente).

### Medir cobertura e perdas

Depois do build público com DTB, TDI e projetos, execute a conferência sobre a pasta com `raw/`, `processed/`, `dev.duckdb` e `core.duckdb`. O comando abre os bancos em modo somente leitura, relê as fontes e grava os resultados em uma pasta nova de trabalho.

```powershell
$saida = Join-Path $projeto ("data/work/perfil-cobertura-" + [guid]::NewGuid().ToString('N'))
& $python "$dbtProjeto/scripts/perfil_cobertura.py" --execucao $execucao --saida $saida
```

| Arquivo | Conteúdo |
| --- | --- |
| `reconciliacao.csv` | Linhas de entrada e saída, chaves perdidas ou extras e valores alterados por fonte, ano, etapa e transição. |
| `leituras_tdi.csv` | Linhas municipais na origem, notas fora do conjunto de dados e códigos da DTB fora do universo anual. |
| `cobertura_tdi.csv` | Denominadores, taxas observadas, zeros, marcadores, conversões e municípios sem linha por ano, UF ou Brasil, etapa, categoria e rede. |
| `cobertura_projetos.csv` | Denominadores e estados do extrato por ano e UF ou Brasil no grão município × ano. |
| `estados_municipais.csv` | Taxa e estado de TDI em `TOTAL/TOTAL`, estado de projetos e URL da evidência no grão município × ano × etapa. |

### Gerar a base de consulta do site

Na sessão do build público validado, use a pasta `$execucao` com o `core.duckdb` e as cópias das oito planilhas públicas em `raw/`. O gerador lê o core em modo somente leitura e confere as chaves e URLs do fato de projetos com o [extrato público](../data/public/projetos_ia_presenca.csv). O nome da nova pasta identifica a versão local.

```powershell
$versao = "consulta-site-" + (Get-Date -Format 'yyyyMMdd-HHmmss')
$saida = Join-Path $projeto "data/work/$versao"
& $python "$dbtProjeto/scripts/preparar_base_consulta.py" --execucao $execucao --saida $saida
```

O gerador grava `consulta.duckdb` e `manifesto.json` em uma pasta temporária. Confere catálogo, tipos, chaves, valores e os hashes das entradas antes de mover a pasta para o destino. O manifesto registra a versão do DuckDB, as edições, as unidades, a cobertura, o tamanho e os hashes do artefato e das entradas, além do esquema das quatro tabelas. O campo `sha256_codigo` identifica o conteúdo dos arquivos de código e configuração usados na versão, com finais de linha normalizados. O pacote fica em `data/work/`, ignorado pelo Git.

| Tabela em `core` | Campos selecionados | Grão e recorte |
| --- | --- | --- |
| `dim_localidade` | `sk_localidade`, `id_municipio`, `nome_municipio`, `sigla_uf`, `nome_uf` | Uma linha por município da DTB 2024, com código IBGE e identificação da UF. |
| `dim_calendario` | `sk_calendario`, `ano_referencia` | Uma linha por edição de TDI, de 2019 a 2025. |
| `fato_taxa_distorcao_municipio` | `sk_localidade`, `sk_calendario`, `etapa_ensino`, `taxa_distorcao` | Município × ano × etapa. Percentual de matrículas em `TOTAL/TOTAL` nos anos iniciais e finais, de 2019 a 2025. |
| `fato_projetos_ia` | `sk_localidade`, `sk_calendario`, `ano`, `fonte_url` | Uma presença documentada por município e ano em fontes abertas, no extrato de 2020 a 2025. |

Os campos mantêm os tipos e as chaves do core. A consulta da mediana da UF e da diferença em pontos percentuais usa os fatos na leitura, com o universo municipal de cada edição e etapa.

### Consultar a trajetória de TDI

Use a [consulta de referência](analyses/trajetoria_tdi.sql) com a base de consulta aberta em modo somente leitura. O exemplo seleciona a série de Campina Grande após o cálculo da referência com todos os municípios de cada UF, ano e etapa. Para conferir o resultado no core de origem, use `"$execucao/core.duckdb"` como primeiro argumento do Python.

```powershell
@'
import sys
from pathlib import Path

import duckdb

banco, consulta = map(Path, sys.argv[1:])
with duckdb.connect(str(banco), read_only=True) as core:
    core.execute("SET schema = 'core'")
    trajetoria = core.execute(consulta.read_text(encoding="utf-8")).df()
amostra = trajetoria[trajetoria.nome_municipio.str.upper().eq("CAMPINA GRANDE")]
print(amostra.sort_values(["ano", "etapa_ensino"]).to_string(index=False))
'@ | & $python - "$saida/consulta.duckdb" "$dbtProjeto/analyses/trajetoria_tdi.sql"
```

Para conferir a cobertura da TDI na referência, divida `municipios_com_tdi` por `municipios_edicao` na UF, ano e etapa. A diferença em pontos percentuais é `taxa_distorcao - mediana_uf`. A mediana dá peso igual a todos os municípios com taxa observada, incluindo o município consultado se houver taxa e todos os zeros publicados. Quando a taxa municipal ou a mediana está indisponível, a diferença também fica indisponível. Para os estados de atuação e sua cobertura, use as saídas do [perfil de cobertura](#medir-cobertura-e-perdas).

### Comandos do fluxo completo

O preparo histórico das 11 planilhas pertence ao diagnóstico acadêmico. Para executá-lo manualmente, use `DBT_AMBIENTE=privado` e os diretórios irmãos `raw/` e `processed/` em uma execução sob `privado/base/execucoes/`. O build dbt completo depende da conciliação dos contratos de IDEB e PIB. O comando por ambiente seleciona apenas os modelos que fazem parte de cada base de consulta.

| Comando na mesma sessão | Uso e condição |
| --- | --- |
| `& $python "$dbtProjeto/scripts/main.py"` | Preparar Parquets depois de conferir as entradas e a pasta de saída. |
| `& $dbt run --project-dir $dbtProjeto --profiles-dir $perfil --target dev` | Materializar views e tabelas depois de validar os dois destinos e o contrato dos Parquets. |
| `& $dbt test --project-dir $dbtProjeto --profiles-dir $perfil --target dev` | Executar os testes aplicáveis sobre os modelos materializados. |

Para concluir a reprodução, conferir esquema e tipos, unicidade no grão, cobertura e chaves sem correspondência antes e depois das junções. Reconciliar projetos por município e ano, taxas por etapa e a base de consulta do site com o core validado. Usar casos com zero, ausência, duplicidade e diferença de unidade. Aplicar as verificações SQL do ambiente quando houver edição de consulta.

### Evidência de execução da S02-T01

Em 19/12/2026, a configuração foi validada em uma cópia limpa do projeto dbt, com diretórios de dados vazios, perfil explícito e artefatos locais à execução. A validação reutilizou um Python 3.12.14 disponível na máquina e conferiu as 92 versões fixadas contra os pacotes já presentes no disco.

| Verificação | Resultado |
| --- | --- |
| `dbt parse --target dev --no-partial-parse` | Código de saída 0, com `Running with dbt=1.12.3`, `Registered adapter: duckdb=1.11.0` e geração de `target/manifest.json`. Nenhum banco foi criado nessa etapa. |
| `dbt debug --target dev` | `Connection test: [OK connection ok]` e `All checks passed!`. Os arquivos de staging e core foram abertos em modo leitura depois do debug. São arquivos distintos dentro da pasta de trabalho. Os hashes SHA-256 dos dois bancos existentes em `data/` permaneceram iguais. |
| Manifesto e Parquet | O manifesto apontou cinco modelos para `dev.stg`, oito para `prod.core` e cinco fontes para a pasta `processed/` isolada. A gravação do Python e a releitura de um Parquet sintético usaram essa mesma pasta. |

### Evidência de execução da S02-T02

Em 19/12/2026, o fluxo foi executado com a DTB 2024 e as sete planilhas municipais de TDI de 2019 a 2025, em destinos isolados. A leitura de conferência usou as planilhas originais e comparou todos os valores por chave com o staging e os fatos.

| Verificação | Resultado |
| --- | --- |
| Ingestão e build | O modo `--dtb-tdi` gerou dois Parquets a partir de oito planilhas. O dbt criou duas views em `stg` e cinco tabelas em `core`, com **41 testes aprovados**. O catálogo de staging tem zero tabelas. |
| DTB e correspondência territorial | 5.571 chaves municipais e 27 siglas. Códigos de município, UF e região imediata conferidos com a DTB. Todas as chaves municipais da TDI encontram a mesma UF na DTB. Há nove variantes de nome entre as fontes, como Augusto Severo e Campo Grande para o código 2401305. A relação usa a chave IBGE. |
| Série municipal | 5.570 municípios por edição de 2019 a 2024 e 5.571 em 2025, com a entrada de Boa Esperança do Norte (5101837). As duas etapas somam 77.982 linhas em `TOTAL/TOTAL`, incluindo 558 zeros. Exemplo conferido em João Pessoa em 2025: 11,7% nos anos iniciais e 21,5% nos anos finais. |
| Equivalência dos fatos | As 459.076 observações de entrada correspondem a 918.152 linhas por etapa, com 77.982 no fato municipal e 840.170 no fato de rede e categoria. Todas as taxas coincidiram com a fonte, inclusive 31.210 zeros e 162.555 nulos. As chaves permaneceram únicas e as junções preservaram as linhas. |
| Qualidade e isolamento | Ruff e SQLFluff passaram nos arquivos alterados no escopo. Os hashes dos bancos e Parquets preexistentes permaneceram iguais. |

### Evidência de execução da S02-T03

Em 19/12/2026, a execução pública usou a DTB 2024, as sete planilhas de TDI e o CSV de presença com fontes abertas. O cruzamento acadêmico foi executado em pasta separada, com registro local das exceções e divergências aritméticas.

- **Validação pública.** O build gerou três views em staging e seis tabelas no core, com **52 testes dbt aprovados**. As chaves e URLs do CSV coincidiram integralmente com o Parquet, a view e o fato. O fato de presença preservou as chaves ao resolver as dimensões de localidade e calendário.
- **Qualidade e isolamento.** Ruff e SQLFluff passaram nos arquivos alterados no escopo. O manifesto aponta o staging de projetos exclusivamente para o Parquet público. A preparação rejeitou entradas com chave duplicada, município incompatível com a UF, fonte ausente, ano fora do recorte e coluna fora do contrato. Os dois fatos de TDI mantiveram o esquema e as 918.152 linhas da execução validada na S02-T02, com igualdade de todos os valores. Os hashes dos Parquets, bancos preexistentes e da planilha institucional conferida permaneceram iguais.

### Evidência de execução da S03-T01

Em 19/12/2026, o perfil releu a DTB 2024, as sete edições municipais de TDI, o CSV de projetos públicos e os artefatos do build isolado da S02-T03. A comparação usou as chaves naturais e os valores das fontes. As 14 entradas auditadas, incluindo planilhas, CSV, Parquets e bancos, conservaram seus hashes.

| Fonte ou caminho | Contagem reconciliada | Perdas, chaves extras e valores alterados |
| --- | ---: | ---: |
| DTB, da planilha à dimensão de localidade | 5.571 municípios | 0 |
| TDI, das planilhas ao Parquet | 459.076 observações antes de abrir as etapas | 0 |
| TDI, das planilhas e do Parquet à view de staging | 918.152 linhas nas duas etapas | 0 |
| TDI, do staging ao fato `TOTAL/TOTAL` | 77.982 linhas | 0 |
| TDI, do staging ao fato por rede e categoria | 840.170 linhas | 0 |
| Projetos públicos, do CSV ao fato | 13 chaves município × ano | 0 |

Todas as chaves municipais da TDI encontram código e UF na DTB. Boa Esperança do Norte (5101837) está fora do universo observado de 2019 a 2024 e entra na edição de 2025. Cada planilha de TDI tem uma linha de nota fora do conjunto municipal. A abertura das etapas duplica as linhas de entrada de forma esperada, uma para cada agregado oficial. No diagnóstico das 918.152 células de TDI, há 755.597 taxas observadas, incluindo 31.210 zeros, e 162.555 marcadores `--` preservados como nulos. Foram observadas zero células vazias, zero marcadores `-`, zero conversões de taxa textual, zero falhas de conversão e zero valores fora da faixa de 0 a 100.

| Edição | Municípios no total por etapa | Zeros no total, iniciais / finais | Taxas indisponíveis por rede e categoria, iniciais / finais | Presenças públicas |
| --- | ---: | ---: | ---: | ---: |
| 2019 | 5.570 | 33 / 2 | 9.419 / 12.695 | Fora do período |
| 2020 | 5.570 | 48 / 1 | 9.692 / 12.829 | 2 |
| 2021 | 5.570 | 48 / 2 | 9.835 / 12.857 | 1 |
| 2022 | 5.570 | 86 / 4 | 10.208 / 12.969 | 2 |
| 2023 | 5.570 | 97 / 6 | 10.622 / 13.042 | 1 |
| 2024 | 5.570 | 103 / 5 | 10.816 / 13.204 | 6 |
| 2025 | 5.571 | 108 / 15 | 11.036 / 13.331 | 1 |

- **TDI do MVP.** A disponibilidade foi de 100% das linhas do total municipal em todas as edições e etapas. Os 558 zeros fazem parte dessa cobertura. Por exemplo, Jacaré dos Homens (AL) tem 0% nos anos finais em 2025, com estado `ZERO_OBSERVADO`.
- **Demais recortes.** Há 677.615 taxas observadas em 840.170 linhas por rede e categoria. A grade territorial tem 485.524 combinações sem linha nesses recortes, contadas por município, ano, etapa, rede e categoria. No recorte rural federal de 2025, por exemplo, a fonte tem 86 linhas em cada etapa, todas com taxa indisponível. Os outros 5.485 municípios da edição ficam sem linha nesse recorte. Nenhuma dessas lacunas surgiu durante uma junção.
- **Extrato de projetos.** No período de 2020 a 2025, há 13 presenças documentadas entre 33.421 chaves município × ano e 33.408 chaves sem registro no recorte público. As 13 chaves têm TDI disponível nas duas etapas. A cobertura de projetos conta as 13 chaves uma vez cada.
- **Verificação dos estados.** A saída municipal contém 77.982 chaves de município, ano e etapa. A conferência com dados sintéticos confirmou o tratamento independente de zero, taxa indisponível e ausência de registro de projetos. O Ruff passou no script de perfil.

### Evidência de execução da S03-T02

Em 19/12/2026, a [consulta de trajetória](analyses/trajetoria_tdi.sql) foi executada sobre o DuckDB público da S02-T03, em modo somente leitura. As **77.982 chaves de município, ano e etapa** conferiram com os estados da S03-T01, incluindo taxas e URLs. A conferência independente em pandas reproduziu as **378 medianas por UF, edição e etapa**, as contagens de cobertura e todas as diferenças em pontos percentuais. A cobertura da TDI foi de 100% em todos esses grupos. Foram verificados 558 zeros e, com valores sintéticos, o cálculo da mediana com duas de três taxas disponíveis e a diferença nula quando falta taxa municipal ou referência.

| Município | Ano | Etapa | TDI municipal | Mediana da UF | Diferença | Cobertura da referência |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Campina Grande (PB) | 2023 | Iniciais | 10,6% | 7,1% | +3,5 p.p. | 223/223 |
| Campina Grande (PB) | 2025 | Iniciais | 9,1% | 5,6% | +3,5 p.p. | 223/223 |
| Campina Grande (PB) | 2023 | Finais | 23,2% | 24,8% | −1,6 p.p. | 223/223 |
| Campina Grande (PB) | 2025 | Finais | 24,7% | 20,6% | +4,1 p.p. | 223/223 |
| Montes Claros (MG) | 2024 | Finais | 6,7% | 10,0% | −3,3 p.p. | 853/853 |
| Jacaré dos Homens (AL) | 2025 | Finais | 0,0% | 13,6% | −13,6 p.p. | 102/102 |

Em Campina Grande, dos anos iniciais de 2023 a 2025, a taxa do município e a mediana da PB caíram 1,5 p.p. Nos anos finais, a taxa municipal subiu 1,5 p.p. e a mediana da PB caiu 4,2 p.p. Os registros de atuação contextualizam a série municipal, cuja população inclui todas as matrículas do recorte. Os casos conferidos descrevem a evolução da TDI no território.

#### Presença e cobertura do extrato público

- As 13 chaves e URLs do CSV conferiram com o fato público. A junção trouxe evidências para 26 linhas da série, duas etapas por chave. As 13 chaves têm TDI nas duas etapas, e a cobertura contabilizou cada município e ano uma vez.
- As 11 fontes abertas sustentam as 13 chaves. Em Montes Claros, a notícia publicada em 2025 confirma a participação no programa de 2024. Uma notícia do SENAI sustenta três chaves em 2024 ao identificar Mogeiro, Ingá e Queimadas. [Prefeitura de Montes Claros](https://educacao.montesclaros.mg.gov.br/noticia/educacao/parceria-pela-educacao-prefeitura-de-montes-claros-recebe-homenagem-do-instituto-alpargatas) · [SENAI Paraíba](https://fiepb.com.br/index.php/senai/noticia/senai-paraiba-participa-projeto-em-escola-municipal-de-mogeiro-em-parceria-com-instituto-alpargatas)
- Foram reconferidos os 196 grupos de cobertura por edição e UF ou Brasil. Há 13 presenças e 33.408 chaves sem registro no recorte público entre as 33.421 chaves de 2020 a 2025. Em 2024, a cobertura foi de 5/223 na PB (2,24%), 1/853 em MG (0,12%) e 6/5.570 no Brasil (0,11%). O percentual de 2019 fica indisponível, pois a edição está fora do período do extrato.
- O CSV local de evidência contém 98 linhas, com sete edições e duas etapas para cada um dos sete municípios com presença documentada. Os hashes do DuckDB, do CSV público e dos três perfis usados na conferência permaneceram iguais. O SQLFluff aprovou a consulta com a configuração local de PostgreSQL.

#### Contagens admissíveis nas fontes públicas

As fontes permitem citar contagens no recorte da ação descrita. Para o indicador municipal, há uma linha de presença por município e ano. A soma de ações ou de escolas únicas exige um inventário do mesmo recorte e evidência de deduplicação. Um percentual de alcance requer o total de escolas elegíveis na mesma rede, etapa, território e ano.

| Município e ano | Contagem documentada e recorte | Fonte |
| --- | --- | --- |
| Guarabira (PB), 2020 | Dois projetos pedagógicos foram premiados no Prêmio de Educação 2020. A unidade é o projeto premiado naquela edição. | [Prefeitura de Guarabira](https://www.guarabira.pb.gov.br/noticia/alunos-da-rede-municipal-de-ensino-se-destacam-na-premiacao-nota-10-do-instituto-alpargatas) |
| Campina Grande (PB), 2023 | O relatório informa 107 escolas municipais urbanas no recorte dos projetos Digital School e Capoeira na Escola. A contagem é reportada para o recorte descrito em conjunto. | [Relatório de Sustentabilidade 2023, p. 81](https://s3.amazonaws.com/alpa.custom.assets/2025/07/04184410/alpargatas-alpargatas-relatorio-completo-2023.pdf#page=81) |
| Campina Grande (PB), 2024 | O registro da iniciativa Capoeira nas Escolas informa a participação de estudantes de 102 escolas da rede municipal. | [Homologação do RankBrasil](https://www.rankbrasil.com.br/Recordes/Materias/0b02/0LLL/0LLL/Maior_Pequi_do_Brasil) |
| Cabaceiras (PB), 2024 | Uma escola municipal identificada recebeu três laboratórios de aprendizagem criativa. A unidade de alcance escolar é a escola. | [SENAI Paraíba](https://fiepb.com.br/noticia/aprendizagem-criativa-senai-apresenta-metodologia-para-municipios-do-cariri-paraibano) |
| Campina Grande (PB), 2025 | O Rugby Educacional estava presente em 27 escolas municipais, 25 urbanas e duas rurais, segundo a prefeitura em março. | [Prefeitura de Campina Grande](https://campinagrande.pb.gov.br/rugby-educacional-conheca-o-esporte-praticado-por-mais-de-7-400-estudantes-da-rede-municipal-de-campina-grande/) |

Os números de Campina Grande cobrem programas e populações escolares diferentes em cada edição. O extrato público de presença preserva o vínculo de cada município e ano com sua fonte. A consolidação de escolas ou projetos no município e o percentual de alcance permanecem indisponíveis com a evidência atual.

### Evidência de execução da S04-T01

Em 19/12/2026, o [gerador](scripts/preparar_base_consulta.py) criou a versão local `consulta-site-20261219-v1` a partir do build público da S02-T03, com DuckDB 1.5.4. O arquivo tem **1.847.296 bytes** e SHA-256 `f63be63b156ff4f2592b041d7b1256d2273536f982f3bda0a23968cf9d4d224c`. O manifesto da execução registra o inventário do banco e o hash de cada entrada. Os dez hashes da origem conferiram com os registrados na S03-T01.

| Verificação | Resultado |
| --- | --- |
| Catálogo e grão | Quatro tabelas em `core`. São 5.571 localidades em 27 UFs, sete anos, 77.982 taxas de TDI e 13 presenças documentadas. Chaves únicas, relacionamentos válidos e tipos conferidos. |
| Reconciliação | Todas as linhas dos campos selecionados coincidiram com o core. As 13 chaves e URLs do fato de projetos coincidiram com o extrato público. |
| Leitura | Uma cópia do DuckDB abriu em outro caminho em modo somente leitura. A tentativa de criar uma tabela nessa conexão foi recusada. O catálogo exportado contém apenas as quatro tabelas do MVP. |
| Trajetória e casos de referência | A consulta da S03-T02 retornou 77.982 linhas idênticas às obtidas no core. As 13 presenças aparecem em 26 linhas, uma por etapa para cada chave de município e ano. Os 558 zeros foram preservados. Nos anos finais de Campina Grande em 2025, 24,7% frente à mediana de 20,6% da PB resultou em +4,1 p.p. Boa Esperança do Norte entrou na edição de 2025 com as duas etapas. |
| Qualidade do gerador | Ruff aplicado diretamente com a configuração local após bloqueio de permissão no lock do runner global. |

### Evidência de execução da S04-T02

Em 19/12/2026, o [atualizador](scripts/atualizar_base_consulta.py) foi executado em uma cópia limpa dos arquivos de trabalho, com as oito planilhas públicas, o extrato público e um perfil dbt novo por execução. A conferência reutilizou Python 3.12.14 e verificou as 92 versões fixadas. Os destinos isolados prevaleceram sobre as variáveis dbt herdadas na sessão de teste. O relatório local está em `data/work/s04-t02-20261219-190612/validacao.json`.

| Verificação | Resultado |
| --- | --- |
| Primeira atualização | O build público aprovou 52 testes dbt e ativou a versão local `consulta-site-egpgcwbm`. |
| Repetição com as mesmas fontes | A versão candidata `consulta-site-npucyuzn` passou nos mesmos 52 testes. Os três Parquets tiveram os mesmos hashes, as quatro tabelas coincidiram integralmente e as 77.982 linhas da trajetória reproduziram a S04-T01. Os arquivos DuckDB tiveram hashes diferentes, e a comparação do conteúdo permitiu reaproveitar a versão ativa. |
| Falha de validação | Na cópia alterada da planilha de 2025, o dbt reprovou `unique_combination_taxa_distorcao` com dois resultados, um por etapa, e a atualização encerrou com código 1. Os modelos e testes dependentes foram pulados pelo dbt. |
| Disponibilidade após a falha | `atual.json` continuou apontando para `consulta-site-egpgcwbm`, com o hash do banco confirmado contra o manifesto válido. A consulta em modo somente leitura retornou as mesmas 77.982 linhas. A base original da S04-T01 também conservou o hash registrado. |
| Qualidade do atualizador | Ruff aprovado com a configuração local, executado diretamente após bloqueio de permissão no arquivo de lock do runner global. |

### Evidência dos ajustes pós-auditoria

A atualização corrigida gerou a versão local `consulta-site-_va2lgwi` em 19/12/2026. O build aprovou 52 testes dbt. A reconciliação registrou zero divergências entre fonte, Parquet, staging e core e zero falhas de conversão ou faixa. O pacote anterior ficou preservado no mesmo diretório de validação.

A consulta de trajetória devolveu 77.982 linhas, incluindo 558 taxas iguais a zero. O resultado conciliou as 98 linhas da amostra histórica e vinculou as 13 presenças às duas etapas, totalizando 26 linhas com fonte. O filtro de Campina Grande em 2025, anos finais, preservou o universo de 223 municípios da PB e devolveu mediana de 20,6% e diferença de +4,1 p.p.

A verificação dirigida rejeitou ano incompatível e chave corrompida. Uma cópia da TDI de 2019 com UF incompatível em `C10` foi reprovada pelo perfil e o controle ativo foi preservado. Os cenários de equivalência distinguiram mudanças na fonte e no código de mudanças apenas no binário intermediário. Ruff e SQLFluff passaram com as configurações locais, executadas diretamente por bloqueio do arquivo de lock do runner global.

Os registros estão em `data/work/revisao-s04-A6t4dP/`. Consulte `aceite.json`, `regressoes-de-entrada.json`, `regressao-uf.json` e `correcao-final.log`.

## Atualização e publicação

### Gerar a base por ambiente

Use Python 3.12 com as versões de [requirements.txt](../requirements.txt). Na raiz do projeto, aponte `$python` para esse interpretador. Escolha uma raiz de dados de trabalho fora dos arquivos versionados. Coloque somente os arquivos esperados na pasta `entradas/` do ambiente escolhido.

| Caminho sob a raiz | Ambiente público | Ambiente privado |
| --- | --- | --- |
| `<ambiente>/entradas/` | `DTB_relatorio_br_municipios_2024.xls` e `TDI_MUNICIPIOS_<ano>.xlsx` de 2019 a 2025. O CSV aberto vem de `data/public/` do checkout. | `DTB_relatorio_br_municipios_2024.xls` e `projetos_IA_2020-2025.xlsx`. Use entradas sintéticas no ensaio. |
| `<ambiente>/base/execucoes/<execução>/` | Cópia de entradas em `raw/`, Parquets em `processed/`, staging em `dev.duckdb` e core em `core.duckdb`. | Mesma estrutura em `privado/`, com relatório de reconciliação em `processed/`. |
| Base de consulta | `publico/base/versoes/<versão>/consulta.duckdb`, identificada em `publico/base/atual.json`. | `privado/base/execucoes/<execução>/consulta-academica.duckdb`, com o fato reconciliado e duas dimensões. |

```powershell
$raiz = Join-Path (Get-Location).Path 'data/work/ambientes'
& $python -B 'dbt_transformations/scripts/atualizar_base_consulta.py' --raiz $raiz --ambiente publico
if ($LASTEXITCODE -ne 0) { throw 'A atualização falhou. Consulte o log da execução.' }
$destino = Join-Path $raiz 'publico/base'
$ativa = Get-Content -LiteralPath (Join-Path $destino 'atual.json') -Encoding UTF8 -Raw | ConvertFrom-Json
$banco = Join-Path $destino $ativa.banco
```

Para o ensaio acadêmico, prepare as duas entradas sintéticas em `privado/entradas/` sob a raiz escolhida para o teste.

```powershell
& $python -B 'dbt_transformations/scripts/atualizar_base_consulta.py' --raiz $raiz --ambiente privado
if ($LASTEXITCODE -ne 0) { throw 'A execução acadêmica falhou. Consulte o log da execução.' }
```

O comando informa o caminho de `consulta-academica.duckdb`. Abra o arquivo localmente com `duckdb.connect(caminho, read_only=True)` usando uma conta com acesso de leitura. O processo precisa de leitura em `entradas/` e de escrita em `base/`. O consumidor precisa somente de leitura no pacote de consulta. As permissões do sistema de arquivos são administradas por identidade e herdadas da pasta do ambiente. Concessão, revogação e uso de dados institucionais reais seguem as etapas da Sprint 09.

Os argumentos `--raiz` e `--ambiente` substituem `--planilhas` e `--destino`. O comando deriva os destinos, valida a lista de entradas e rejeita caminhos redirecionados por links ou junções antes de criar a execução. Cada build usa seu próprio perfil e substitui as variáveis dbt herdadas pelas da execução. Os modelos acadêmicos ficam habilitados apenas no ambiente privado. O empacotador público rejeita entradas e destinos dentro da pasta privada.

### Preparar e validar o pacote público

Obtenha as planilhas nas páginas oficiais da [lista permitida](../aplicacao/fontes_publicas.json). Para a TDI, use a planilha municipal de cada edição e mantenha os nomes locais indicados. Para a DTB, use a planilha de municípios da edição de 2024. O CSV de presença e as URLs por registro estão em [data/public](../data/public/projetos_ia_presenca.csv). Confira os hashes com `Get-FileHash -Algorithm SHA256`. Uma revisão da fonte, da edição ou do extrato exige conferir a procedência e a cobertura e atualizar a lista com os hashes das entradas revisadas.

Use o [build público](#gerar-a-base-por-ambiente) e guarde a versão aprovada em `base/versoes/` e a execução correspondente em `base/execucoes/`. A execução deve ter passado pelos testes dbt e pela reconciliação com as fontes. O validador usa essa versão e essa execução como referências de confiança. Mantenha ambas fora da pasta do pacote.

```powershell
$referencia = Join-Path $destino "versoes/$($ativa.versao)"
$execucao = Join-Path $destino 'execucoes/<execução-da-versão-aprovada>'
$pacote = Join-Path (Get-Location).Path 'data/work/pacote-publico'
$argumentos = @('--referencia', $referencia, '--execucao', $execucao, '--pacote', $pacote)
& $python -B 'aplicacao/pacote_publico.py' gerar @argumentos
if ($LASTEXITCODE -ne 0) { throw 'A geração do pacote público falhou.' }
& $python -B 'aplicacao/pacote_publico.py' validar @argumentos
if ($LASTEXITCODE -ne 0) { throw 'O pacote público foi reprovado.' }
```

Substitua `<execução-da-versão-aprovada>` pelo diretório do build que gerou a versão. Se a atualização reaproveitar a versão ativa, use o build original correspondente ao hash de `core.duckdb` do manifesto. Crie a pasta pai do pacote e escolha um destino novo.

O comando confere os hashes das nove entradas públicas, o hash do core e os hashes do código de geração no checkout. Compara a cobertura, o esquema e os valores das quatro tabelas com a execução. O pacote resultante contém somente `consulta.duckdb` e `manifesto.json`, idênticos aos da versão validada. O manifesto registra fonte, edição, cobertura, tamanho, versão e hashes. O validador reprova falta de manifesto ou procedência aprovada, divergências e arquivos extras. A lista permitida fica no checkout para servir de referência durante a conferência.

Na etapa de publicação autorizada, use os dois arquivos em `aplicacao/pacote/`. O backend os lê na função da aplicação. O diretório servido em `/assets` é `aplicacao/web/`.

### Atualizar a base de consulta em ambiente limpo

Use o [comando do ambiente público](#gerar-a-base-por-ambiente).

Cada atualização cria uma pasta nova em `execucoes/` e copia apenas as planilhas públicas esperadas e o perfil dbt de exemplo. O processo define caminhos próprios para os Parquets, o staging, o core, os logs e o manifesto do dbt. Depois do build público, o atualizador compara chaves e valores da fonte, Parquet, staging e core. Confere edição, código e UF, cobertura municipal e faixa das taxas, inclusive nos recortes complementares. Para a DTB 2024, o único código esperado fora do universo municipal das edições de 2019 a 2024 é Boa Esperança do Norte. Revise a exceção com a fonte oficial quando trocar a edição territorial. Consulte `qualidade/`, `logs/dbt.log` e `target/run_results.json` da execução. A candidata segue para o [gerador](scripts/preparar_base_consulta.py) após a aprovação.

O [atualizador](scripts/atualizar_base_consulta.py) compara os arquivos de origem, o código, a cobertura, o esquema e os valores por chave. O hash binário do DuckDB intermediário pode variar entre builds equivalentes. Se os demais critérios coincidirem, o atualizador reaproveita a versão ativa e a execução candidata permanece disponível em `execucoes/`. Uma candidata aprovada com dados, código ou fontes diferentes vai para `versoes/`. O atualizador troca `atual.json` em uma única operação de substituição. Uma falha antes da troca mantém o pacote anterior disponível. Execute uma atualização por vez no mesmo destino.

Para repetir a conferência de falha, faça uma cópia das planilhas em outra pasta. Na edição de TDI de 2025, altere `F11` de `Urbana` para `Total` na aba `MUNICIPIO`. Na edição usada na validação, isso duplica o recorte `TOTAL/TOTAL` de Alta Floresta D'Oeste (RO). Execute o atualizador com a cópia, apontando para o mesmo destino local já validado. Confira a reprovação do teste de unicidade e compare `atual.json` e o hash do banco ativo antes e depois.

### Reconciliar as duas visões públicas

Em uma cópia isolada da candidata, gere a base com o [comando do ambiente público](#gerar-a-base-por-ambiente). Use as mesmas edições e o mesmo CSV da versão de referência. Com `$banco` resolvido a partir do `atual.json` da execução, rode a suíte HTTP dentro da candidata. O validador inicia uma API local e grava seu JSON em `docs/evidencias/` na própria cópia.

```powershell
$env:ALPARGATAS_DUCKDB = $banco
& $python -B 'aplicacao/validar.py'
```

Compare o esquema e os valores por chave das quatro tabelas com a versão de referência. Na visão de presença, confronte município, ano e URL com o extrato aberto nas duas etapas. Na trajetória, confira as sete edições e compare TDI, mediana e cobertura estadual com o fato municipal. Use os casos de zero observado, taxa indisponível, ausência de registro, ano fora do extrato e filtros inválidos para verificar os estados e códigos HTTP.

Registre o tempo total da atualização e o tempo do dbt separadamente. Para capacidade local, registre o tamanho final da pasta `base/` e do DuckDB de consulta, além do pico amostrado de memória residente do processo de atualização e seus filhos. Os tempos HTTP usam chamadas locais e variam com o hardware e a concorrência. [Evidências da Sprint 07](../PLANO_MELHORIAS.md#s07-t03--reconciliar-as-duas-visões-públicas).

### Validar pull requests

O [workflow de PR](../.github/workflows/validar-pr.yml) executa em Ubuntu 24.04 com Python 3.12. O token recebe `contents: read` e o checkout desativa a persistência da credencial. As duas Actions usadas estão fixadas por SHA. [Sintaxe de permissões](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#permissions) · [Uso seguro de Actions](https://docs.github.com/en/actions/reference/security/secure-use).

O [verificador](../.github/scripts/verificar_arquivos.py) lê os caminhos e modos do índice Git antes da instalação das dependências. A regra de `data/` admite apenas o CSV público revisado. A checagem também rejeita arquivos de ambiente e perfis locais, bancos, planilhas, notebooks, arquivos compactados, chaves, diretórios de build e entradas Git que redirecionem para outros arquivos ou repositórios. Em caso de reprovação, o log identifica o caminho e a regra sem ler o conteúdo. A verificação incide sobre toda a árvore que o PR produziria. O PR de validação precisa ter uma base compatível com a candidata da refatoração.

Após essa checagem, o runner instala as bibliotecas necessárias à fixture com as restrições dos arquivos de dependências existentes e executa a [validação sintética](#validar-os-contratos-com-a-fixture-sintética). Para reproduzir os testes com as dependências já disponíveis, execute os comandos abaixo numa cópia Git da candidata.

```powershell
& $python -B '.github/scripts/verificar_arquivos.py'
if ($LASTEXITCODE -ne 0) { throw 'A árvore contém arquivos proibidos.' }
& $python -B 'dbt_transformations/tests/fixtures/validar.py'
if ($LASTEXITCODE -ne 0) { throw 'Os contratos da fixture falharam.' }
```

A proteção nativa contra push de segredos é administrada nas configurações de segurança do repositório. A checagem por caminhos acontece no CI do PR. [Configuração de push protection](https://docs.github.com/en/code-security/how-tos/secure-your-secrets/prevent-future-leaks/enable-push-protection).

### Evolução e publicação

A versão publicada da refatoração usa o pacote `consulta-site-kwoek9q0`. O [plano](../PLANO_MELHORIAS.md#s08-t03--publicar-a-versão-autorizada-e-fechar-aceite-s05) registra o aceite em produção. Use o [runbook](../RUNBOOK.md#voltar-à-última-versão-válida) para consultar o procedimento de retorno.
- **Evolução por APIs:** substituir a obtenção manual de uma fonte por uma API governamental quando o endpoint cobrir o mesmo recorte, oferecer estabilidade e permitir reconciliação com a publicação de referência. A ingestão automatizada preserva o contrato que a transformação e a interface consomem. Agendamento só entra com frequência de atualização, evidência de benefício e forma simples de detectar falhas.
- **Publicação do site.** A primeira publicação usa a versão do DuckDB validada para o MVP. A autora autorizou manter os materiais históricos da entrega acadêmica disponíveis. Para atualizar a aplicação, valide a nova versão da base e confira as respostas no domínio publicado.
