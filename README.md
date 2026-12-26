# Trabalho de Análise de Dados — LusoEnergia

Projeto final da disciplina de Análise de Dados da Licenciatura em Inteligência
Artificial e Ciência de Dados da Universidade da Beira Interior (UBI),
desenvolvido em dupla por **Pedro Pereira Rêgo** ([@PedroRego-ubi](https://github.com/PedroRego-ubi))
e **António Gomes** ([@antonio-gomes12](https://github.com/antonio-gomes12)).

## O projeto

Análise do consumo elétrico de uma habitação a partir do dataset UCI
*Individual Household Electric Power Consumption*, numa janela de 18 meses
(01/04/2008 – 01/10/2009). O trabalho cobre:

- **Qualidade de dados** — carregamento, tipagem, auditoria, imputação,
  sumário estatístico e outliers;
- **Padrões temporais** — sazonalidade diária, semanal e anual, perfis
  diários, PCA e t-SNE;
- **Previsão** — consumo do dia seguinte com 19 variáveis sem fuga de
  informação, seleção de variáveis (filter/wrapper/embedded) validada com
  `TimeSeriesSplit`;
- **Fluxo e anomalias** — processamento elemento a elemento (Welford,
  janela deslizante de 60 min, EWMA), ADWIN e alarme por z-score;
- **Relatório executivo** — figura-síntese e relatório de 3 páginas.

## Onde está

Todo o código, o notebook executável, as figuras e o relatório estão em
[`lusoenergia-ad/`](lusoenergia-ad/), com instruções completas de
reprodução no README dessa pasta. O notebook é reproduzível de cima a
baixo (`Restart & Run All`), com sementes fixas e verificação do SHA-256
dos dados brutos.

## Declaração de uso de IA

Utilizou-se o assistente Claude (Anthropic) como apoio na implementação e
na redação de partes do trabalho, conforme declarado em detalhe no README
do projeto. O grupo reviu, executou e é capaz de explicar todo o código e
todas as conclusões.
