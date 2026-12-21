# Impacto Educacional Instituto Alpargatas

Dashboard público que reúne registros de atuação do Instituto Alpargatas e dados de distorção idade-série (TDI) do INEP. O projeto é acadêmico e independente, com origem na disciplina de Análise de Dados da UFPB.

[Abrir o dashboard público](https://alpargatas-impacto-educacional.vercel.app/)

## O que o projeto investiga

Onde e quando há registro público de atuação do Instituto Alpargatas? Como a TDI evoluiu nesses municípios?

- **Trajetória da TDI.** Consulte a taxa municipal de 2019 a 2025 nos anos iniciais e finais do Ensino Fundamental. Compare com a mediana das taxas municipais disponíveis na mesma UF, edição e etapa.
- **Presença documentada.** Consulte a fonte de cada um dos 13 registros de município e ano, em sete municípios da PB e de MG, entre 2020 e 2025.

A análise descreve a trajetória dos municípios e os registros de atuação. Estimar o efeito dos projetos sobre os estudantes exigiria identificar quem recebeu cada ação, quando e em quais condições.

## Visões do dashboard

### Trajetória da TDI

![Trajetória da TDI em Campina Grande](docs/imagens/trajetoria.jpg)

### Presença documentada

![Presença documentada por município](docs/imagens/presenca.jpg)

## Declaração de disponibilidade de dados

O [extrato público de presença](data/public/projetos_ia_presenca.csv) traz as fontes dos registros. No período de 2020 a 2025, há 13 presenças documentadas entre 33.421 chaves de município e ano. As demais chaves aparecem como **sem registro no recorte público**. A edição de TDI de 2019 fica **fora do período do extrato**.

A base de consulta usa as [planilhas municipais de TDI do INEP](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/taxas-de-distorcao-idade-serie) de 2019 a 2025 e a [Divisão Territorial Brasileira do IBGE](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/divisao-regional/23701-divisao-territorial-brasileira.html) de 2024. A [lista de fontes conferidas](aplicacao/fontes_publicas.json) registra as edições e os hashes SHA-256. A planilha institucional e os derivados de uso acadêmico ficam sob acesso restrito, fora do pacote público.

## Como funciona e como executar

Python e pandas preparam as fontes em Parquet. O dbt cria as views de staging e materializa fatos e dimensões no DuckDB. O pacote público leva duas dimensões e dois fatos. A API FastAPI consulta esse pacote em modo somente leitura e entrega os resultados à interface em HTML, CSS e JavaScript.

Use Python 3.12 e as dependências fixadas do [pipeline](requirements.txt) e da [aplicação](aplicacao/requirements.txt). O guia traz os passos em PowerShell para [preparar o ambiente](dbt_transformations/GUIA_INTERNO.md#preparar-um-ambiente-isolado), [gerar a base pública](dbt_transformations/GUIA_INTERNO.md#gerar-a-base-por-ambiente), [validar com dados sintéticos](dbt_transformations/GUIA_INTERNO.md#validar-os-contratos-com-a-fixture-sintética) e [executar a aplicação](dbt_transformations/GUIA_INTERNO.md#aplicação-da-sprint-05).

## Documentação complementar

| Documento | Quando consultar |
| --- | --- |
| [Contexto](CONTEXTO.md) | Entender o objetivo e o escopo da aplicação. |
| [Arquitetura](ARQUITETURA.md) | Acompanhar o caminho das fontes ao dashboard. |
| [Metodologia](METODOLOGIA.md) | Interpretar a TDI, a mediana e a presença documentada. |
| [Validação](VALIDACAO.md) | Conferir os critérios de reconciliação e aceite. |
| [Runbook](RUNBOOK.md) | Atualizar a base, diagnosticar falhas e voltar a uma versão validada. |
| [Changelog](CHANGELOG.md) e [plano](PLANO_MELHORIAS.md) | Consultar mudanças e evidências do projeto. |
