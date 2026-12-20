# AGENTS.md — alpargatas-impacto-educacional

## Escopo e decisões

- Este é um projeto acadêmico independente de engenharia e análise de dados. A pergunta principal relaciona os registros de projetos e alcance do Instituto Alpargatas à trajetória da distorção idade-série municipal. A primeira versão cobre anos iniciais e finais do Ensino Fundamental. IDEB e PIB servem de contexto quando a análise justificar.
- O produto é uma aplicação analítica web pública. O frontend envia os filtros ao backend, que executa consultas SQL em modo somente leitura no DuckDB e devolve os resultados ao site. **Neon, Metabase e BI empresarial estão fora do escopo do MVP.** O pipeline usa Python, pandas, Parquet, DuckDB e dbt Core com dbt-duckdb. Preserve versões e dependências existentes enquanto a reprodução estiver em validação.
- A preparação grava Parquets, o staging usa views e o `core` é a única camada com tabelas materializadas, exclusivamente fatos e dimensões. A aplicação consulta esses modelos dimensionais. As combinações de dados para a interface são feitas pelas consultas do backend.
- Adote a solução mais simples que satisfaça os requisitos. Priorize ferramentas leves, gratuitas, de código aberto e fáceis de manter. Para uma solução mais complexa, registre o ganho demonstrável, o custo de operação e a evidência de que uma alternativa simples é insuficiente.
- Prepare o projeto para uso prolongado, com mínima intervenção manual. Mantenha a obtenção das fontes separada das transformações e da interface por meio dos formatos e contratos existentes. APIs governamentais são evolução futura e só entram quando a fonte, os campos, a comparabilidade e a confiabilidade estiverem demonstrados. Evite criar conectores, serviços, abstrações ou agendamentos antes dessa necessidade.

## Dados e metodologia

- Separe fontes públicas, originais de uso acadêmico e extratos liberados. Preserve dados de referência. Na aplicação, use registros já públicos ou o recorte autorizado para divulgação, com procedência, cobertura e identificação de projeto acadêmico independente.
- Preserve a unidade de cada fato (município e ano, com rede, categoria ou etapa quando aplicável). Junte projetos e indicadores por código IBGE e ano. Valide nomes e UFs antes de mapear o código. Reconcilie chaves, granularidade, multiplicidade e totais ao alterar um contrato.
- Distinga zero confirmado, ausência de registro de projetos e taxa indisponível. Use os agregados oficiais de cada etapa. Compare taxas na mesma edição, etapa, rede e categoria. A referência territorial do MVP é a mediana dos municípios da UF no recorte, com cobertura documentada.
- Confirme o significado das colunas repetidas do Instituto, dos subtotais, das contagens de alcance e do denominador de qualquer percentual antes de divulgá-los. Contagem de participantes ou escolas exige evidência de deduplicação para ser tratada como pessoas ou instituições únicas. Interprete as análises como descritivas.

## Estrutura do repositório

