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

## Execução, organização e validação

- Comece pelo [README](README.md), pelo [guia técnico](dbt_transformations/GUIA_INTERNO.md) e pela tarefa vigente no [plano](PLANO_MELHORIAS.md). Consulte o `dbt_project.yml`, os modelos e os YAMLs afetados ao revisar contratos.
- Os originais ficam em `data/raw/`, os Parquets de trabalho em `data/processed/` e os scripts, modelos e testes em `dbt_transformations/`. Use caminhos configuráveis e nomes consistentes. Mantenha temporários, credenciais, bancos locais, perfis pessoais, caches e material restrito fora do Git.
- Antes de qualquer execução com escrita, confirme entradas e destinos. O core usa o alias DuckDB `prod` mesmo com `--target dev`. Para gerar as bases, execute `dbt_transformations/scripts/atualizar_base_consulta.py` com `--raiz` e `--ambiente`. O comando isola entradas, Parquets, catálogos e saídas. O [guia](dbt_transformations/GUIA_INTERNO.md#gerar-a-base-por-ambiente) documenta os comandos e as permissões.
- Para mudanças de modelo, aplique as validações SQLFluff e dbt pertinentes previstas nas regras do ambiente. Confira esquema, chaves, cardinalidade, cobertura, unidades e reconciliação de valores. Registre resultados da execução atual e as validações pendentes.

## Documentação, acompanhamento e Git

- **Uma tarefa só está concluída quando a documentação afetada estiver atualizada e a evidência de validação estiver registrada no plano.** Use o README para a visão pública, o guia para execução e metodologia, os YAMLs para descrever os modelos e o plano para status, dependências e decisões futuras. Atualize o material no mesmo trabalho que muda código, regra de negócio ou estrutura.
- Mantenha uma entrada simples para quem chega ao projeto. Use nomes de arquivos e diretórios claros. Reaproveite os documentos existentes e remova referências obsoletas quando a mudança correspondente for verificada. Separe capacidade observada, proposta e evolução futura.
- Antes de editar, confira o Git e preserve mudanças existentes. Garanta que documentação, contratos, código e estrutura descrevam a mesma versão. Na hora de versionar, confira quais referências e arquivos chegam ao remoto. Commit, branch, push, publicação, instalação e escritas externas seguem as autorizações da sessão.
