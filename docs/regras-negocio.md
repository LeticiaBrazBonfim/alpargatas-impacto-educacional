# Regras de negócio — Impacto Educacional Instituto Alpargatas

## Escopo e fontes

As regras cobrem as duas demonstrações municipais de trajetória educacional e projetos. O [README](../README.md) descreve o recorte. O [gerador sintético](../src/gerar_projetos_sinteticos.py), as consultas do painel e o [dicionário](dicionario-metricas-e-contratos.md) registram a implementação local.

## Catálogo de regras

### RN-01 — Comparação da trajetória educacional

| Campo | Definição |
| --- | --- |
| Condição e resultado | Exiba a TDI municipal e a mediana das taxas municipais disponíveis na mesma UF, edição e etapa. Use o recorte Total/Total na visão municipal. |
| Limites e exceções | Inclua zero observado na mediana e preserve a ausência de TDI. Ano e etapa definem o recorte de comparação. |
| Vigência e evidência | Comportamento do painel local documentado no README e na [consulta de trajetória](../aplicacao/consultas/trajetoria.sql). |
| Dependências | Métricas **TDI** e **Mediana municipal da UF** no dicionário. |

**Cenário de validação.** Taxas municipais de 0%, 8% e 18%, com um quarto município sem TDI, produzem mediana de 8%. A fixture sintética é a referência para testes do pipeline.

### RN-02 — Projetos reais e projetos fictícios

| Campo | Definição |
| --- | --- |
| Condição e resultado | A demo local real usa os totais institucionais de 2020–2025. A sintética usa registros fictícios de 2019–2025, gerados sobre taxas oficiais de TDI. |
| Limites e exceções | A seleção sintética usa quedas já observadas, com as janelas, os limiares e os desempates definidos no [gerador](../src/gerar_projetos_sinteticos.py). A interpretação das duas visões é descritiva. |
| Precedência | Escolha a origem pelo modo de execução. O modo real mantém a planilha e seus derivados no ambiente local autorizado. |
| Vigência e evidência | Implementado localmente. O [manifesto público](../aplicacao/fontes_publicas.json) define as entradas admissíveis para empacotamento. |
| Dependências | Contrato **Projetos e alcance** no dicionário e seleção de banco na [API](../aplicacao/app.py). |

**Cenários de validação.** O modo real de 2019 exibe TDI quando disponível e sinaliza ano fora da cobertura dos projetos. A demo sintética apresenta como fictício todo registro produzido pelo gerador.

### RN-03 — Projetos e alcance por município e ano

| Campo | Definição |
| --- | --- |
| Condição e resultado | Use código IBGE e ano para vincular as contagens de projetos, instituições e beneficiados. Ao trocar a etapa, recalcule o recorte da TDI exibida e preserve as três contagens municipais anuais. |
| Limites e exceções | Separe ausência de registro e ano fora da cobertura. O indicador de presença da linha distingue registro com contagem zero de município sem registro. |
| Vigência e evidência | Comportamento do painel local e da [consulta de presença](../aplicacao/consultas/presenca.sql). |
| Dependências | `fato_projetos` e a visualização **Projetos e alcance**. |

**Cenário de validação.** Um município com três projetos em um ano apresenta a mesma contagem nas duas etapas. A taxa de cada etapa continua independente.

## Revisão das regras

Registre decisões, justificativa e evidência no plano de trabalho local. Ao mudar regras de elegibilidade ou agregação, reconcilie as contagens e revise as duas visões locais. Confira também a versão publicada.
