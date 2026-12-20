# Projetos do Instituto Alpargatas e contexto educacional

**Projeto acadêmico independente**, originado na disciplina de Análise de Dados da UFPB e desenvolvido como portfólio de engenharia e análise de dados. As análises desta versão são de responsabilidade da autora do portfólio.

[Abrir o dashboard público](https://alpargatas-impacto-educacional.vercel.app/)

## O que o projeto investiga

**Onde e quando há registro público de atuação do Instituto Alpargatas e como evoluiu a defasagem escolar nesses municípios?**

O extrato de fontes abertas identifica municípios e anos com evidência de atuação. Os dados do INEP mostram a distorção idade-série, que indica a parcela de matrículas com atraso escolar. O IBGE fornece os códigos e a divisão territorial usados para relacionar as fontes.

A aplicação oferece duas formas de explorar os dados:

- **Atuação por município e ano.** Consultar os registros de presença e a fonte pública de cada registro. As contagens disponíveis descrevem ações específicas. A consolidação de escolas e projetos por município depende de recortes comparáveis e deduplicados.
- **Trajetória educacional.** Acompanhar a taxa de distorção nos anos iniciais e finais do Ensino Fundamental e compará-la com a mediana dos municípios da mesma UF, no mesmo ano e etapa. A mediana é o valor central das taxas municipais disponíveis e serve como referência de um município típico.

O nível de análise é o município. As séries descrevem o território e os registros das ações. Estimar o efeito dos projetos sobre os estudantes exigiria identificar quem recebeu cada ação, quando e em quais condições.

## Dados utilizados

| Fonte | Período ou edição na cópia analisada | Uso |
| --- | --- | --- |
| Registros públicos sobre o Instituto Alpargatas | 13 registros de município e ano, em sete municípios de PB e MG, de 2020 a 2025 | Presença documentada em fontes abertas. [Extrato e fontes por registro](data/public/projetos_ia_presenca.csv) |
| INEP | Distorção idade-série municipal de 2019 a 2025 | Comparação anual entre municípios e etapas do Ensino Fundamental. [Taxas de distorção idade-série](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/taxas-de-distorcao-idade-serie) |
| IBGE | Divisão Territorial Brasileira de 2024 | Identificação dos municípios, UFs e regiões geográficas. [Divisão Territorial Brasileira](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/divisao-regional/23701-divisao-territorial-brasileira.html) |
| INEP e IBGE | IDEB dos anos iniciais até 2023 e PIB municipal de 2010 a 2023 | Fontes de contexto já presentes no projeto, para análises posteriores conforme a pergunta e a cobertura. [IDEB](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb) · [PIB dos Municípios](https://www.ibge.gov.br/estatisticas/economicas/contas-nacionais/9088-produto-interno-bruto-dos-municipios.html) |

A planilha original do Instituto foi disponibilizada para o trabalho acadêmico e fica na preparação local. De 2020 a 2025, a ausência de uma evidência aparece como **sem registro no recorte público**. A edição de TDI de 2019 está **fora do período do extrato**. Uma taxa disponível de 0% aparece como **zero observado**. Uma linha com a taxa ausente aparece como **taxa indisponível**.

### Declaração de disponibilidade de dados

O extrato de presença está disponível neste repositório, com a URL da fonte de cada registro. As planilhas usadas para reproduzir a base de consulta estão nos portais oficiais do INEP (TDI municipal de 2019 a 2025) e do IBGE (DTB 2024). A lista permitida identifica as edições, os nomes locais e os hashes SHA-256 das cópias conferidas. [Extrato público](data/public/projetos_ia_presenca.csv) · [Lista permitida](aplicacao/fontes_publicas.json).

A base de consulta reúne a presença documentada, a TDI do total municipal nos anos iniciais e finais do Ensino Fundamental e as dimensões de município e ano. A planilha institucional e os derivados de uso acadêmico ficam sob acesso restrito, fora do pacote. Para reproduzir ou atualizar a base, obtenha as cópias públicas, gere uma versão reconciliada e confira o pacote com o manifesto dessa execução. [Procedimento de preparação e validação](dbt_transformations/GUIA_INTERNO.md#preparar-e-validar-o-pacote-público).

## Como funciona e como usar

O pipeline usa **Python e pandas** para preparar as planilhas em Parquet. O **dbt** organiza as transformações em views de staging e grava apenas as tabelas de fatos e dimensões no `core` do DuckDB.

Na aplicação, o navegador envia os filtros ao backend. O backend consulta os fatos e dimensões por SQL em uma versão validada do DuckDB, aberta em modo somente leitura, e devolve os resultados para a interface. [Executar a aplicação e validar](dbt_transformations/GUIA_INTERNO.md#aplicação-da-sprint-05).

O pacote público pode ser reproduzido com as planilhas do INEP e do IBGE e o extrato aberto do projeto. A reconciliação acadêmica tem uma execução local separada, validada com dados sintéticos. [Executar por ambiente](dbt_transformations/GUIA_INTERNO.md#gerar-a-base-por-ambiente).

**Estado atual.** A DTB 2024 e as taxas oficiais de distorção idade-série de 2019 a 2025 foram conciliadas com as tabelas dimensionais em DuckDB. O fato de projetos usa o extrato de presença documentada em fontes públicas. A aplicação na Vercel oferece as visões de trajetória e presença. A API identifica a versão de consulta em cada resposta de análise. A atualização da base usa uma pasta isolada e valida a candidata antes de ativá-la. O manifesto identifica os dados e o código de cada versão. [Evidências da atualização](dbt_transformations/GUIA_INTERNO.md#evidência-de-execução-da-s04-t02) · [Acompanhar o trabalho](PLANO_MELHORIAS.md).

A taxa do total municipal está disponível para todos os municípios observados no INEP em cada edição e etapa, incluindo os zeros publicados. O extrato de atuação documenta 13 registros entre as 33.421 chaves de município e ano de 2020 a 2025. [Perfil de cobertura](dbt_transformations/GUIA_INTERNO.md#evidência-de-execução-da-s03-t01).

A comparação da TDI municipal com a mediana da UF foi validada de 2019 a 2025 nas duas etapas. Em Campina Grande (PB), entre 2023 e 2025, a taxa caiu de 10,6% para 9,1% nos anos iniciais e subiu de 23,2% para 24,7% nos anos finais. As fontes abertas também documentam o alcance de ações específicas. A cobertura do extrato é calculada por município e ano com presença documentada. [Indicadores e casos conferidos](dbt_transformations/GUIA_INTERNO.md#evidência-de-execução-da-s03-t02).

## Visões da aplicação

As capturas mostram a aplicação local com dados da versão de consulta validada.

### Trajetória da TDI

![Trajetória da TDI em Campina Grande](docs/imagens/trajetoria.jpg)

### Presença documentada

![Presença documentada por município](docs/imagens/presenca.jpg)

[Evidência da API](docs/evidencias/s05-t01-api.json) · [Inspeção da interface](docs/evidencias/s05-t01-interface.json)

## Manutenção e próximos passos

O primeiro fluxo terá atualização sob demanda, com passos repetíveis, validação antes de disponibilizar uma nova versão e registro das fontes utilizadas. A coleta por APIs governamentais é uma evolução prevista para quando houver cobertura e estabilidade compatíveis com as planilhas. A preparação dos dados e a aplicação serão mantidas independentes da forma de obtenção das fontes.
