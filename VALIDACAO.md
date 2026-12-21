# Validação e Reconciliação

## O que conferir

| Objeto | Critério |
| --- | --- |
| DTB e TDI | Conferir edição, código IBGE e UF. Comparar chaves e valores da fonte, Parquet, staging e core. Preservar os zeros e os marcadores de taxa ausente. |
| Taxa municipal | Confirmar a taxa oficial de cada etapa no recorte municipal `TOTAL/TOTAL`, na escala de 0 a 100. Comparar o mesmo ano, etapa, rede e localização. |
| Presença documentada | Comparar município, ano e URL com o extrato. A chave município × ano é única no fato. Ao cruzar com TDI, a visualização por etapa conserva a mesma chave e a mesma fonte de presença. |
| Referência territorial | Recalcular a mediana com as taxas disponíveis da mesma UF, edição e etapa. Incluir os zeros e conferir o número de municípios considerados. |
| Pacote de consulta | Conferir esquema, chaves, valores e cobertura com a execução aprovada. Comparar o SHA-256 do DuckDB com o manifesto da própria versão. |

## Como validar

- O [build público](dbt_transformations/GUIA_INTERNO.md#gerar-a-base-por-ambiente) roda os testes dbt e reconcilia as fontes antes da ativação. Os testes cobrem unicidade, nulidade, relacionamentos e domínios. Os [testes singulares](dbt_transformations/tests/) verificam chaves no grão de cada modelo.
- A [fixture sintética](dbt_transformations/GUIA_INTERNO.md#validar-os-contratos-com-a-fixture-sintética) cobre as duas etapas e permite conferir zero, taxa indisponível, ausência de linha e cobertura do extrato.
- O [roteiro da API](dbt_transformations/GUIA_INTERNO.md#reconciliar-as-duas-visões-públicas) verifica as duas visões, filtros inválidos e a disponibilidade dos arquivos públicos. O banco abre em modo somente leitura e o DuckDB e o manifesto ficam fora das rotas estáticas.

## Referência de aceite

A versão `consulta-site-kwoek9q0` tem quatro tabelas, 77.982 linhas de TDI de 2019 a 2025 e 13 presenças documentadas de 2020 a 2025. O build de referência aprovou 52 testes dbt e a reconciliação voltou sem divergências. Em Campina Grande, em 2025 nos anos finais, a TDI foi de 24,7%, com mediana de 20,6% e 223 municípios na referência. Esses números descrevem as entradas dessa versão. Ao trocar uma edição ou atualizar o extrato, reconcilie as novas chaves e valores com as fontes. [Procedimento de conferência](dbt_transformations/GUIA_INTERNO.md#reconciliar-as-duas-visões-públicas).
