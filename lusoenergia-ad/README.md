# Projeto final de Análise de Dados — LusoEnergia

Análise do consumo elétrico de uma habitação (dataset UCI *Individual Household Electric Power Consumption*),
na janela de 18 meses do grupo (01/04/2008 – 01/10/2009, semente 109066).

## Estrutura

```
.
├── projeto_lusoenergia.ipynb   # notebook único: Partes I–V e pergunta livre (executar de cima a baixo)
├── relatorio_executivo.pdf     # relatório executivo da Parte V (3 páginas)
├── src/                        # funções reutilizadas
│   ├── dados.py                # verificação dos dados brutos, agregação diária, deteção de ausências
│   ├── fluxo.py                # Welford, janela deslizante, EWMA, gerador e agregador do fluxo
│   └── graficos.py             # estilo comum das figuras, sombreamento de períodos
├── data/raw/                   # dados brutos intocados (household_power_consumption.txt)
├── figuras/                    # figuras geradas pelo notebook e usadas no relatório
├── requirements.txt            # versões exatas usadas
└── README.md
```

Funções de `src/` usadas 3 ou mais vezes no notebook: `formatar_eixo` (6), `fluxo_leituras` (3 locais, 5 execuções),
`sombrear_periodos` (3) e `periodos_consecutivos` (3).

## Como reproduzir

1. Python 3.13. Criar um ambiente e instalar as dependências:
   ```
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Descarregar o dataset da UCI (https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption),
   extrair e colocar `household_power_consumption.txt` em `data/raw/` sem alterações.
   O notebook confirma o SHA-256 do ficheiro original: `4259c9d7ece5dbee9ab8d53682baac68d791c864f0f64a52b4043cb3b90894b7`.
3. Abrir `projeto_lusoenergia.ipynb` **a partir da raiz do repositório** e fazer *Restart & Run All*,
   ou pela linha de comandos:
   ```
   jupyter nbconvert --to notebook --execute projeto_lusoenergia.ipynb --inplace
   ```
   Tempo de execução: cerca de 35 s numa máquina recente.

## Reprodutibilidade

- **Dados brutos intocados:** o notebook só lê o ficheiro e confirma o SHA-256 na primeira célula.
- **Sementes fixas** em tudo o que é aleatório: janela do grupo (`109066`), PCA/t-SNE, informação mútua, LassoCV,
  KFold de demonstração, teste anti-fuga e GMM (`random_state=42`).
- **Restart & Run All** verificado sem erros com as versões de `requirements.txt`.

## Conteúdo do notebook

| Parte | O quê |
|---|---|
| I | Carregamento, tipagem, auditoria de qualidade e imputação, sumário estatístico e outliers |
| II | Sazonalidade diária/semanal/anual, perfis diários, PCA e t-SNE |
| III | Previsão do consumo do dia seguinte: 19 variáveis sem fuga, seleção filter/wrapper/embedded com TimeSeriesSplit |
| IV | Fluxo elemento a elemento (Welford, janela 60 min, EWMA), ADWIN, alarme z-score e recomendação |
| Pergunta livre | Que padrões podem representar férias e como afetam os dados? |
| V | Figura-síntese e relatório executivo (última célula e `relatorio_executivo.pdf`) |

## Declaração de uso de IA

Utilizou-se o assistente Claude (Anthropic) como apoio na implementação e na redação das Partes III, IV, V,
da pergunta livre e do dashboard. O grupo reviu, executou e é capaz de explicar todo o código e todas as conclusões.