Use a [estrutura clássica do Cookiecutter Data Science](https://cookiecutter-data-science.drivendata.org/) como referência prioritária para organizar este portfólio de engenharia de dados com dbt e aplicação web. Preserve a separação por responsabilidade e crie diretórios conforme o trabalho exigir.

| Responsabilidade no CCDS | Convenção deste projeto |
| --- | --- |
| Entrada e reprodução | `README.md` apresenta o objetivo, o uso e o acesso às fontes. `requirements.txt` fixa as dependências do pipeline e `aplicacao/requirements.txt` as da aplicação. Os comandos reproduzíveis em PowerShell ficam no guia técnico. Adote um `Makefile` somente se houver necessidade de um ponto de entrada comum. |
| `data/raw/` e `data/external/` | Guarde os originais em `data/raw/` ou na pasta de entrada configurada para cada ambiente. A origem externa, como INEP ou IBGE, é identificada por fonte e edição. Trate os originais como imutáveis e faça correções via código sobre cópias ou derivados. Mantenha as entradas públicas e institucionais em ambientes separados. |
| `data/interim/` e `data/processed/` | Use `data/work/` ou o destino configurado para intermediários, catálogos, logs e resultados de execução. Os Parquets preparados ficam em `data/processed/` ou no `processed/` isolado. O dbt lê esses Parquets e materializa a camada dimensional de consulta no DuckDB. |
| `src/` | O código reutilizável de ingestão e preparação fica em `dbt_transformations/scripts/`. Modelos SQL, testes e fixtures sintéticas ficam em `dbt_transformations/`. API, consultas da interface e frontend ficam em `aplicacao/`. |
| `docs/`, `references/` e `reports/figures/` | O guia técnico e os YAMLs do dbt concentram fontes, metodologia e contratos. `docs/evidencias/` e `docs/imagens/` guardam evidências e figuras revisadas para divulgação. Mantenha relatórios gerados e saídas exploratórias na área de trabalho. Crie pastas dedicadas a referências ou relatórios quando houver material que justifique essa separação. |
| `notebooks/` e `models/` | Use notebooks somente para exploração local. Numere-os na ordem de leitura ou execução, por exemplo `01-coleta-dados.ipynb` e `02-analise-exploratoria.ipynb`, e importe dos scripts a lógica reutilizável. Mantenha notebooks fora do Git, conforme o CI atual. A pasta raiz `models/` é reservada a artefatos de modelos treinados, caso o projeto passe a usá-los. Os modelos SQL do dbt ficam em `dbt_transformations/models/`. |
| `LICENSE` | A refatoração ainda não tem licença própria na raiz. A inclusão depende da definição da licença do projeto pela autora. Preserve os avisos de licença de componentes de terceiros e as condições de uso das fontes. |

- Mantenha fora do Git dados brutos e intermediários, bancos locais, modelos treinados, notebooks, pacotes de publicação, ambientes virtuais, caches, credenciais e perfis reais. Em `data/`, permita apenas o CSV de presença revisado. A cópia pública em `aplicacao/web/` deve permanecer idêntica ao extrato aprovado. `.env.example` contém apenas configuração de exemplo sem segredos. Use o `.gitignore` para evitar inclusões acidentais e o verificador do CI para conferir a árvore de um PR.
- Documente no README onde obter as fontes e referencie no guia as edições, as condições de acesso, os hashes quando disponíveis e os comandos de geração. Use o fluxo atual de fontes, scripts e manifestos para reproduzir os dados. Considere DVC somente se houver necessidade demonstrada de versionar datasets e autorização para o armazenamento correspondente.

### Organização do projeto dbt

Mantenha `dbt_transformations/` como projeto dbt dedicado dentro do mesmo repositório. O `dbt_project.yml` define a raiz do projeto dbt, usada com `--project-dir`. O Cookiecutter orienta a organização do repositório inteiro. O guia do dbt orienta modelos, macros, análises, fontes e testes dentro dessa pasta. [Guia de estrutura do dbt](https://docs.getdbt.com/best-practices/how-we-structure/1-guide-overview).

- Use `models/staging/` para views de preparação por fonte. Mantenha as junções entre fontes e as agregações de negócio nas camadas seguintes. Transformações sobre uma única fonte podem ficar no staging, como converter as colunas de TDI por etapa em linhas. Documente o grão, as fontes e os testes nos YAMLs da camada.
- Use `models/core/` como camada dimensional de consumo, com tabelas de fatos e dimensões em DuckDB. Preserve os nomes e prefixos atuais, como `dim_` e `fato_`. Crie `models/intermediate/` quando uma transformação complexa precisar de validação própria ou uma regra tiver uso em mais de um modelo.
- Mantenha ingestão, preparação de Parquets e orquestração em `dbt_transformations/scripts/`. Considere mover a ingestão para uma pasta irmã, como `src/`, se ela passar a ter fontes ou ciclo de execução próprios. Nesse caso, confira os caminhos usados pelo atualizador, pelo CI e pelo empacotador, além dos hashes de código no manifesto.

## Execução e validação

- Comece pelo [README](README.md), pelo [guia técnico](dbt_transformations/GUIA_INTERNO.md) e pela tarefa vigente no [plano](PLANO_MELHORIAS.md). Consulte o `dbt_project.yml`, os modelos e os YAMLs afetados ao revisar contratos.
- Antes de qualquer execução com escrita, confirme entradas e destinos. O core usa o alias DuckDB `prod` mesmo com `--target dev`. Para gerar as bases, execute `dbt_transformations/scripts/atualizar_base_consulta.py` com `--raiz` e `--ambiente`. O comando isola entradas, Parquets, catálogos e saídas. O [guia](dbt_transformations/GUIA_INTERNO.md#gerar-a-base-por-ambiente) documenta os comandos e as permissões.
- Para mudanças de modelo, aplique as validações SQLFluff e dbt pertinentes previstas nas regras do ambiente. Confira esquema, chaves, cardinalidade, cobertura, unidades e reconciliação de valores. Registre resultados da execução atual e as validações pendentes.

## Documentação, acompanhamento e Git

- **Uma tarefa só está concluída quando a documentação afetada estiver atualizada e a evidência de validação estiver registrada no plano.** Use o README para a visão pública, o guia para execução e metodologia, os YAMLs para descrever os modelos e o plano para status, dependências e decisões futuras. Atualize o material no mesmo trabalho que muda código, regra de negócio ou estrutura.
- Mantenha uma entrada simples para quem chega ao projeto. Use nomes de arquivos e diretórios claros. Reaproveite os documentos existentes e remova referências obsoletas quando a mudança correspondente for verificada. Separe capacidade observada, proposta e evolução futura.
- Antes de editar, confira o Git e preserve mudanças existentes. Garanta que documentação, contratos, código e estrutura descrevam a mesma versão. Na hora de versionar, confira quais referências e arquivos chegam ao remoto. Commit, branch, push, publicação, instalação e escritas externas seguem as autorizações da sessão.
