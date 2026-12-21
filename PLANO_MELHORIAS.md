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

O quadro usa **A fazer**, **Fazendo**, **Em validação**, **Finalizado** e **Impedimentos**. Tarefas marcadas como **Planejada** pertencem ao backlog de sprints posteriores. Os Sprints 01 a 04 entregaram o recorte público da base de dados. O aceite da trilha local da Sprint 04 inclui os ajustes pós-auditoria. A autora autorizou a publicação da aplicação e a manutenção dos materiais históricos disponíveis.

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

## Sprint 05 — Aplicação e validação do case · finalizada

**Entrega:** aplicação web com filtros que consultam o DuckDB pelo backend, com documentação e evidências de reprodução.

| ID e tarefa | Objetivo e trabalho | Dependências | Critério de aceitação | Status | Evidência esperada |
| --- | --- | --- | --- | --- | --- |
| S05-T01 · Entregar as duas visões do MVP | Implementar a interface e o backend. Os filtros de UF, município, ano e etapa alimentam consultas SQL parametrizadas aos fatos e dimensões. Incluir autoria acadêmica, fontes e estados de ausência. | S04-T01, S04-T02, S04-T03 e stack da aplicação definida. | Filtros consultam o DuckDB em modo somente leitura. Valores da interface conciliados com a base de consulta. Leitura em telas estreitas e por teclado. | Finalizada | API, navegação por teclado e layout estreito conferidos em produção. A checagem do runner foi concluída na S08-T03. [Roteiro](dbt_transformations/GUIA_INTERNO.md#aplicação-da-sprint-05) |
| S05-T02 · Validar a entrega e publicar quando autorizado | Conferir execução, dados divulgados e histórico de referências. Com o fluxo funcional, medir o tempo do SQL e a resposta dos filtros no site antes de decidir sobre otimizações. Escolher hospedagem para o backend e validar o acesso após publicação autorizada. | S05-T01. Autorização de publicação e recorte divulgável conferidos. | Reprodução em checkout limpo, documentação vinculada à versão verificável, tempos registrados e exposição limitada ao recorte autorizado. Se houver deploy, acesso e dados conferidos na URL publicada. | Finalizada | Aplicação publicada e testada sem login na Vercel. Pacote reproduzido a partir da candidata validada na S08-T03. [Dashboard](https://alpargatas-impacto-educacional.vercel.app/) |

A validação final e a documentação de portfólio foram incorporadas às tarefas de entrega, incluindo S05-T02. A antiga Sprint 06 concentrava trabalho que agora é verificado em cada tarefa.

### Verificação da implementação em 20/12/2026 (UTC)

- A API executou em cópia isolada da aplicação com a base `consulta-site-_va2lgwi`. Passaram os testes de filtros, série histórica, estados de ausência e acesso aos arquivos públicos. As 13 presenças e suas URLs coincidiram com o extrato nas duas etapas. O caso de Campina Grande em 2025, anos finais, retornou TDI de 24,7%, mediana estadual de 20,6% e diferença de +4,1 p.p., com 223 municípios na referência. Em 20 requisições HTTP locais desse caso, a mediana foi de 103 ms e o percentil 95 foi de 118 ms.
- O JavaScript reproduziu o problema do filtro vazio, que mantinha os valores do município anterior na trajetória. A opção `Todos os municípios` passou a aparecer apenas na visão de presença. O teste com DOM simulado conferiu a seleção inicial, a troca de UF e a alternância entre as visões.
- O piloto de hospedagem respondeu com HTTP 200 antes do deploy da aplicação completa. A revisão confirmou a planilha de origem do Instituto na branch pública `master` e os dois PDFs históricos na release acadêmica `v1.0.0`. A autora autorizou a continuidade da disponibilidade desses materiais e a publicação do dashboard.
- Na URL de produção, a página e as consultas responderam sem login. Os ativos responderam com HTTP 200 e o CSV exposto manteve 13 registros. A API retornou 27 UFs, sete edições para Campina Grande e, na visão de presença da PB em 2025, 223 municípios com um registro documentado. O endpoint de Campina Grande registrou 79 ms no cabeçalho `Server-Timing` em uma verificação de produção. As tentativas de obter o banco em `/assets` e o manifesto em `/pacote` receberam HTTP 404. [Dashboard](https://alpargatas-impacto-educacional.vercel.app/)
- O teste automatizado em Chromium acessou o deploy `dpl_B8igiLTcv7yoe5g2SbWzp5zuwQj3`, conferiu a ordem de foco, o link de pular para o conteúdo, o acionamento do formulário e a troca de visão pelo teclado. O layout foi medido em 1.366, 390 e 320 px, com rolagem horizontal contida na tabela de presença. A correção aumentou os rótulos do gráfico de 4,8 para 10,7 px na largura de 320 px. A mudança para anos iniciais levou 479 ms entre o acionamento do filtro e a detecção dos valores exibidos, em uma medição.

## Impedimentos e próxima ação

| Tarefa | Ponto a resolver | Como avançar |
| --- | --- | --- |
| Alcance municipal consolidado | A cobertura pública é de presença documentada. As contagens disponíveis descrevem ações específicas, com universos próprios. | Consolidar contagens somente quando houver inventário comparável e deduplicado. Calcular percentuais quando for possível confirmar o denominador do mesmo recorte. |

## Sprint 06 — Reconciliação da próxima versão

A candidata reúne a aplicação e o pipeline de fontes abertas da branch de refatoração. A planilha acadêmica, os derivados privados, os bancos locais e os perfis reais ficam fora do repositório público. A entrega acadêmica `v1.0.0` segue disponível na sua referência original.

### Sprint 07 — Ambiente público e privado reproduzíveis · finalizada localmente

**Entrega:** duas execuções isoladas pelo mesmo código e uma demonstração sintética para testes. Estimativa de 2 a 3 dias úteis.

| ID e tarefa | Trabalho | Dependências | Critério de aceitação |
| --- | --- | --- | --- |
| S07-T01 · Configurar fontes e destinos por ambiente | Reaproveitar a preparação pública e a reconciliação privada. Tornar explícitos diretório de entrada, staging, core, base de consulta e permissões. Rejeitar configuração que misture ambientes. | S06-T03. | Execução pública parte de diretório limpo sem fonte privada. Execução privada de teste usa insumos sintéticos e grava somente em caminhos privados. Uma tentativa deliberada de cruzar caminhos falha antes da escrita. |
| S07-T02 · Criar fixture sintética e validar contratos | Incluir exemplos pequenos que exercitem as chaves IBGE, as duas etapas, municípios com e sem presença, zero, indisponibilidade, fora de período e referência da UF. | S07-T01. | A fixture independe de registros reais. Testes verificam tipos, chaves, cardinalidade, grão e valores esperados de TDI e mediana. |
| S07-T03 · Reconciliar as duas visões públicas | Reexecutar geração da base por `dbt build` e os testes da API a partir da candidata. Medir tempos, disco e memória. Documentar versão e resultados. | S07-T01 e S07-T02. | Contratos conservam 13 presenças e a série 2019–2025 para as entradas de referência. Campina Grande em 2025, anos finais, permanece com TDI de 24,7%, mediana de 20,6% e 223 municípios de referência. Zeros, ausências e filtros inválidos conferidos. |

#### S07-T03 — Reconciliar as duas visões públicas

A candidata gerou a base de consulta com 52 testes dbt aprovados e 13 presenças documentadas. As quatro tabelas de consulta coincidiram com a referência pública. Em Campina Grande, nos anos finais de 2025, a API retornou TDI de 24,7%, mediana de 20,6% e 223 municípios com taxa. A fixture da S07-T02 reproduz os contratos das duas visões sem dados reais. [Guia de validação](dbt_transformations/GUIA_INTERNO.md#reconciliar-as-duas-visões-públicas).

### Sprint 08 — CI e publicação pública verificável · finalizada

**Entrega:** código e dashboard públicos com pacote reproduzível e trilha de rollback. Estimativa de 2 a 3 dias úteis.

| ID e tarefa | Trabalho | Dependências | Critério de aceitação |
| --- | --- | --- | --- |
| S08-T01 · Validar PR com dados sintéticos | Criar workflow leve no runner padrão com permissões de leitura, validações de contratos, dbt/API no recorte de teste e controles de arquivos proibidos. Habilitar proteção contra envio de segredos onde disponível. | S07-T02 e autorização para configuração/publicação do workflow. | **Finalizada.** O PR #3 passou no runner do GitHub. O ensaio com marcador fictício foi rejeitado com indicação de caminho e regra. |
| S08-T02 · Preparar pacote público e declaração de dados | Gerar pacote em diretório separado, com arquivo DuckDB validado, manifesto e lista permitida. Registrar a Declaração de disponibilidade no README e atualizar o guia. | S07-T03 e fontes aprovadas. | **Finalizada localmente.** O pacote `consulta-site-kwoek9q0` contém DuckDB e manifesto. Foi reconciliado com as fontes aprovadas e o código de geração. [Declaração](README.md#declaração-de-disponibilidade-de-dados) · [Procedimento](dbt_transformations/GUIA_INTERNO.md#preparar-e-validar-o-pacote-público). |
| S08-T03 · Publicar a versão autorizada e fechar aceite S05 | Validar a referência limpa, publicar o código aprovado e promover o pacote na Vercel. Conferir as duas visões, HTTPS, filtros, teclado, telas estreitas e tempos. Testar retorno à versão anterior. | S08-T01, S08-T02 e autorização para GitHub/Vercel. | **Finalizada.** As respostas públicas foram reconciliadas, o retorno à versão anterior foi conferido e o runner da S05-T01 passou. [Evidências](#s08-t03--publicar-a-versão-autorizada-e-fechar-aceite-s05). |

#### S08-T01 — Validar PR com dados sintéticos

A validação usa Python 3.12, acessos de leitura e entradas sintéticas. O ensaio local aprovou os 52 testes dbt e as consultas da aplicação. O verificador registrou apenas caminhos e regras ao rejeitar quatro marcadores fictícios. [Workflow](.github/workflows/validar-pr.yml) · [Guia](dbt_transformations/GUIA_INTERNO.md#validar-pull-requests).

**Aceite no GitHub em 20/12/2026.** O PR #3 executou a fixture no runner Ubuntu e aprovou 72 arquivos, 52 testes dbt e as consultas de presença e trajetória. A proteção nativa contra envio de segredos foi confirmada como ativa no repositório. [Pull request](https://github.com/LeticiaBrazBonfim/cdn-alpargatas-evasao-escolar/pull/3) · [Execução do workflow](https://github.com/LeticiaBrazBonfim/cdn-alpargatas-evasao-escolar/actions/runs/50691795930).

#### S08-T02 — Pacote público de consulta

A validação confirmou as quatro tabelas, 13 presenças e 77.982 linhas de TDI. A lista permitida registra nove entradas públicas e o verificador confere o manifesto, o conteúdo e o código. [Lista de fontes](aplicacao/fontes_publicas.json) · [Validador](aplicacao/pacote_publico.py).

#### S08-T03 — Publicar a versão autorizada e fechar aceite S05

- **Código e pacote.** A árvore publicada em `ff5a382` passou na checagem de 75 caminhos. A candidata aprovada passou em 52 testes dbt e nas consultas da fixture. O empacotador confirmou a base `consulta-site-kwoek9q0`. [Commit da publicação](https://github.com/LeticiaBrazBonfim/cdn-alpargatas-evasao-escolar/commit/ff5a3820050385d77fead37960c8f674c2303340).
- **Produção.** As 31 requisições HTTPS de validação passaram. A API retornou as sete edições de TDI e as 13 presenças reconciliadas. Os filtros inválidos retornaram os códigos esperados, e o banco e o manifesto retornaram HTTP 404 nas rotas estáticas testadas. Em Campina Grande, nos anos finais de 2025, a TDI foi de 24,7% e a mediana de 20,6%, com 223 municípios na referência. Foram conferidos o uso por teclado e as duas visões em tela de 390 px. [Dashboard](https://alpargatas-impacto-educacional.vercel.app/).
- **Retorno à versão anterior.** A conferência em produção detectou finais de linha diferentes no CSV público. O domínio voltou à versão anterior, confirmada pela API. A publicação foi retomada após corrigir os finais de linha e repetir os testes de conteúdo e acesso.
- **Runner da S05-T01.** A checagem do script passou em cópia isolada após o acesso ao arquivo de bloqueio do runner ser restabelecido.

### Sprint 09 — Operação do ambiente privado · validação local concluída

O ensaio com dados sintéticos verificou concessão e revogação de leitura, restauração e preservação da versão ativa após uma falha de atualização. O processamento institucional autorizado e sua restauração também foram conferidos localmente. A operação pública continuou separada.

Os procedimentos, inventários, logs e evidências detalhadas ficam no ambiente restrito. O backup institucional independente e qualquer transferência externa seguem sujeitos às autorizações aplicáveis.

## Revisão da documentação

A revisão conferiu os links internos e os destinos versionados, os comandos com o fluxo público e os números de referência com as evidências da Sprint 08. Os procedimentos de atualização, os critérios de validação e os estados de cobertura estão no [runbook](RUNBOOK.md), na [validação](VALIDACAO.md) e na [metodologia](METODOLOGIA.md).

## Evoluções futuras

| Evolução | Benefício esperado | Quando considerar |
| --- | --- | --- |
| Coleta por APIs governamentais | Reduz trabalho manual para obter novas edições. | Quando a API for versionável ou rastreável e tiver os campos, os recortes e estabilidade necessários. Reconciliar com as planilhas antes de substituir a origem. |
| Atualização agendada | Disponibiliza edições novas com menor intervenção. | Após o fluxo sob demanda ser reproduzível e existir frequência de publicação que justifique agendamento e monitoramento simples. |
| IDEB, PIB, taxa estadual oficial e mapas | Oferece mais contexto educacional, socioeconômico e territorial. | Quando uma pergunta do caso justificar cada fonte ou visual. Comparar cobertura, unidades e carga do frontend. |
| Alcance por programa | Mostra a distribuição de ações de naturezas diferentes. | Depois de validar rótulos, contagens, deduplicação e divulgação por programa. |
