# Runbook Operacional

## Atualizar a base pública

1. Obtenha a DTB, as sete planilhas municipais de TDI e confira as fontes e hashes da [lista permitida](aplicacao/fontes_publicas.json). O CSV de presença vem do checkout.
2. Siga a [preparação do ambiente](dbt_transformations/GUIA_INTERNO.md#preparar-um-ambiente-isolado) e rode o atualizador com `--raiz` e `--ambiente publico`, conforme o [procedimento em PowerShell](dbt_transformations/GUIA_INTERNO.md#gerar-a-base-por-ambiente). O comando prepara os dados, executa o build com testes e reconcilia a candidata antes de atualizar `atual.json`.
3. Use a versão ativa para [gerar e validar o pacote](dbt_transformations/GUIA_INTERNO.md#preparar-e-validar-o-pacote-público) em uma pasta nova. Confira as duas visões pelo [roteiro da API](dbt_transformations/GUIA_INTERNO.md#reconciliar-as-duas-visões-públicas).

## Reprocessar uma edição

Confira a planilha da edição que precisa de correção e rode o fluxo público completo. A nova execução gera a série e valida sua cobertura. Guarde a versão aprovada anterior para comparação e restauração.

## Falhas comuns

| Sintoma | O que conferir |
| --- | --- |
| Entrada ausente ou hash divergente | Confira edição, nome local, origem e hash. Se a fonte oficial mudou, revise o arquivo e a cobertura antes de atualizar a lista permitida. |
| Chave duplicada ou município sem correspondência | Confira o código e a UF na fonte e nas dimensões. No extrato, confira município, ano e URL antes de corrigir a duplicidade. Preserve os arquivos originais. |
| API não abre o DuckDB | Confira o caminho indicado pelo apontador ou por `ALPARGATAS_DUCKDB` e as permissões de leitura. |
| Mediana diferente após atualização | Confira ano, etapa, recorte, taxas disponíveis e número de municípios usados no cálculo. |

## Voltar à última versão válida

Se a atualização falhar antes da ativação, confira se `atual.json` continua apontando para a versão aprovada. Para testar localmente uma versão anterior, use o DuckDB e o manifesto da mesma pasta versionada, confira o hash do banco e abra a aplicação com esse DuckDB. Se houver falha após a publicação na Vercel, restaure o deployment anterior já validado e confira a versão da base na API do domínio público.

Para o pacote público de referência, confira 77.982 linhas de TDI de 2019 a 2025, 13 presenças e a consulta de Campina Grande de 2025 nos anos finais com 24,7% de TDI e 20,6% de mediana. Os demais critérios estão em [Validação](VALIDACAO.md).
