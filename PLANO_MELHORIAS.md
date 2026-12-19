# Plano de trabalho e acompanhamento

A primeira versão responde **onde e quando há presença documentada do Instituto Alpargatas e como evoluiu a distorção idade-série nesses municípios**. O [README](README.md) apresenta o case. O [guia técnico](dbt_transformations/GUIA_INTERNO.md) reúne fontes, método, evidências e instruções de execução.

## Direção e escopo

- **Produto** — aplicação web pública com visão de atuação por município e ano e ficha de trajetória educacional. O MVP compara anos iniciais e finais do Fundamental e usa a mediana das taxas municipais da UF como referência. A consolidação municipal do alcance fica como evolução, quando houver inventário comparável, deduplicado e autorizado. A aplicação se identifica como projeto acadêmico independente.
- **Dados** — Python prepara Parquets, o dbt organiza o staging em views e só o `core` materializa tabelas de fatos e dimensões. Manter o original do Instituto na preparação local e usar para o site apenas registros públicos ou agregados autorizados.
- **Operação:** começar com um processo sob demanda, reproduzível em ambiente limpo, que reutilize dados equivalentes, valide novas versões e preserve a última saída válida. A entrada inicial é por planilhas com edição e origem identificadas.
- **Tecnologia da aplicação** — o frontend envia os filtros ao backend, que executa SQL em uma versão validada do DuckDB em modo somente leitura e devolve os resultados. React, TypeScript e Vite ficam como opção de frontend já avaliada. A Sprint 05 define a stack da aplicação e avalia uma hospedagem simples que execute o backend. Neon, Metabase e BI empresarial ficam fora do MVP.
- **Evoluções futuras:** seleção no [fim deste plano](#evoluções-futuras). Incluir recursos quando houver ganho demonstrado para a pergunta do projeto ou para a manutenção.

**Decisão de arquitetura em 19/12/2026.** A autora definiu a consulta por SQL no backend e o uso direto dos fatos e dimensões do `core`. A base de consulta local foi validada na S04-T01. A aplicação segue na Sprint 05. [Fluxo de consulta](dbt_transformations/GUIA_INTERNO.md#consulta-do-site-ao-duckdb).

## Kanban e definição de conclusão

O quadro usa **A fazer**, **Fazendo**, **Em validação**, **Finalizado** e **Impedimentos**. Tarefas marcadas como **Planejada** pertencem ao backlog de sprints posteriores. Os Sprints 01 a 04 entregaram o recorte público da base de dados. O aceite da trilha local da Sprint 04 inclui os ajustes pós-auditoria. O tratamento das referências públicas históricas condiciona a publicação.

Uma tarefa só vai para **Finalizado** com critérios verificados, evidência registrada e documentação afetada atualizada. Ajustar README, guia, descrições dos modelos ou plano na mesma tarefa que muda a execução, o método, a interface ou a estrutura. Registre a referência ou o resultado de cada validação no quadro. O Git remoto só recebe mudanças quando a publicação correspondente estiver autorizada.

## Sprint 01 — Diagnóstico e alinhamento · finalizada

**Entrega:** diagnóstico do checkout e dos dados de entrada, objetivo analítico, arquitetura e documentação alinhados à direção do projeto.

| ID e tarefa | Objetivo e trabalho | Dependências | Critério de aceitação | Status | Evidência |
| --- | --- | --- | --- | --- | --- |
| S01-T01 · Inventariar checkout e pipeline | Ler configuração, Git, scripts, modelos e testes. Identificar divergências e destinos de escrita. | — | Fluxo existente e pendências documentados com referência aos arquivos. | Finalizado | Conferência estática do checkout local em 19/12/2026. [Inventário e destinos de escrita](dbt_transformations/GUIA_INTERNO.md#inventário-do-checkout-e-destinos-de-escrita) · [Divergências de contrato](dbt_transformations/GUIA_INTERNO.md#pendências-conhecidas-do-checkout). |
| S01-T02 · Inspecionar fontes e validar a possibilidade de cruzamento | Conferir planilhas, campos preenchidos, cabeçalhos, sinais de ausência e chaves. | S01-T01 | Cobertura observada, amostras e limites do teste registrados. | Finalizado | [Inspeção inicial](dbt_transformations/GUIA_INTERNO.md#evidências-da-inspeção-inicial). |
| S01-T03 · Definir recorte, método e sequência | Relacionar os registros de atuação por município e ano à TDI. Definir referência territorial e separar extras e automação futura. | S01-T01, S01-T02 | Objetivo, recorte e limites sustentados pelas fontes. | Finalizado | [Visão geral](README.md#o-que-o-projeto-investiga) e [método](dbt_transformations/GUIA_INTERNO.md#metodologia-da-aplicação). |
| S01-T04 · Revisar e alinhar a documentação | Incorporar a proposta inicial de aplicação estática, a retirada do Metabase, a manutenção simples e os critérios de reprodução ao README, guia, plano e instruções. | S01-T03, diretrizes da autora | Documentos coerentes com a decisão e com o que foi verificado no checkout. | Finalizado | [README](README.md), [guia técnico](dbt_transformations/GUIA_INTERNO.md), [AGENTS.md](AGENTS.md) e este quadro. A estratégia de consulta foi revista após a Sprint 01. |

## Sprint 02 — Base executável e contratos · finalizada

**Entrega:** ambiente local isolado e caminho de ingestão e modelagem reproduzível para as fontes necessárias ao MVP.

| ID e tarefa | Objetivo e trabalho | Dependências | Critério de aceitação | Status | Evidência esperada |
| --- | --- | --- | --- | --- | --- |
| S02-T01 · Preparar execução isolada | Identificar Python compatível com as versões do projeto, remover dependência de caminhos pessoais no fluxo e configurar destinos de trabalho para staging e core. Documentar a configuração reproduzível. | S01-T04. Autorização aplicável se houver instalação ou escrita. | Ambiente verificável em pasta limpa, `dbt parse` registrado e dois catálogos confirmados como isolados. | Finalizado | Python 3.12.14 e 92 versões conferidas. `dbt parse` e `dbt debug` passaram em pasta limpa. O manifesto separou `dev.stg` de `prod.core` em dois arquivos DuckDB de trabalho. [Configuração e evidências](dbt_transformations/GUIA_INTERNO.md#evidência-de-execução-da-s02-t01). |
| S02-T02 · Reconciliar DTB e TDI | Ajustar os contratos de entrada, staging e core que entregam código IBGE, ano, categoria, rede e as taxas oficiais das duas etapas. Manter o fluxo público executável sem as entradas opcionais de IDEB e PIB. | S02-T01 e aprovação de mudanças de contrato. | Modelos de DTB e TDI executam em destino isolado, com views no staging e tabelas de fatos e dimensões apenas no core. Unicidade, cardinalidade, zeros, ausência e unidades conferidos. | Finalizado | Duas views, cinco tabelas no core e 41 testes aprovados. Todas as 918.152 linhas por etapa foram reconciliadas com as planilhas, incluindo zeros e ausências. [Execução e evidências](dbt_transformations/GUIA_INTERNO.md#evidência-de-execução-da-s02-t02). |
| S02-T03 · Reconciliar e delimitar o extrato de projetos | Mapear cidade e UF à DTB, classificar os blocos das planilhas por edição e detectar totais, repetições e campos de alcance compatíveis. Identificar a procedência e o recorte divulgável. | S02-T01, S02-T02 e acesso às fontes apropriadas. | Registros utilizáveis em município × ano, exceções documentadas, total reconciliado somente para recortes comparáveis. O pipeline público recebe apenas o extrato admissível. | Finalizado | Conferência acadêmica documentada em pasta de trabalho restrita. O extrato público tem 13 registros de presença com fonte aberta. Build público em ambiente isolado com 52 testes aprovados. [Extrato público](data/public/projetos_ia_presenca.csv) · [Contratos](dbt_transformations/GUIA_INTERNO.md#contratos-de-projetos) · [Execução e evidências](dbt_transformations/GUIA_INTERNO.md#evidência-de-execução-da-s02-t03). |

## Sprint 03 — Qualidade e indicadores · finalizada

**Entrega:** conjunto pequeno de indicadores descritivos conciliados com seus recortes e com a política de ausências.

| ID e tarefa | Objetivo e trabalho | Dependências | Critério de aceitação | Status | Evidência esperada |
| --- | --- | --- | --- | --- | --- |
| S03-T01 · Medir cobertura e perdas | Conferir por fonte, edição e etapa a disponibilidade, marcadores, zeros, conversões e chaves sem correspondência. Medir a cobertura da TDI e do extrato público de projetos. | S02-T02, S02-T03. | Cobertura e denominadores explícitos. Saídas com estados distintos para zero, taxa indisponível e ausência de registro no extrato público. | Finalizado | Zero perdas e zero divergências entre entrada, Parquet, staging e core. O total municipal tem 77.982 taxas disponíveis, incluindo 558 zeros. Nos recortes por rede e categoria, 162.555 marcadores foram preservados como nulos. O extrato de projetos registra 13 das 33.421 chaves do seu período. [Método e execução](dbt_transformations/GUIA_INTERNO.md#evidência-de-execução-da-s03-t01). |
| S03-T02 · Validar atuação e evolução da TDI | Reconciliar presença, contagens admissíveis e escolas alcançadas no grão de projetos. Calcular TDI municipal, mediana dos municípios da UF e diferença em pontos percentuais para as duas etapas. | S03-T01. Qualquer nova regra de negócio depende de aprovação. | Casos de referência verificam comparabilidade, denominador da cobertura e ausência de multiplicação de projetos por etapa. | Finalizado | 77.982 taxas e diferenças conferidas, 378 referências por UF, ano e etapa, 196 grupos de cobertura e 13 chaves de atuação reconciliadas nas duas etapas. As contagens públicas de projetos e escolas foram documentadas no recorte das ações. [Consulta de trajetória](dbt_transformations/analyses/trajetoria_tdi.sql) · [Evidência e casos conferidos](dbt_transformations/GUIA_INTERNO.md#evidência-de-execução-da-s03-t02). |

## Sprint 04 — Base de consulta e atualização reproduzível · finalizada

**Entrega:** uma versão validada do DuckDB com os dados autorizados para consulta pelo backend, atualizável sob demanda.

| ID e tarefa | Objetivo e trabalho | Dependências | Critério de aceitação | Status | Evidência esperada |
| --- | --- | --- | --- | --- | --- |
| S04-T01 · Preparar a base de consulta do site | Gerar uma versão do DuckDB com os fatos e dimensões do core que atendem ao MVP. Selecionar explicitamente os dados autorizados e registrar origem, edição, unidade, cobertura e versão. | S03-T02. | O arquivo abre em modo somente leitura. As tabelas dimensionais preservam chaves e grão, e os valores conferem com o core no recorte divulgável. | Finalizado | A versão local `consulta-site-20261219-v1` tem 1.847.296 bytes, quatro tabelas reconciliadas integralmente e manifesto de fontes, campos e cobertura. A base abriu em modo somente leitura em outro caminho e reproduziu as 77.982 linhas da consulta de trajetória. [Geração e inventário](dbt_transformations/GUIA_INTERNO.md#gerar-a-base-de-consulta-do-site) · [Validação](dbt_transformations/GUIA_INTERNO.md#evidência-de-execução-da-s04-t01). |
| S04-T02 · Verificar atualização em ambiente limpo | Encadear preparação, testes e geração da base de consulta com configuração local simples. Executar a partir de diretório limpo. Comparar repetição com entradas equivalentes e simular falha de validação. | S04-T01. | Roteiro reproduzível sem depender do perfil pessoal da autora ou da planilha institucional original. Dados equivalentes geram resultados equivalentes. Uma falha preserva a última versão válida. | Finalizado | Duas execuções em destinos novos aprovaram 52 testes dbt cada e reproduziram os três Parquets, as quatro tabelas e as 77.982 linhas da trajetória. A repetição reaproveitou a versão ativa. Na simulação, o teste de unicidade da TDI reprovou a entrada e o banco ativo permaneceu consultável. [Roteiro](dbt_transformations/GUIA_INTERNO.md#atualizar-a-base-de-consulta-em-ambiente-limpo) · [Evidências](dbt_transformations/GUIA_INTERNO.md#evidência-de-execução-da-s04-t02). |
| S04-T03 · Corrigir os pontos de aceite da auditoria | Reconciliar fontes antes da ativação, identificar a origem e o código da versão e fechar o contrato do MVP. | S04-T01 e S04-T02. | Entradas válidas reproduzem o recorte. Uma divergência territorial reprova a etapa de qualidade. O contrato expõe presença por município e ano. | Finalizado localmente | 52 testes dbt aprovados, zero divergências entre camadas, 77.982 linhas de trajetória e 98 linhas da amostra histórica conciliadas. Uma UF incompatível foi rejeitada. [Evidências](dbt_transformations/GUIA_INTERNO.md#evidência-dos-ajustes-pós-auditoria) |

## Sprint 05 — Aplicação e validação do case · planejada

**Entrega:** aplicação web com filtros que consultam o DuckDB pelo backend, com documentação e evidências de reprodução.

| ID e tarefa | Objetivo e trabalho | Dependências | Critério de aceitação | Status | Evidência esperada |
| --- | --- | --- | --- | --- | --- |
| S05-T01 · Entregar as duas visões do MVP | Implementar a interface e o backend. Os filtros de UF, município, ano e etapa alimentam consultas SQL parametrizadas aos fatos e dimensões. Incluir autoria acadêmica, fontes e estados de ausência. | S04-T01, S04-T02, S04-T03 e stack da aplicação definida. | Filtros consultam o DuckDB em modo somente leitura. Valores da interface conciliados com a base de consulta. Leitura em telas estreitas e por teclado. | Planejada | Roteiro de validação e imagens reais para o README. |
| S05-T02 · Validar a entrega e publicar quando autorizado | Conferir execução, dados divulgados e histórico de referências. Com o fluxo funcional, medir o tempo do SQL e a resposta dos filtros no site antes de decidir sobre otimizações. Escolher hospedagem para o backend e validar o acesso após publicação autorizada. | S05-T01. Autorização de publicação e recorte divulgável conferidos. | Reprodução em checkout limpo, documentação vinculada à versão verificável, tempos registrados e exposição limitada ao recorte autorizado. Se houver deploy, acesso e dados conferidos na URL publicada. | Planejada | Evidências da reprodução, medições, revisão de exposição e URL se publicada. |

A validação final e a documentação de portfólio foram incorporadas às tarefas de entrega, incluindo S05-T02. A antiga Sprint 06 concentrava trabalho que agora é verificado em cada tarefa.

## Impedimentos e próxima ação

| Tarefa | Ponto a resolver | Como avançar |
| --- | --- | --- |
| Alcance municipal consolidado | A cobertura pública é de presença documentada. As contagens disponíveis descrevem ações específicas, com universos próprios. | Consolidar contagens somente quando houver inventário comparável e deduplicado. Calcular percentuais quando for possível confirmar o denominador do mesmo recorte. |
| S05-T02 · Publicação | A revisão de autorização para os materiais históricos, anexos da release e site anterior está pendente. | Definir e autorizar o tratamento do histórico antes do deploy. Conferir as respostas e os artefatos do novo backend no recorte divulgado. |

**Próxima tarefa** — S05-T01 · Entregar as visões de presença documentada e trajetória com filtros no ambiente interno. Usar a versão validada do pacote DuckDB em modo somente leitura. A publicação depende da S05-T02.

## Evoluções futuras

| Evolução | Benefício esperado | Quando considerar |
| --- | --- | --- |
| Coleta por APIs governamentais | Reduz trabalho manual para obter novas edições. | Quando a API for versionável ou rastreável e tiver os campos, os recortes e estabilidade necessários. Reconciliar com as planilhas antes de substituir a origem. |
| Atualização agendada | Disponibiliza edições novas com menor intervenção. | Após o fluxo sob demanda ser reproduzível e existir frequência de publicação que justifique agendamento e monitoramento simples. |
| IDEB, PIB, taxa estadual oficial e mapas | Oferece mais contexto educacional, socioeconômico e territorial. | Quando uma pergunta do caso justificar cada fonte ou visual. Comparar cobertura, unidades e carga do frontend. |
| Alcance por programa | Mostra a distribuição de ações de naturezas diferentes. | Depois de validar rótulos, contagens, deduplicação e divulgação por programa. |
