# Arquitetura do Projeto

## Fluxo em 5 etapas

| Etapa | Entrada | Saída |
| --- | --- | --- |
| Fontes públicas | Planilhas de TDI do INEP, DTB do IBGE e CSV de presença documentada | Entradas identificadas por edição e origem. |
| Preparação em Python | Entradas públicas em pasta isolada | Três Parquets para DTB, TDI e presença, com chaves municipais normalizadas. |
| Transformação com dbt | Parquets preparados | Views no staging e tabelas dimensionais em `prod.core`. O catálogo `prod` é usado também com `--target dev`. |
| Pacote público | Recorte reconciliado do core | `consulta.duckdb` e `manifesto.json` da mesma versão. |
| Aplicação | Filtros de UF, município, ano e etapa | FastAPI consulta o DuckDB em modo somente leitura e devolve JSON à interface. |

O build do ambiente público validado na Sprint 07 tem três views de staging e seis tabelas no core. O pacote para o dashboard leva quatro dessas tabelas. Consulte os contratos e os demais recortes no [guia técnico](dbt_transformations/GUIA_INTERNO.md#matriz-de-barramento).

## Tabelas do pacote público

| Tabela | Grão |
| --- | --- |
| `dim_localidade` | Município, identificado pelo código IBGE. |
| `dim_calendario` | Ano de referência. |
| `fato_taxa_distorcao_municipio` | Município × ano × etapa, no recorte municipal total. |
| `fato_projetos_ia` | Município × ano com presença documentada. |

## Atualização

A atualização é sob demanda. Cada execução usa uma pasta própria e valida a candidata antes de ativar a base. O manifesto registra as fontes, a cobertura e os hashes da versão. A preparação acadêmica roda em ambiente separado. Veja os passos no [runbook](RUNBOOK.md).
