# Dicionário de métricas e contratos de dados — Impacto Educacional Instituto Alpargatas

## Escopo e fontes oficiais

Este guia cobre o painel **Território e Educação**. As [regras de negócio](regras-negocio.md) definem recorte e interpretação. O [YAML do core](../dbt_transformations/models/core/schema.yml) mantém colunas e testes. A [lista de fontes](../aplicacao/fontes_publicas.json) identifica os arquivos e versões admitidos no pacote público.

## Métricas

| Métrica | Cálculo e grão de exibição | Filtros e exceções | Implementação |
| --- | --- | --- | --- |
| **TDI** | Percentual oficial de matrículas com defasagem idade-série de dois anos ou mais, por município, edição e etapa. | Ensino Fundamental, anos iniciais ou finais, Total/Total na visão municipal. Preserve a taxa publicada, inclusive zero. | [Fato municipal](../dbt_transformations/models/core/fato_taxa_distorcao_municipio.sql) |
| **Mediana municipal da UF** | Mediana das taxas municipais disponíveis, por UF, edição e etapa. Cada município com taxa disponível contribui uma vez. | Inclui taxas iguais a zero. Com taxas 0%, 8% e 18%, a mediana é 8%. A série estadual oficial tem definição própria. | [Trajetória](../aplicacao/consultas/trajetoria.sql) |
| **Projetos, instituições e beneficiados** | Três contagens distintas, informadas pela fonte institucional ou produzidas pelo gerador. Grão de município × ano. | A etapa altera apenas a taxa de TDI da tela. Preserve a distinção entre contagem zero, ausência do registro e cobertura fora do ano. | [Presença](../aplicacao/consultas/presenca.sql) |

## Contratos de dados

| Conjunto | Grão, chave e cobertura | Checagens e uso |
| --- | --- | --- |
| **DTB municipal** | Uma linha por localidade municipal do recorte da DTB 2024. Código IBGE `id_municipio` e chave `sk_localidade`. | Chaves preenchidas e únicas. Fonte da dimensão territorial, da UF e do município nas consultas. |
| **TDI municipal** | Uma taxa por município × edição × etapa, com recorte Total/Total nas edições 2019–2025 do painel local. | Valide domínio da taxa, cardinalidade e integridade com localidade e calendário. O fato por rede e categoria tem outro grão. |
| **Projetos e alcance** | Um registro por código IBGE × ano. `nr_projetos`, `nr_instituicoes` e `nr_beneficiados`. Sintético de 2019–2025 e real de 2020–2025. | Confira unicidade, cobertura, contagens e modo da base. A versão institucional é restrita à execução local autorizada. |
| **Base DuckDB e API** | A base de consulta reúne as dimensões de localidade e calendário e os fatos de TDI municipal e de projetos. `/api/territorios` e `/api/analise` atendem os filtros da interface. | O [manifesto e o empacotador](../aplicacao/pacote_publico.py) verificam a procedência. A [API](../aplicacao/app.py) abre o banco em modo somente leitura. |

As fontes de IDEB e PIB integram o acervo complementar. As consultas do painel usam DTB, TDI e projetos.

## Alterações e evidências

Em mudanças de contrato, confira chaves, grão, cobertura, valores nulos e totais. Use o [validador com dados sintéticos](../dbt_transformations/tests/fixtures/validar.py) e documente versão, parâmetros e resultado no plano existente.
